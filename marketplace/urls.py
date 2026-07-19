from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('listing/new/', views.create_listing_view, name='create_listing'),
    path('listing/<int:pk>/', views.product_detail_view, name='product_detail'),
    path('my-listings/', views.my_listings_view, name='my_listings'),
    path('listing/<int:pk>/edit/', views.edit_listing_view, name='edit_listing'),
    path('listing/<int:pk>/delete/', views.delete_listing_view, name='delete_listing'),
    path('listing/<int:pk>/toggle-sold/', views.toggle_sold_view, name='toggle_sold'),
    path('safety-tips/', views.safety_tips_view, name='safety_tips'),
    path('demands/', views.demands_view, name='demands'),
    path('demand/new/', views.create_demand_view, name='create_demand'),
    path('demand/<int:pk>/fulfill/', views.fulfill_demand_view, name='fulfill_demand'),
    path('demand/<int:pk>/delete/', views.delete_demand_view, name='delete_demand'),
    path('auctions/', views.auctions_view, name='auctions'),
    path('auction/new/', views.create_auction_view, name='create_auction'),
    path('auction/<int:pk>/', views.auction_detail_view, name='auction_detail'),
    path('auction/<int:pk>/bid/', views.place_bid_view, name='place_bid'),
]
