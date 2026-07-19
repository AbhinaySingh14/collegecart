from django.db import models
from django.conf import settings
from marketplace.models import Product


class Conversation(models.Model):
    # Links buyer, seller and the product being discussed
    # product can be null for support/admin conversations
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='conversations', null=True, blank=True)
    buyer      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='buying_conversations')
    seller     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='selling_conversations')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('buyer', 'seller')

    def __str__(self):
        if self.product:
            return f"{self.buyer} → {self.seller} about {self.product.title}"
        return f"Support: {self.buyer} → {self.seller}"


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    product      = models.ForeignKey(Product, on_delete=models.SET_NULL, related_name='forwarded_messages', null=True, blank=True)
    sender       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body         = models.TextField()
    timestamp    = models.DateTimeField(auto_now_add=True)
    is_read      = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender}: {self.body[:30]}"

    class Meta:
        ordering = ['timestamp']  # Oldest first — chat order
