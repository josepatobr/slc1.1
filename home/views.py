from filmes.models import Movies, MoviesWatched, Series, EpisodeWatched
from django.shortcuts import render
from PIL import Image
from io import BytesIO
from pathlib import Path
from django.core.files.base import ContentFile


def home(request):
    if request.user.is_authenticated:
        history_entries = MoviesWatched.objects.filter(user=request.user).order_by(
            "-watched_at"
        )
        movies_watched_objects = [entry.movie_watched for entry in history_entries]
    else:
        movies_watched_objects = []

    if request.user.is_authenticated:
        history_serie_entries = EpisodeWatched.objects.filter(
            user=request.user
        ).order_by("-watched_at")
        serie_watched_objects = [
            entry.episode_watched for entry in history_serie_entries
        ]
    else:
        serie_watched_objects = []


    series = Series.objects.all()
    recommended_movies = Movies.objects.order_by("?")[:10]

    contexto = {
            "series_watched": serie_watched_objects,
            "movies_watched": movies_watched_objects,
            "series": series,
            "recommended_movies":recommended_movies
    }
    
    return render(request, "home.html", contexto)


def resize_and_save_poster(poster_field, base_filename: str):
    sizes = [400, 800, 1200]
    storage = poster_field.storage
    base_dir = Path(poster_field.name).parent

    try:
        with poster_field.open("rb") as f:
            img = Image.open(f)
            img.load()
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
    except Exception as e:
        print(f"ERRO ao abrir imagem {poster_field.name}: {e}")
        return {}

    saved_paths = {}
    orig_w, orig_h = img.size
    if orig_w == 0 or orig_h == 0:
        return {}

    for size in sizes:
        width_percent = size / float(orig_w)
        new_height = max(1, int(float(orig_h) * width_percent))
        resized_img = img.resize((size, new_height), Image.Resampling.LANCZOS)

        buffer = BytesIO()
        resized_img.save(buffer, format="JPEG", optimize=True)
        buffer.seek(0)

        rel_name = (base_dir / f"{base_filename}_{size}w.jpg").as_posix()
        stored_name = storage.save(rel_name, ContentFile(buffer.read()))
        saved_paths[f"{size}w"] = stored_name

    return saved_paths