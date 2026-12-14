from django.contrib import admin, messages

from .models import Episode, EpisodeWatched, Genero, Movies, MoviesWatched, Series
from .tasks import generate_video_sprites_task, process_video_hls_task


@admin.register(Genero)
class GenerAdmin(admin.ModelAdmin):
    list_display = ("id", "name_gener")
    search_fields = ("name_gener",)


@admin.register(Movies)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title_movie",
        "status_movie",
        "duration_all",
        "has_hls",
        "has_sprites",
    )
    list_filter = ("gener_movie",)
    search_fields = ("title_movie",)

    @admin.display(boolean=True, description="HLS")
    def has_hls(self, obj: Movies) -> bool:
        return bool(obj.hls_file)

    @admin.display(boolean=True, description="Sprites")
    def has_sprites(self, obj: Movies) -> bool:
        return bool(obj.sprite_vtt)

    @admin.action(description="Gerar sprites e VTT dos filmes selecionados")
    def generate_sprites(self, request, queryset):
        dispatched = 0
        for movie in queryset:
            if not movie.file_movie:
                self.message_user(
                    request,
                    f"Filme '{movie.title_movie}' não possui arquivo de vídeo.",
                    level=messages.WARNING,
                )
                continue
            generate_video_sprites_task.delay(movie.id, "movie")
            dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"Tarefa de geração de sprites iniciada para {dispatched} filme(s).",
                level=messages.SUCCESS,
            )
    @admin.action(description="Reprocessar HLS dos filmes selecionados")
    def reprocess_hls(self, request, queryset):
        dispatched = 0
        for movie in queryset:
            if not movie.file_movie:
                self.message_user(
                    request,
                    f"Filme '{movie.title_movie}' não possui arquivo de vídeo.",
                    level=messages.WARNING,
                )
                continue
            process_video_hls_task.delay(movie.id, "movie")
            dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"Tarefa de processamento HLS iniciada para {dispatched} filme(s).",
                level=messages.SUCCESS,
            )


@admin.register(Series)
class SerieAdmin(admin.ModelAdmin):
    list_display = ("id", "title_serie", "status_series")
    list_filter = ("status_series", "gener_serie")
    search_fields = ("title_serie", "description")


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title_episode",
        "duration_all",
        "has_hls",
        "has_sprites",
    )
    search_fields = ("title_episode", "description")

    @admin.display(boolean=True, description="HLS")
    def has_hls(self, obj: Episode) -> bool:
        return bool(obj.hls_file)

    @admin.display(boolean=True, description="Sprites")
    def has_sprites(self, obj: Episode) -> bool:
        return bool(obj.sprite_vtt)

    @admin.action(description="Gerar sprites e VTT dos episódios selecionados")
    def generate_sprites(self, request, queryset):
        dispatched = 0
        for episode in queryset:
            if not episode.file_episode:
                self.message_user(
                    request,
                    f"Episódio '{episode.title_episode}' não possui arquivo de vídeo.",
                    level=messages.WARNING,
                )
                continue
            generate_video_sprites_task.delay(episode.id, "episode")
            dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"Tarefa de geração de sprites iniciada para {dispatched} episódio(s).",
                level=messages.SUCCESS,
            )

    @admin.action(description="Reprocessar HLS dos episódios selecionados")
    def reprocess_hls(self, request, queryset):
        dispatched = 0
        for episode in queryset:
            if not episode.file_episode:
                self.message_user(
                    request,
                    f"Episódio '{episode.title_episode}' não possui arquivo de vídeo.",
                    level=messages.WARNING,
                )
                continue
            process_video_hls_task.delay(episode.id, "episode")
            dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"Tarefa de processamento HLS iniciada para {dispatched} episódio(s).",
                level=messages.SUCCESS,
            )


@admin.register(MoviesWatched)
class MoviesWatchedAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "movie_watched", "watched_at")
    list_filter = ("watched_at",)
    search_fields = ("user__email", "movie_watched__title_movie")


@admin.register(EpisodeWatched)
class EpisodeWatchedAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "episode_watched", "watched_at")
    list_filter = ("watched_at",)
    search_fields = ("user__email", "episode_watched__title_episode")