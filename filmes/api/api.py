from filmes.services.streaming import get_video_streaming_response
from filmes.models import Movies, Episode
from ninja import Router, Schema
from ninja.security import django_auth
from django.shortcuts import get_object_or_404


router_movies = Router()
CHUNK_SIZE = 8192


@router_movies.get("video/{id}", url_name="stream-video")
def stream_video(request, id: int):
    video = None
    if movie := Movies.objects.filter(id=id).first():
        video = movie.file_movie
    elif episode := Episode.objects.filter(id=id).first():
        video = episode.file_episode

    else:
        return 404, {"detail": "Movie or episode not found."}
    if not video or video == "":
        return 404, {"detail": "Video not found."}

    return get_video_streaming_response(request, video)


class RateIn(Schema):
    rating: int


@router_movies.post("rate/{movie_id}", auth=django_auth)
def rate_movie(request, movie_id: int, payload: RateIn):
    if not 1 <= payload.rating <= 5:
        return 400, {"detail": "Avaliação deve ser entre 1 e 5."}
    
    movie = get_object_or_404(Movies, id=movie_id)
    return {"success": True, "movie_id": movie.id, "rating": payload.rating}