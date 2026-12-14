from filmes.services.sprites import get_video_duration, generate_video_sprites
from filmes.services.process import process_video_to_hls
from celery.exceptions import SoftTimeLimitExceeded
import logging, shutil, tempfile, os, math
from celery import shared_task
from datetime import timedelta
from pathlib import Path
from .models import Movies, Episode, VideoSprite
from filmes.urls import normalize_local_s3_url_to_service


logger = logging.getLogger(__name__)


@shared_task(
    name="calculate_video_duration", bind=True, max_retries=3, default_retry_delay=60
)
def calculate_video_duration(self, object_id, model_type):
    instance = None

    try:
        if model_type == "movie":
            instance = Movies.objects.get(id=object_id)
            file_field = instance.file_movie
        
        elif model_type == "episode":
            instance = Episode.objects.get(id=object_id)
            file_field = instance.file_episode

        else:
            logger.error(f"Tipo de modelo inválido: {model_type}")
            return

        if not file_field:
            return

        video_source = getattr(file_field, "path", None) or file_field.url
        duration = get_video_duration(video_source)

        instance.duration_all = timedelta(seconds=duration)
        instance.save(update_fields=["duration_all"])
        logger.info(f"Duração de {model_type}: {object_id} atualizada.")

    except (Movies.DoesNotExist, Episode.DoesNotExist):
        logger.error(f"{model_type} com ID {object_id} não encontrado.")
    except Exception as e:
        raise self.retry(exc=e)


@shared_task(
    name="process_video_hls_task", bind=True, soft_time_limit=14400, time_limit=14500
)
def process_video_hls_task(self, object_id, model_type):
    movie_details = None
    serie_details = None
    
    try:
        if model_type == "movie":
            movie_details = Movies.objects.get(id=object_id)
        elif model_type == "episode":
            serie_details = Episode.objects.get(id=object_id)
        else:
            raise ValueError(f"Tipo de modelo inválido: {model_type}")
    except Exception as e:
        logger.exception("Erro ao processar HLS para %s #%s", model_type, object_id)
        raise self.retry(exc=e)
    
    temp_dir = tempfile.mkdtemp()
    instance = movie_details or serie_details

    try:
        process_video_to_hls(instance, temp_dir)

    except SoftTimeLimitExceeded as stle:
        logger.exception("SoftTimeLimitExceeded for video %s", instance.id, exc_info=stle)
        shutil.rmtree(temp_dir, ignore_errors=True)
    except Exception as e:
        logger.exception("Unexpected error processing video %s", instance.id, exc_info=e)
        shutil.rmtree(temp_dir, ignore_errors=True)


@shared_task(
    name="generate_video_sprites_task", bind=True, soft_time_limit=1800, time_limit=1920
)
def generate_video_sprites_task(self, object_id, model_type):
    instance = None
    file_field = None
    
    try:
        if model_type == "movie":
            instance = Movies.objects.get(id=object_id)
            file_field = instance.file_movie
        elif model_type == "episode":
            instance = Episode.objects.get(id=object_id)
            file_field = instance.file_episode
        else:
            logger.error(f"Tipo de modelo inválido: {model_type}")
            return

        if not file_field:
            return

        video_url = normalize_local_s3_url_to_service(file_field.url)
        field_name = Path(file_field.name)
    except (Movies.DoesNotExist, Episode.DoesNotExist):
        logger.error(f"{model_type} com ID {object_id} não encontrado.")
        return

    temp_dir = tempfile.mkdtemp()


    try:
        duration = get_video_duration(video_url)

        if duration <= 0:
            return

        generate_video_sprites(instance, video_url, str(temp_dir))

        field_dir = field_name.parent
        relative_image_path = (field_dir / "sprites" / "sprite.jpg").as_posix()
        relative_vtt_path = (field_dir / "sprites" / "thumbnails.vtt").as_posix()

        storage = file_field.storage
        s3_client = storage.connection.meta.client
        bucket_name = storage.bucket_name

        sprite_local = Path(temp_dir) / "sprite.jpg"
        vtt_local = Path(temp_dir) / "thumbnails.vtt"

        if sprite_local.exists():
            s3_client.upload_file(
                str(sprite_local),
                bucket_name,
                relative_image_path,
                ExtraArgs={"ContentType": "image/jpeg"},
            )

        if vtt_local.exists():
            s3_client.upload_file(
                str(vtt_local),
                bucket_name,
                relative_vtt_path,
                ExtraArgs={"ContentType": "text/vtt"},
            )

        VideoSprite.objects.update_or_create(
            movie=instance if model_type == "movie" else None,
            episode=instance if model_type == "episode" else None,
            defaults={
                "start_time": 0,
                "end_time": duration,
                "interval": 10,
                "columns": 5,
                "rows": math.ceil((duration / 10) / 5),
                "frame_width": 160,
                "image": relative_image_path,
            },
        )

        instance.sprite_vtt = relative_vtt_path
        instance.save(update_fields=["sprite_vtt"])
    except SoftTimeLimitExceeded:
        logger.exception(f"Tempo esgotado para gerar sprites de {object_id}")
        raise self.retry(countdown=60)
    except Exception as e:
        logger.exception(f"Erro inesperado nos sprites de {object_id}")
        raise self.retry(exc=e)
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


