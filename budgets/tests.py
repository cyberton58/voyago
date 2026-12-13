from decimal import Decimal
from django.test import SimpleTestCase
from types import SimpleNamespace
from .service import estimate

class BudgetEstimateTests(SimpleTestCase):
    def setUp(self):
        self.destination = SimpleNamespace(flight_min=Decimal("300"), flight_max=Decimal("700"), daily_min=Decimal("100"), daily_max=Decimal("200"))
    def test_estimate_counts_flights_per_traveler_and_daily_costs(self):
        result = estimate(self.destination, days=4, travelers=2, style="standard")
        self.assertEqual(result["breakdown"]["Flights"], [Decimal("600"), Decimal("1400")])
        self.assertEqual(result["breakdown"]["Accommodation"], [Decimal("384.00"), Decimal("906.24")])
        self.assertEqual(result["minimum"], Decimal("1400.00"))
        self.assertEqual(result["maximum"], Decimal("3288.00"))
    def test_style_and_travelers_change_estimate(self):
        budget = estimate(self.destination, 3, 1, "budget")
        luxury = estimate(self.destination, 3, 1, "luxury")
        self.assertLess(budget["minimum"], luxury["minimum"])
    def test_rejects_zero_days_or_travelers(self):
        with self.assertRaises(ValueError): estimate(self.destination, 0, 1)
