from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver

from .models import SessionEvent


@receiver(user_logged_in)
def save_login(sender, request, user, **kwargs):
    SessionEvent.objects.create(user=user, kind='login')


@receiver(user_logged_out)
def save_logout(sender, request, user, **kwargs):
    # FLAW 5 (A09 Security Logging and Monitoring Failures): logouts are not saved, only logins
    pass
    # FIX: comment out pass and uncomment the two lines below
    # if user is not None:
    #     SessionEvent.objects.create(user=user, kind='logout')
