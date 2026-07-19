from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image
from io import BytesIO
import os


def validate_image_size(image):
    """Reject images larger than 10MB before they're saved."""
    max_size_mb = 10
    if image.size > max_size_mb * 1024 * 1024:
        raise ValidationError(
            f'Image too large ({image.size / 1024 / 1024:.1f}MB). Maximum allowed is {max_size_mb}MB.'
        )


def compress_image(image_field):
    if not image_field or getattr(image_field, '_committed', True):
        return image_field

    img = Image.open(image_field)
    img = img.convert('RGB')

    output = BytesIO()
    img.save(output, format='JPEG', quality=75, optimize=True)
    output.seek(0)

    name, _ = os.path.splitext(image_field.name)
    return ContentFile(output.read(), name=f'{name}.jpg')


class ImageCompressMixin(models.Model):
    """Abstract mixin that compresses image/image2/image3 before saving."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for field_name in ['image', 'image2', 'image3']:
            image = getattr(self, field_name, None)
            if image is None:
                continue
            compressed = compress_image(image)
            if compressed is not image:
                setattr(self, field_name, compressed)
        super().save(*args, **kwargs)


class Category(models.Model):
    # e.g. Books, Electronics, Notes, Clothing
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)  # Used in URLs e.g. /category/books/

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"


class Product(ImageCompressMixin, models.Model):

    CONDITION_CHOICES = [
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('used', 'Used'),
    ]

    seller       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='listings')
    category     = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    price        = models.DecimalField(max_digits=8, decimal_places=2)
    condition    = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='used')
    image        = models.ImageField(upload_to='products/', blank=True, null=True, validators=[validate_image_size])
    image2       = models.ImageField(upload_to='products/', blank=True, null=True, validators=[validate_image_size])
    image3       = models.ImageField(upload_to='products/', blank=True, null=True, validators=[validate_image_size])
    is_available = models.BooleanField(default=True)  # Set to False when sold
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.seller.full_name}"

    class Meta:
        ordering = ['-created_at']


class Auction(ImageCompressMixin, models.Model):
    seller       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='auctions')
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    image        = models.ImageField(upload_to='auctions/', blank=True, null=True, validators=[validate_image_size])
    image2       = models.ImageField(upload_to='auctions/', blank=True, null=True, validators=[validate_image_size])
    image3       = models.ImageField(upload_to='auctions/', blank=True, null=True, validators=[validate_image_size])
    starting_price = models.DecimalField(max_digits=8, decimal_places=2)
    current_bid  = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    current_bidder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='winning_bids')
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    ends_at      = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.title} by {self.seller.full_name}"

    class Meta:
        ordering = ['-created_at']


class Bid(models.Model):
    auction    = models.ForeignKey(Auction, on_delete=models.CASCADE, related_name='bids')
    bidder     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bids')
    amount     = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-amount']

    def __str__(self):
        return f"{self.bidder.full_name} — ₹{self.amount} on {self.auction.title}"


class Demand(models.Model):
    requester    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='demands')
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    budget       = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True, help_text="Approx. budget")
    is_fulfilled = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.requester.full_name}"

    class Meta:
        ordering = ['-created_at']
