from os import cpu_count
from pathlib import Path
from uuid import uuid4


def get_threads_count() -> int:
    return min(6, max(1, (cpu_count() or 1) - 2))


def get_source_file_path(instance, filename, folder=None):
    model_name = instance._meta.model_name
    clean_name = Path(filename).name
    clean_folder = folder.strip("/") if folder else ""
    rel_path = f"{clean_folder}/{clean_name}" if clean_folder else clean_name

    if model_name == "movie" and instance.id:
        return f"titles_{instance.id}/{rel_path}"

    if model_name == "episode":
        serie = getattr(instance, "serie", None)
        if serie and serie.id:
            s_num = instance.season_number
            e_num = instance.episode_number
            return f"titles_{serie.id}/season_{s_num}/ep_{e_num}/{rel_path}"

    return f"uploads/misc/{uuid4()}/{clean_name}"