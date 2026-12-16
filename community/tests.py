from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from catalog.models import Category
from listings.models import Listing
from .models import Favorite, Conversation, Message, Deal, Review

User = get_user_model()

class CommunityWorkflowTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(email="seller@test.local", password="StrongPass!123", email_verified=True)
        self.buyer = User.objects.create_user(email="buyer@test.local", password="StrongPass!123", email_verified=True)
        self.outsider = User.objects.create_user(email="outsider@test.local", password="StrongPass!123", email_verified=True)
        category = Category.objects.create(name="Тестовая категория")
        self.listing = Listing.objects.create(user=self.seller, category=category, title="Тестовый товар",
            description="Описание", price="100.00", condition="good", deal_type="sale")

    def test_favorite_requires_login_and_can_be_toggled(self):
        url = reverse("community:favorite_toggle", args=[self.listing.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.client.force_login(self.buyer)
        self.client.post(url)
        self.assertTrue(Favorite.objects.filter(user=self.buyer, listing=self.listing).exists())
        self.client.post(url)
        self.assertFalse(Favorite.objects.filter(user=self.buyer, listing=self.listing).exists())

    def test_chat_is_only_visible_to_participants(self):
        self.client.force_login(self.buyer)
        self.client.get(reverse("community:start_chat", args=[self.listing.pk]))
        chat = Conversation.objects.get(listing=self.listing, buyer=self.buyer)
        response = self.client.post(reverse("community:chat", args=[chat.pk]), {"body": "Здравствуйте"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Message.objects.filter(conversation=chat, sender=self.buyer).exists())
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get(reverse("community:chat", args=[chat.pk])).status_code, 403)

    def test_deal_lifecycle_and_review(self):
        self.client.force_login(self.buyer)
        self.client.post(reverse("community:create_deal", args=[self.listing.pk]))
        deal = Deal.objects.get(listing=self.listing, buyer=self.buyer)
        self.client.force_login(self.seller)
        self.assertEqual(self.client.post(reverse("community:deal_status", args=[deal.pk, "completed"])).status_code, 403)
        self.client.post(reverse("community:deal_status", args=[deal.pk, "accepted"]))
        self.client.post(reverse("community:deal_status", args=[deal.pk, "completed"]))
        deal.refresh_from_db()
        self.listing.refresh_from_db()
        self.assertEqual(deal.status, Deal.Status.COMPLETED)
        self.assertEqual(self.listing.status, Listing.Status.SOLD)
        self.client.force_login(self.buyer)
        response = self.client.post(reverse("community:review", args=[deal.pk]), {"rating": 5, "text": "Отлично"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Review.objects.filter(deal=deal, author=self.buyer).exists())

    def test_exchange_listing_uses_chat_not_purchase_request(self):
        self.listing.deal_type = Listing.DealType.EXCHANGE
        self.listing.save(update_fields=["deal_type"])
        self.client.force_login(self.buyer)
        self.client.post(reverse("community:create_deal", args=[self.listing.pk]))
        self.assertFalse(Deal.objects.filter(listing=self.listing).exists())
