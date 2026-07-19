from django import forms
from .models import Product, Demand, Auction


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', 'category', 'description', 'price', 'condition',
                  'image', 'image2', 'image3']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'image':  'Main Image',
            'image2': 'Image 2 (optional)',
            'image3': 'Image 3 (optional)',
        }


class DemandForm(forms.ModelForm):
    class Meta:
        model = Demand
        fields = ['title', 'description', 'budget']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe what you need...'}),
        }
        labels = {
            'budget': 'Budget (₹) — optional',
        }


class AuctionForm(forms.ModelForm):
    class Meta:
        model = Auction
        fields = ['title', 'description', 'image', 'image2', 'image3', 'starting_price', 'ends_at']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe your item...'}),
            'ends_at': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }
        labels = {
            'image': 'Main Image',
            'image2': 'Image 2 (optional)',
            'image3': 'Image 3 (optional)',
            'starting_price': 'Starting Price (₹)',
            'ends_at': 'Auction End Date & Time',
        }
