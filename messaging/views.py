from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as flash_messages
from django.http import JsonResponse
from django.urls import reverse
from django.utils.http import urlencode
from django.db.models import Q
from .models import Conversation, Message
from .utils import can_delete_message, delete_old_messages
from marketplace.models import Product
from accounts.models import Student


@login_required
def contact_admin_view(request):
    """Start or get a support conversation with the admin (student 2400803)."""
    admin = get_object_or_404(Student, student_id='2400803')
    if request.user == admin:
        return redirect('messaging:inbox')
    # Get or create a support conversation with the admin
    conversation, created = Conversation.objects.get_or_create(
        buyer=request.user,
        seller=admin,
        defaults={'product': None}
    )
    return redirect('messaging:conversation', pk=conversation.pk)


@login_required
def start_direct_conversation_view(request, student_id):
    """Redirect to existing conversation, or to compose view (nothing created until first message)."""
    other_user = get_object_or_404(Student, student_id=student_id)
    if request.user == other_user:
        return redirect('accounts:public_profile', student_id=student_id)
    # Find existing conversation in either direction
    conversation = Conversation.objects.filter(
        Q(buyer=request.user, seller=other_user) |
        Q(buyer=other_user, seller=request.user)
    ).first()
    if conversation:
        return redirect('messaging:conversation', pk=conversation.pk)
    return redirect('messaging:new_conversation', student_id=student_id)


@login_required
def inbox_view(request):
    delete_old_messages()
    # Get all conversations where the user is either buyer or seller
    conversations = Conversation.objects.filter(
        buyer=request.user
    ) | Conversation.objects.filter(
        seller=request.user
    )
    conversations = conversations.order_by('-created_at')
    
    # Get IDs of conversations with unread messages
    unread_ids = set()
    for convo in conversations:
        if convo.messages.exclude(sender=request.user).filter(is_read=False).exists():
            unread_ids.add(convo.pk)
    
    return render(request, 'messaging/inbox.html', {
        'conversations': conversations,
        'unread_ids': unread_ids,
    })


@login_required
def start_conversation_view(request, product_pk):
    delete_old_messages()
    product = get_object_or_404(Product, pk=product_pk)

    # Buyer can't message themselves
    if product.seller == request.user:
        return redirect('marketplace:product_detail', pk=product_pk)

    # Find existing conversation in either direction
    conversation = Conversation.objects.filter(
        Q(buyer=request.user, seller=product.seller) |
        Q(buyer=product.seller, seller=request.user)
    ).first()

    if conversation:
        # Update product reference if changed
        if conversation.product != product:
            conversation.product = product
            conversation.save(update_fields=['product'])
        url = reverse('messaging:conversation', args=[conversation.pk])
        return redirect(f'{url}?{urlencode({"product": product.pk})}')

    # No existing conversation — go to compose view with product context (nothing created yet)
    url = reverse('messaging:new_conversation', kwargs={'student_id': product.seller.student_id})
    return redirect(f'{url}?{urlencode({"product": product.pk})}')


@login_required
def new_conversation_view(request, student_id):
    """Compose view — shows empty chat UI. Conversation is only created when first message is sent."""
    other_user = get_object_or_404(Student, student_id=student_id)
    if request.user == other_user:
        return redirect('accounts:public_profile', student_id=student_id)

    # If a conversation already exists between these two users, go there instead
    existing = Conversation.objects.filter(
        Q(buyer=request.user, seller=other_user) |
        Q(buyer=other_user, seller=request.user)
    ).first()
    if existing:
        url = reverse('messaging:conversation', args=[existing.pk])
        product_pk = request.GET.get('product')
        if product_pk:
            return redirect(f'{url}?{urlencode({"product": product_pk})}')
        return redirect('messaging:conversation', pk=existing.pk)

    # Resolve optional product context (from product detail page)
    product_pk = request.GET.get('product') or request.POST.get('product')
    pending_product = None
    if product_pk:
        pending_product = Product.objects.filter(pk=product_pk, seller=other_user).first()

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

        if body:
            # Re-check in case a race created it between GET and POST
            conversation = Conversation.objects.filter(
                Q(buyer=request.user, seller=other_user) |
                Q(buyer=other_user, seller=request.user)
            ).first()
            if not conversation:
                conversation = Conversation.objects.create(
                    buyer=request.user,
                    seller=other_user,
                    product=pending_product
                )
            msg = Message.objects.create(
                conversation=conversation,
                sender=request.user,
                body=body
            )
            if is_ajax:
                return JsonResponse({
                    'status': 'ok',
                    'id': msg.pk,
                    'body': msg.body,
                    'timestamp': msg.timestamp.strftime('%H:%M'),
                    'can_delete': can_delete_message(request.user, msg),
                    'delete_url': reverse('messaging:delete_message', args=[msg.pk]),
                })
            return redirect('messaging:conversation', pk=conversation.pk)

        elif is_ajax:
            return JsonResponse({'status': 'error', 'message': 'Empty message'})
        return redirect('messaging:new_conversation', student_id=student_id)

    return render(request, 'messaging/conversation.html', {
        'conversation': None,
        'chat_messages': [],
        'other': other_user,
        'pending_product': pending_product,
        'deletable_message_ids': [],
    })


@login_required
def conversation_view(request, pk):
    delete_old_messages()
    conversation = get_object_or_404(Conversation, pk=pk)

    # Only buyer or seller can view this conversation
    if request.user not in [conversation.buyer, conversation.seller]:
        return redirect('messaging:inbox')

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if body:
            attached_product = None
            product_pk = request.POST.get('product')
            other = conversation.seller if request.user == conversation.buyer else conversation.buyer
            if product_pk:
                attached_product = Product.objects.filter(pk=product_pk, seller=other).first()
            msg = Message.objects.create(
                conversation=conversation,
                product=attached_product,
                sender=request.user,
                body=body
            )
            if is_ajax:
                response = {
                    'status': 'ok',
                    'id': msg.pk,
                    'body': msg.body,
                    'timestamp': msg.timestamp.strftime('%H:%M'),
                    'can_delete': can_delete_message(request.user, msg),
                    'delete_url': reverse('messaging:delete_message', args=[msg.pk]),
                }
                if attached_product:
                    response['product'] = {
                        'url': reverse('marketplace:product_detail', args=[attached_product.pk]),
                        'title': attached_product.title,
                        'price': str(attached_product.price),
                        'category': attached_product.category.name,
                        'condition': attached_product.get_condition_display(),
                        'image': attached_product.image.url if attached_product.image else '',
                    }
                return JsonResponse(response)
        elif is_ajax:
            # Return JSON error for empty body instead of a redirect (which breaks JS)
            return JsonResponse({'status': 'error', 'message': 'Empty message'})
        return redirect('messaging:conversation', pk=pk)

    # Mark messages sent by the other person as read
    conversation.messages.exclude(sender=request.user).update(is_read=True)
    chat_messages = conversation.messages.all()
    # Determine the other person in the chat
    other = conversation.seller if request.user == conversation.buyer else conversation.buyer
    pending_product = None
    product_pk = request.GET.get('product')
    if product_pk:
        pending_product = Product.objects.filter(pk=product_pk, seller=other).first()
    deletable_message_ids = [
        message.pk for message in chat_messages
        if can_delete_message(request.user, message)
    ]
    return render(request, 'messaging/conversation.html', {
        'conversation': conversation,
        'chat_messages': chat_messages,
        'other': other,
        'pending_product': pending_product,
        'deletable_message_ids': deletable_message_ids,
    })


@login_required
def delete_message_view(request, message_pk):
    delete_old_messages()
    message = get_object_or_404(Message.objects.select_related('conversation', 'sender'), pk=message_pk)
    conversation = message.conversation

    if request.user not in [conversation.buyer, conversation.seller]:
        return redirect('messaging:inbox')

    if request.method != 'POST':
        return redirect('messaging:conversation', pk=conversation.pk)

    if not can_delete_message(request.user, message):
        flash_messages.error(request, 'You can only delete your own messages within 10 minutes.')
        return redirect('messaging:conversation', pk=conversation.pk)

    message.delete()
    flash_messages.success(request, 'Message deleted.')
    return redirect('messaging:conversation', pk=conversation.pk)
