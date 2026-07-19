from django import template

register = template.Library()

@register.filter
def in_unread(conversation_id, unread_ids):
    """Check if a conversation ID is in the set of unread conversation IDs."""
    return conversation_id in unread_ids