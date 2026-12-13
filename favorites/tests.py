from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from destinations.models import Destination
from .models import Favorite

class FavoritePrivacyTests(APITestCase):
    def setUp(self):
        self.a, self.b = User.objects.create_user("a", password="longpass123"), User.objects.create_user("b", password="longpass123")
        self.place = Destination.objects.create(city="Test", country="Test", slug="test", tagline="Test", image_url="https://example.com/test.jpg")
        Favorite.objects.create(user=self.a, destination=self.place)
    def test_favorites_are_private(self):
        self.client.force_authenticate(self.b)
        self.assertEqual(self.client.get("/api/favorites/").data["count"], 0)
