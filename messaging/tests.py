from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Student
from marketplace.models import Category, Product
from .models import Conversation, Message


class ContactSellerTests(TestCase):
    def setUp(self):
        self.buyer = Student.objects.create_user(
            student_id='buyer1',
            email='buyer@example.com',
            full_name='Buyer One',
            password='password123',
        )
        self.seller = Student.objects.create_user(
            student_id='seller1',
            email='seller@example.com',
            full_name='Seller One',
            password='password123',
        )
        self.category = Category.objects.create(name='Books', slug='books')
        self.product = Product.objects.create(
            seller=self.seller,
            category=self.category,
            title='Calculus Textbook',
            description='Good condition',
            price='250.00',
            condition='used',
        )

    def test_contact_seller_opens_chat_with_pending_listing_without_sending_message(self):
        self.client.force_login(self.buyer)

        response = self.client.get(reverse('messaging:start_conversation', args=[self.product.pk]))

        conversation = Conversation.objects.get(buyer=self.buyer, seller=self.seller)
        expected_url = f"{reverse('messaging:conversation', args=[conversation.pk])}?product={self.product.pk}"
        self.assertRedirects(response, expected_url)
        self.assertEqual(Message.objects.count(), 0)

        chat_response = self.client.get(expected_url)
        self.assertContains(chat_response, self.product.title)

    def test_first_chat_message_sends_pending_listing_card(self):
        self.client.force_login(self.buyer)

        self.client.get(reverse('messaging:start_conversation', args=[self.product.pk]))
        conversation = Conversation.objects.get(buyer=self.buyer, seller=self.seller)

        response = self.client.post(reverse('messaging:conversation', args=[conversation.pk]), {
            'body': 'Is this still available?',
            'product': self.product.pk,
        })

        message = conversation.messages.get()
        self.assertRedirects(response, reverse('messaging:conversation', args=[conversation.pk]))
        self.assertEqual(conversation.product, self.product)
        self.assertEqual(message.product, self.product)
        self.assertEqual(message.body, 'Is this still available?')

    def test_ajax_message_response_includes_attached_listing_card_data(self):
        self.client.force_login(self.buyer)
        self.client.get(reverse('messaging:start_conversation', args=[self.product.pk]))
        conversation = Conversation.objects.get(buyer=self.buyer, seller=self.seller)

        response = self.client.post(
            reverse('messaging:conversation', args=[conversation.pk]),
            {
                'body': 'Can I pick this up today?',
                'product': self.product.pk,
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )

        data = response.json()
        self.assertEqual(data['status'], 'ok')
        self.assertEqual(data['product']['title'], self.product.title)
        self.assertEqual(data['product']['price'], str(self.product.price))

    def test_existing_conversation_can_forward_another_listing_card(self):
        other_product = Product.objects.create(
            seller=self.seller,
            category=self.category,
            title='Desk Lamp',
            description='Bright lamp',
            price='400.00',
            condition='like_new',
        )
        conversation = Conversation.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
        )
        Message.objects.create(
            conversation=conversation,
            product=self.product,
            sender=self.buyer,
            body="I'm interested in this item",
        )

        self.client.force_login(self.buyer)
        self.client.get(reverse('messaging:start_conversation', args=[other_product.pk]))
        self.client.post(reverse('messaging:conversation', args=[conversation.pk]), {
            'body': "I'm interested in this item",
            'product': other_product.pk,
        })
        response = self.client.get(reverse('messaging:conversation', args=[conversation.pk]))

        self.assertEqual(conversation.messages.filter(product__isnull=False).count(), 2)
        self.assertContains(response, 'Calculus Textbook')
        self.assertContains(response, 'Desk Lamp')

    def test_sender_can_delete_own_message_within_ten_minutes(self):
        conversation = Conversation.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
        )
        message = Message.objects.create(
            conversation=conversation,
            sender=self.buyer,
            body='Sent by mistake',
        )

        self.client.force_login(self.buyer)
        response = self.client.post(reverse('messaging:delete_message', args=[message.pk]))

        self.assertRedirects(response, reverse('messaging:conversation', args=[conversation.pk]))
        self.assertFalse(Message.objects.filter(pk=message.pk).exists())

    def test_sender_cannot_delete_message_after_ten_minutes(self):
        conversation = Conversation.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
        )
        message = Message.objects.create(
            conversation=conversation,
            sender=self.buyer,
            body='Too old to delete',
        )
        Message.objects.filter(pk=message.pk).update(
            timestamp=timezone.now() - timedelta(minutes=11)
        )

        self.client.force_login(self.buyer)
        response = self.client.post(reverse('messaging:delete_message', args=[message.pk]))

        self.assertRedirects(response, reverse('messaging:conversation', args=[conversation.pk]))
        self.assertTrue(Message.objects.filter(pk=message.pk).exists())

    def test_messages_older_than_thirty_days_are_deleted_on_messaging_access(self):
        conversation = Conversation.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            product=self.product,
        )
        old_message = Message.objects.create(
            conversation=conversation,
            sender=self.buyer,
            body='Old message',
        )
        fresh_message = Message.objects.create(
            conversation=conversation,
            sender=self.seller,
            body='Fresh message',
        )
        Message.objects.filter(pk=old_message.pk).update(
            timestamp=timezone.now() - timedelta(days=31)
        )

        self.client.force_login(self.buyer)
        self.client.get(reverse('messaging:inbox'))

        self.assertFalse(Message.objects.filter(pk=old_message.pk).exists())
        self.assertTrue(Message.objects.filter(pk=fresh_message.pk).exists())
