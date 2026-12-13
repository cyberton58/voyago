from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from destinations.models import Destination
from .models import TravelPreference


class AccountFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.lisbon = Destination.objects.create(city="Lisbon", country="Portugal", slug="lisbon", tagline="Food and tiled lanes", description="Food culture and markets", image_url="https://example.com/lisbon.jpg", daily_min=80, daily_max=150, flight_min=300, flight_max=600, best_for="food")

    def register_and_login(self, username):
        registered = self.client.post("/api/auth/register/", {"username": username, "email": f"{username}@example.com", "password": "strong-password-123"}, format="json")
        self.assertEqual(registered.status_code, 201)
        response = self.client.post("/api/auth/token/", {"username": f"{username}@example.com", "password": "strong-password-123"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response

    def test_guest_pages_and_private_api(self):
        guest = APIClient()
        self.assertEqual(guest.get("/").status_code, 200)
        self.assertEqual(guest.get("/dashboard/").status_code, 302)
        self.assertEqual(guest.get("/onboarding/").status_code, 302)
        self.assertEqual(guest.get("/api/preferences/").status_code, 401)
        self.assertEqual(guest.get("/api/dashboard/").status_code, 401)

    def test_registration_login_onboarding_dashboard_and_logout(self):
        self.register_and_login("traveler")
        # Login establishes a server session so protected HTML routes and / use server-side auth too.
        browser = APIClient()
        token_response = browser.post("/api/auth/token/", {"username": "traveler", "password": "strong-password-123"}, format="json")
        self.assertEqual(token_response.status_code, 200)
        self.assertEqual(browser.get("/").status_code, 302)
        self.assertEqual(browser.get("/dashboard/").status_code, 200)
        self.assertEqual(browser.get("/onboarding/").status_code, 200)
        browser.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")
        preferences = browser.post("/api/preferences/", {"budget_min": "300", "budget_max": "1800", "interests": ["food", "culture"], "travel_style": "standard", "preferred_destinations": ["lisbon"], "duration_min": 4, "duration_max": 8}, format="json")
        self.assertEqual(preferences.status_code, 201)
        self.assertTrue(TravelPreference.objects.filter(user__username="traveler").exists())
        self.assertEqual(browser.get("/api/dashboard/").data["preference_ready"], True)
        recs = browser.get("/api/recommendations/")
        self.assertEqual(recs.status_code, 200)
        self.assertEqual(recs.data["results"][0]["destination"]["slug"], "lisbon")
        self.assertIn("food", recs.data["results"][0]["matched_interests"])
        logged_out = browser.post("/api/auth/logout/")
        self.assertEqual(logged_out.status_code, 204)
        self.assertEqual(browser.get("/").status_code, 200)
        self.assertEqual(browser.get("/dashboard/").status_code, 302)

    def test_preferences_are_user_scoped_and_validate_ranges(self):
        first = User.objects.create_user("first", password="irrelevant")
        second = User.objects.create_user("second", password="irrelevant")
        TravelPreference.objects.create(user=first, budget_min=500, budget_max=2000, interests=["nature"], travel_style="budget", duration_min=3, duration_max=6)
        self.client.force_authenticate(second)
        self.assertEqual(self.client.get("/api/preferences/").data["interests"], [])
        self.assertEqual(self.client.get("/api/recommendations/").status_code, 409)
        bad = self.client.post("/api/preferences/", {"budget_min": 2000, "budget_max": 400, "interests": ["food"], "travel_style": "standard", "duration_min": 3, "duration_max": 4}, format="json")
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(TravelPreference.objects.filter(user=second).count(), 0)
