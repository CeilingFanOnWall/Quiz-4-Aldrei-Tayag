import random
import string
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils.text import slugify
from .models import Post

def random_string_generator(size=4, chars=string.ascii_lowercase + string.digits):
    return ''.join(random.choice(chars) for _ in range(size))

def unique_slug_generator(instance, new_slug=None):
    if new_slug is not None:
        slug = new_slug
    else:
        base = getattr(instance, 'title', None) or getattr(instance, 'content', None) or random_string_generator()
        slug = slugify(base)[:50]

    Klass = instance.__class__
    qs = Klass.objects.filter(slug=slug)
    if instance.pk:
        qs = qs.exclude(pk=instance.pk)
    if qs.exists():
        new_slug = f"{slug}-{random_string_generator(size=4)}"
        return unique_slug_generator(instance, new_slug=new_slug)
    return slug

@receiver(pre_save, sender=Post)
def add_slug_to_post(sender, instance, **kwargs):
    if not instance.slug or instance.slug == "":
        instance.slug = unique_slug_generator(instance)