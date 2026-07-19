from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Category, Demand, Auction, Bid
from .forms import ProductForm, DemandForm, AuctionForm
from messaging.models import Conversation, Message


def home_view(request):
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()

    # Filter by category if selected
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # Filter by search query
    query = request.GET.get('q')
    if query:
        products = products.filter(title__icontains=query)

    return render(request, 'marketplace/home.html', {
        'products': products,
        'categories': categories,
        'selected_category': category_slug,
        'query': query,
    })



@login_required
def create_listing_view(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        product = form.save(commit=False)
        product.seller = request.user
        product.save()
        messages.success(request, f"Your listing has been posted successfully!")
        return redirect('marketplace:home')
    # Pass image slot names so the template can build the 3 picker cards
    image_fields = [('image', ''), ('image2', ''), ('image3', '')]
    return render(request, 'marketplace/create_listing.html', {
        'form': form,
        'image_fields': image_fields,
    })

def product_detail_view(request, pk):
    # get_object_or_404 → shows 404 page if product doesn't exist
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'marketplace/product_detail.html', {'product': product})

@login_required
def my_listings_view(request):
    # Filter products where seller is the logged-in user
    products = Product.objects.filter(seller=request.user)
    return render(request, 'marketplace/my_listings.html', {'products': products})


@login_required
def edit_listing_view(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # Security check — only the seller can edit their own listing
    if product.seller != request.user:
        return redirect('marketplace:home')

    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if form.is_valid():
        form.save()
        return redirect('marketplace:my_listings')

    # Pass existing image URLs for the card pickers to pre-fill
    image_slots = [
        ('image',  product.image.url  if product.image  else None),
        ('image2', product.image2.url if product.image2 else None),
        ('image3', product.image3.url if product.image3 else None),
    ]
    return render(request, 'marketplace/edit_listing.html', {
        'form': form,
        'product': product,
        'image_slots': image_slots,
    })

@login_required
def toggle_sold_view(request, pk):
    # Only accept POST — prevents accidental GET toggles
    if request.method != 'POST':
        return redirect('marketplace:my_listings')

    product = get_object_or_404(Product, pk=pk)

    # Only the seller can mark their own listing
    if product.seller != request.user:
        return redirect('marketplace:home')

    # Toggle between available and sold
    product.is_available = not product.is_available
    product.save()

    status = "available" if product.is_available else "sold"
    messages.success(request, f'"{product.title}" marked as {status}.')
    return redirect('marketplace:my_listings')



def demands_view(request):
    demands = Demand.objects.all()
    return render(request, 'marketplace/demands.html', {'demands': demands})


@login_required
def create_demand_view(request):
    form = DemandForm(request.POST or None)
    if form.is_valid():
        demand = form.save(commit=False)
        demand.requester = request.user
        demand.save()
        messages.success(request, "Your demand has been posted!")
        return redirect('marketplace:demands')
    return render(request, 'marketplace/create_demand.html', {'form': form})


@login_required
def fulfill_demand_view(request, pk):
    """Start a conversation with the demand requester."""
    demand = get_object_or_404(Demand, pk=pk)
    if demand.requester == request.user:
        messages.warning(request, "You can't fulfill your own demand.")
        return redirect('marketplace:demands')
    # Create a conversation about this demand with requester as buyer and current user as seller
    conv, created = Conversation.objects.get_or_create(
        buyer=demand.requester,
        seller=request.user,
        defaults={'product': None}
    )
    # Send an initial message
    Message.objects.create(
        conversation=conv,
        sender=request.user,
        body=f"Hi! I can help with your demand: {demand.title}"
    )
    messages.success(request, f"Conversation started with {demand.requester.full_name}!")
    return redirect('messaging:conversation', pk=conv.pk)


@login_required
def delete_demand_view(request, pk):
    """Allow the demand creator to delete their own demand."""
    demand = get_object_or_404(Demand, pk=pk)
    if demand.requester != request.user:
        messages.error(request, "You can only delete your own demands.")
        return redirect('marketplace:demands')
    if request.method == 'POST':
        demand.delete()
        messages.success(request, "Demand deleted successfully!")
        return redirect('marketplace:demands')
    return redirect('marketplace:demands')


def auctions_view(request):
    auctions = Auction.objects.filter(is_active=True)
    return render(request, 'marketplace/auctions.html', {'auctions': auctions})


def auction_detail_view(request, pk):
    auction = get_object_or_404(Auction, pk=pk)
    top_bids = auction.bids.all()[:3]
    bid_count = auction.bids.count()
    top_amount = auction.bids.first().amount if auction.bids.exists() else auction.starting_price
    return render(request, 'marketplace/auction_detail.html', {
        'auction': auction,
        'top_bids': top_bids,
        'bid_count': bid_count,
        'top_amount': top_amount,
    })


@login_required
def create_auction_view(request):
    form = AuctionForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        auction = form.save(commit=False)
        auction.seller = request.user
        auction.current_bid = auction.starting_price
        auction.save()
        messages.success(request, "Auction created successfully!")
        return redirect('marketplace:auctions')
    image_fields = [('image', ''), ('image2', ''), ('image3', '')]
    return render(request, 'marketplace/create_auction.html', {
        'form': form,
        'image_fields': image_fields,
    })


@login_required
def place_bid_view(request, pk):
    auction = get_object_or_404(Auction, pk=pk)
    if request.method != 'POST':
        return redirect('marketplace:auction_detail', pk=pk)
    if request.user == auction.seller:
        messages.error(request, "You can't bid on your own auction.")
        return redirect('marketplace:auction_detail', pk=pk)
    if not auction.is_active:
        messages.error(request, "This auction has ended.")
        return redirect('marketplace:auction_detail', pk=pk)
    amount = request.POST.get('amount')
    if not amount:
        messages.error(request, "Please enter a bid amount.")
        return redirect('marketplace:auction_detail', pk=pk)
    try:
        amount = float(amount)
    except ValueError:
        messages.error(request, "Invalid bid amount.")
        return redirect('marketplace:auction_detail', pk=pk)
    min_bid = float(auction.current_bid or auction.starting_price)
    if amount <= min_bid:
        messages.error(request, f"Bid must be higher than ₹{min_bid:.0f}")
        return redirect('marketplace:auction_detail', pk=pk)
    Bid.objects.create(auction=auction, bidder=request.user, amount=amount)
    auction.current_bid = amount
    auction.current_bidder = request.user
    auction.save()
    messages.success(request, f"Your bid of ₹{amount:.0f} has been placed!")
    return redirect('marketplace:auction_detail', pk=pk)


def safety_tips_view(request):
    return render(request, 'marketplace/safety_tips.html')


@login_required
def delete_listing_view(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # Security check — only the seller can delete their own listing
    if product.seller != request.user:
        return redirect('marketplace:home')

    if request.method == 'POST':
        product.delete()
        messages.success(request, f"Your listing has been deleted successfully!")
        return redirect('marketplace:my_listings')
    return render(request, 'marketplace/delete_listing.html', {'product': product})
