document.addEventListener("DOMContentLoaded", function () {
  const csrftoken = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
  const inputs = document.querySelectorAll(".filepond-input-source");

  if (inputs.length === 0) return;

  inputs.forEach((input) => {
    const wrapper = input.closest(".s3-file-uploader");
    if (!wrapper) return;

    const hiddenInput = wrapper.querySelector('input[type="hidden"]');
    if (!hiddenInput) return;

    // Prevent double initialization
    if (input.dataset.filepondInitialized) return;
    input.dataset.filepondInitialized = "true";

    const initUrl = hiddenInput.dataset.uploadInit;
    const completeUrl = hiddenInput.dataset.uploadComplete;
    const finalizeUrl = hiddenInput.dataset.uploadFinalize;
    const fieldId = hiddenInput.dataset.fieldId;
    const instanceId = hiddenInput.dataset.instanceId;

    if (!csrftoken || !initUrl || !completeUrl || !finalizeUrl) return;

    FilePond.create(input, {
      allowMultiple: false,
      credits: false,
      server: {
        process: (_, file, __, load, error, progress) => {
          let isAborted = false;

          const processUpload = async () => {
            try {
              // 1. Initialize
              const initResponse = await fetch(initUrl, {
                method: "POST",
                headers: {
                  "Content-Type": "application/json",
                  "X-CSRFToken": csrftoken,
                },
                body: JSON.stringify({
                  field_id: fieldId,
                  file_name: file.name,
                  file_size: file.size,
                  content_type: file.type,
                  instance_id: instanceId,
                }),
              });

              if (!initResponse.ok) throw new Error("Init failed");
              const data = await initResponse.json();

              if (isAborted) return;

              const { upload_id, parts, upload_signature } = data;
              const uploadedParts = [];

              // 2. Upload parts sequentially
              for (let i = 0; i < parts.length; i++) {
                if (isAborted) return;

                const part = parts[i];
                const startOffset = parts
                  .slice(0, i)
                  .reduce((sum, p) => sum + p.size, 0);
                const chunk = file.slice(startOffset, startOffset + part.size);

                const partResponse = await fetch(part.upload_url, {
                  method: "PUT",
                  body: chunk,
                });

                if (!partResponse.ok) throw new Error("Part upload failed");

                const etagHeader = partResponse.headers.get("ETag");
                if (!etagHeader) throw new Error("ETag header missing");

                const etag = etagHeader.replaceAll('"', "");
                uploadedParts.push({
                  part_number: part.part_number,
                  size: part.size,
                  etag,
                });

                progress(true, startOffset + part.size, file.size);
              }

              if (isAborted) return;

              // 3. Complete upload
              const completeResponse = await fetch(completeUrl, {
                method: "POST",
                headers: {
                  "Content-Type": "application/json",
                  "X-CSRFToken": csrftoken,
                },
                body: JSON.stringify({
                  upload_id,
                  upload_signature,
                  parts: uploadedParts,
                }),
              });

              if (!completeResponse.ok) throw new Error("Complete failed");
              await completeResponse.json();

              if (isAborted) return;

              // 4. Finalize
              const finalizeResponse = await fetch(finalizeUrl, {
                method: "POST",
                headers: {
                  "Content-Type": "application/json",
                  "X-CSRFToken": csrftoken,
                },
                body: JSON.stringify({
                  upload_signature,
                }),
              });

              if (!finalizeResponse.ok) throw new Error("Finalize failed");
              const finalData = await finalizeResponse.json();

              hiddenInput.value = finalData.field_value;
              load(finalData.field_value);
            } catch (err) {
              if (!isAborted) {
                console.error("S3 File Upload: Error", err);
                error("Upload error");
              }
            }
          };

          processUpload();

          return {
            abort: () => {
              isAborted = true;
            },
          };
        },
      },
    });
  });
});
