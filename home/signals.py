from django.db.models.signals import post_save
from .views import resize_and_save_poster
from filmes.models import Series, Movies
from django.dispatch import receiver


@receiver(post_save, sender=Series)
def generate_responsive_posters(sender, instance, created, **kwargs):
    if not created:
        return

    from .views import resize_and_save_poster

    poster_field = None
    if sender is Series and getattr(instance, "serie_poster", None):
        poster_field = instance.serie_poster
    elif sender is Movies and getattr(instance, "poster", None):
        poster_field = instance.poster

    if not poster_field or not poster_field.name:
        return

    base_name = f"{sender.__name__}-{instance.pk}"
    paths = resize_and_save_poster(poster_field, base_name)
    if not paths:
        return

    field_map = {
        "400w": "poster_400w",
        "800w": "poster_800w",
        "1200w": "poster_1200w",
    }
    update_fields = []
    for key, attr_name in field_map.items():
        if key in paths and hasattr(instance, attr_name):
            setattr(instance, attr_name, paths[key])
            update_fields.append(attr_name)

    if update_fields:
        instance.save(update_fields=update_fields)
        
