const video = document.getElementById("Video");

if (video) {
    const movieId = video.dataset.movieId;
    const csrfToken =
        video.dataset.csrfToken ||
        document.querySelector("[name=csrfmiddlewaretoken]")?.value;
    const counterUrl = video.dataset.counterUrl;

    let tempoAssistido = 0;
    let intervalo = null;

    function stopCounting() {
        if (intervalo) {
            clearInterval(intervalo);
            intervalo = null;
        }
    }

    function incrementWatchCount() {
        if (!movieId || !counterUrl) {
            return;
        }

        const storageKey = `watched_${movieId}`;
        if (localStorage.getItem(storageKey)) {
            return;
        }

        fetch(counterUrl, {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken || "",
                "Content-Type": "application/json",
            },
            body: JSON.stringify({}),
        })
            .then(async (res) => {
                if (!res.ok) {
                    throw new Error(`Erro HTTP ${res.status}: falha ao atualizar contador.`);
                }
                return res.json();
            })
            .then((data) => {
                localStorage.setItem(storageKey, "true");
                console.log("Contador atualizado:", data.watch_count);
            })
            .catch((err) => {
                console.error("Erro no contador do backend:", err.message);
            });
    }

    video.addEventListener("play", () => {
        if (video.currentTime === 0) {
            tempoAssistido = 0;
        }

        if (!intervalo) {
            intervalo = setInterval(() => {
                tempoAssistido += 1;
            }, 1000);
        }

        incrementWatchCount();
    });

    video.addEventListener("pause", () => {
        stopCounting();
        console.log(`Assistido até agora: ${tempoAssistido} segundos`);
    });

    video.addEventListener("ended", () => {
        stopCounting();
        console.log(`Vídeo completo assistido: ${tempoAssistido} segundos`);
    });

    video.addEventListener("seeking", stopCounting);
}

// Sistema de avaliação por estrelas
document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("ratingForm");
    const messageElement = document.getElementById("ratingMessage");

    if (!form || !messageElement) return;

    const radioButtons = form.querySelectorAll('input[name="nota"]');
    radioButtons.forEach((radio) => {
        radio.addEventListener("change", () => {
            submitRating(form, messageElement);
        });
    });
});

async function submitRating(formElement, messageElement) {
    const movieIdElement = document.getElementById("movie-id");
    const movieId = movieIdElement?.value || video?.dataset.movieId;

    if (!movieId) {
        messageElement.textContent = "Erro de configuração: ID do filme ausente.";
        messageElement.classList.remove("text-green-500", "text-yellow-400");
        messageElement.classList.add("text-red-500");
        return;
    }

    const selectedRadio = formElement.querySelector('input[name="nota"]:checked');
    if (!selectedRadio) return;

    const selectedNote = parseInt(selectedRadio.value, 10);
    const rateUrl =
        formElement.dataset.rateUrl || `/api/movies/rate/${movieId}`;
    const csrfToken =
        formElement.querySelector("[name=csrfmiddlewaretoken]")?.value || "";

    messageElement.textContent = "Enviando avaliação...";
    messageElement.classList.remove("text-red-500", "text-green-500");
    messageElement.classList.add("text-yellow-400");

    try {
        const response = await fetch(rateUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken,
            },
            body: JSON.stringify({ nota: selectedNote }),
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(data.message || `Erro HTTP ${response.status}`);
        }

        messageElement.textContent = `Nota ${selectedNote} registrada! 🎉`;
        messageElement.classList.remove("text-yellow-400", "text-red-500");
        messageElement.classList.add("text-green-500");
    } catch (error) {
        messageElement.textContent = `Erro ao salvar: ${error.message}`;
        messageElement.classList.remove("text-yellow-400", "text-green-500");
        messageElement.classList.add("text-red-500");
    }
}