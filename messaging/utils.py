from datetime import timedelta

from django.utils import timezone

from .models import Message


MESSAGE_DELETE_WINDOW = timedelta(minutes=10)
MESSAGE_RETENTION_PERIOD = timedelta(days=7)


def can_delete_message(user, message):
    return (
        message.sender_id == user.id
        and timezone.now() - message.timestamp <= MESSAGE_DELETE_WINDOW
    )


def delete_old_messages():
    cutoff = timezone.now() - MESSAGE_RETENTION_PERIOD
    return Message.objects.filter(timestamp__lt=cutoff).delete()
