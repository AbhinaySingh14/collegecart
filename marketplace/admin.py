from django.contrib import admin
from .models import Category, Product, Demand, Auction, Bid


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    # Auto-fill the slug field from the name as you type
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name', 'slug')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display  = ('title', 'seller', 'category', 'price', 'condition', 'is_available', 'created_at')
    list_filter   = ('condition', 'is_available', 'category')
    search_fields = ('title', 'seller__student_id')


@admin.register(Demand)
class DemandAdmin(admin.ModelAdmin):
    list_display  = ('title', 'requester', 'budget', 'is_fulfilled', 'created_at')
    list_filter   = ('is_fulfilled',)
    search_fields = ('title', 'requester__student_id')


@admin.register(Auction)
class AuctionAdmin(admin.ModelAdmin):
    list_display  = ('title', 'seller', 'starting_price', 'current_bid', 'is_active', 'created_at')
    list_filter   = ('is_active',)
    search_fields = ('title', 'seller__student_id')
    fields = ('seller', 'title', 'description', 'image', 'image2', 'image3', 'starting_price', 'current_bid', 'current_bidder', 'is_active', 'ends_at')


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display  = ('auction', 'bidder', 'amount', 'created_at')
    search_fields = ('bidder__student_id', 'auction__title')
