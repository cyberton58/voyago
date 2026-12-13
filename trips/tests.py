from datetime import date, timedelta
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from destinations.models import Destination
from .models import Trip

class TripPermissionTests(APITestCase):
    def setUp(self):
        self.a, self.b = User.objects.create_user("a", password="longpass123"), User.objects.create_user("b", password="longpass123")
        self.place = Destination.objects.create(city="Test", country="Test", slug="test", tagline="Test", image_url="https://example.com/test.jpg")
        self.trip = Trip.objects.create(user=self.a, destination=self.place, origin="Home", start_date=date.today()+timedelta(days=10), end_date=date.today()+timedelta(days=15), travelers=1)
    def test_user_sees_only_own_trips(self):
        self.client.force_authenticate(self.b)
        self.assertEqual(self.client.get("/api/trips/").data["count"], 0)
        self.assertEqual(self.client.get(f"/api/trips/{self.trip.id}/").status_code, 404)
    def test_create_assigns_authenticated_owner(self):
        self.client.force_authenticate(self.b)
        r = self.client.post("/api/trips/", {"destination": "test", "origin": "Home", "start_date": str(date.today()+timedelta(days=20)), "end_date": str(date.today()+timedelta(days=25)), "travelers": 2}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Trip.objects.get(id=r.data["id"]).user, self.b)
