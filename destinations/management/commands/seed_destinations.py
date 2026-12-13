import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils import timezone
from datetime import timedelta
from destinations.models import Destination
from flights.models import Flight

PLACES = [
    ("Lisbon", "Portugal", "Slow days, tiled streets, golden light.", "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?auto=format&fit=crop&w=1200&q=85", "WALKABLE CITY"),
    ("Kyoto", "Japan", "A quieter kind of wonder.", "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=1200&q=85", "CULTURE & CALM"),
    ("Marrakech", "Morocco", "Get lost, then find your way.", "https://images.unsplash.com/photo-1539020140153-e479b8c22e70?auto=format&fit=crop&w=1200&q=85", "A FEAST FOR THE SENSES"),
    ("Amalfi", "Italy", "Sea air and the scenic route.", "https://images.unsplash.com/photo-1533587851505-d119e13fa0d7?auto=format&fit=crop&w=1200&q=85", "COASTAL DAYDREAM"),
    ("Mexico City", "Mexico", "Big city energy, little café moments.", "https://images.unsplash.com/photo-1518105779142-d975f22f1b0a?auto=format&fit=crop&w=1200&q=85", "CITY OF CONTRASTS"),
    ("Bali", "Indonesia", "Make room for a slower rhythm.", "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=85", "FIND YOUR FLOW"),
    ("Barcelona", "Spain", "Art, architecture, and long lunches.", "https://images.unsplash.com/photo-1583422409516-2895a77efded?auto=format&fit=crop&w=1200&q=85", "CITY BY THE SEA"),
    ("Cape Town", "South Africa", "Mountain mornings, ocean afternoons.", "https://images.unsplash.com/photo-1580060839134-75a5edca2e99?auto=format&fit=crop&w=1200&q=85", "WILDLY BEAUTIFUL"),
    ("Reykjavik", "Iceland", "A small city with a big outside.", "https://images.unsplash.com/photo-1476610182048-b716b8518aae?auto=format&fit=crop&w=1200&q=85", "NATURE, CLOSE BY"),
]

class Command(BaseCommand):
    help = "Load the curated starter destinations and the world country catalog. Safe to run more than once."
    def handle(self, *args, **options):
        for city, country, tagline, image, best_for in PLACES:
            Destination.objects.update_or_create(slug=city.lower().replace(" ", "-"), defaults={"city": city, "country": country, "tagline": tagline, "description": f"Plan a thoughtful trip to {city}, {country}.", "image_url": image, "daily_min": 95, "daily_max": 260, "flight_min": 380, "flight_max": 980, "best_for": best_for})
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(PLACES)} destinations."))
        country_file = Path(__file__).resolve().parents[2] / "data" / "countries.json"
        countries = json.loads(country_file.read_text(encoding="utf-8"))["countries"]
        current_countries = {name.casefold() for name in Destination.objects.values_list("country", flat=True)}
        region_photos = {
            "Africa": PLACES[2][3],
            "Americas": PLACES[4][3],
            "Asia": PLACES[1][3],
            "Europe": PLACES[0][3],
            "Oceania": PLACES[5][3],
            "Other": PLACES[8][3],
        }
        added = 0
        for item in countries:
            name = item["name"].strip()
            if name.casefold() in current_countries:
                continue
            capital = item["capital"].strip()
            region = item.get("region") or "Other"
            city_slug = slugify(capital)[:42].strip("-") or item["code"].lower()
            slug = f"{city_slug}-{item['code'].lower()}"
            if region in ("Africa", "Asia"):
                daily_min, daily_max = 55, 190
            elif region in ("Europe", "Oceania"):
                daily_min, daily_max = 85, 290
            else:
                daily_min, daily_max = 70, 240
            Destination.objects.update_or_create(slug=slug, defaults={
                "city": capital,
                "country": name,
                "tagline": f"Discover {capital} and the landscapes and culture of {name}.",
                "description": f"Explore {capital}, the capital of {name}, in {item.get('subregion') or region}.",
                "image_url": region_photos.get(region, PLACES[8][3]),
                "daily_min": daily_min,
                "daily_max": daily_max,
                "flight_min": 350,
                "flight_max": 1200,
                "best_for": f"Explore {region}",
            })
            current_countries.add(name.casefold())
            added += 1
        self.stdout.write(self.style.SUCCESS(f"Added {added} country and territory destinations; {len(current_countries)} countries/territories are represented."))
        # Keep demo fares deterministic and up to date each time the seed is refreshed.
        depart = timezone.now() + timedelta(days=28)
        for place, airline, number, price, hours in [("Lisbon", "TAP Air Portugal", "TP 204", 612, 7), ("Lisbon", "Iberia", "IB 6250", 548, 9), ("Kyoto", "Japan Airlines", "JL 005", 884, 14), ("Marrakech", "Royal Air Maroc", "AT 201", 735, 10), ("Barcelona", "Iberia", "IB 6250", 496, 8), ("Amalfi", "ITA Airways", "AZ 611", 690, 9)]:
            destination = Destination.objects.get(city=place)
            Flight.objects.update_or_create(flight_number=number, origin="New York", destination=destination, defaults={"airline": airline, "departure_at": depart, "arrival_at": depart + timedelta(hours=hours), "price": price, "booking_url": "https://www.google.com/travel/flights"})
        self.stdout.write(self.style.SUCCESS("Loaded 6 sample fares from New York."))
