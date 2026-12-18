from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Notification, UserProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)
        Notification.objects.create(
            user=instance, title="Welcome to InterViva AI",
            body="Complete your profile so interview questions match your target role.", link="/profile")
