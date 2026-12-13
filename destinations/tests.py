from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Destination


class WorldDestinationCatalogTests(TestCase):
    def test_seed_includes_world_countries_and_is_idempotent(self):
        call_command("seed_destinations", verbosity=0)
        first_count = Destination.objects.count()
        self.assertGreaterEqual(first_count, 240)
        for country in ("Uzbekistan", "Japan", "Brazil", "South Africa", "Palestine", "Vatican City"):
            self.assertTrue(Destination.objects.filter(country=country).exists(), country)
        call_command("seed_destinations", verbosity=0)
        self.assertEqual(Destination.objects.count(), first_count)

    def test_catalog_api_returns_all_countries_on_first_page(self):
        call_command("seed_destinations", verbosity=0)
        response = APIClient().get("/api/destinations/")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.data["count"], 240)
        self.assertGreaterEqual(len(response.data["results"]), 240)
