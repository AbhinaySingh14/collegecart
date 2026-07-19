from .models import Message
from django.db.models import Q


def unread_message_count(request):
    if request.user.is_authenticated:
        # Count messages NOT sent by me, that I haven't read,
        # in any conversation where I'm either the buyer or seller
        count = Message.objects.filter(
            Q(conversation__buyer=request.user) | Q(conversation__seller=request.user),
            is_read=False
        ).exclude(sender=request.user).count()
        return {'unread_count': count}
    return {'unread_count': 0}
