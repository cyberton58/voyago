from decimal import Decimal

STYLE = {"budget": (Decimal("0.72"), Decimal("0.88")), "standard": (Decimal("1.0"), Decimal("1.18")), "luxury": (Decimal("1.65"), Decimal("2.15"))}

def estimate(destination, days, travelers, style="standard"):
    """Return a transparent per-trip estimate. Flights are per person; daily costs are per traveler per day."""
    if days < 1 or travelers < 1: raise ValueError("Days and travelers must be positive.")
    low, high = STYLE.get(style, STYLE["standard"])
    flight = (destination.flight_min * travelers, destination.flight_max * travelers)
    # Split daily destination spend into lodging, food, local transport and activities.
    shares = {"Accommodation": Decimal("0.48"), "Food": Decimal("0.25"), "Transportation": Decimal("0.12"), "Activities": Decimal("0.15"), "Other": Decimal("0.00")}
    breakdown = {"Flights": [flight[0], flight[1]]}
    for name, share in shares.items():
        baseline = destination.daily_min * share * days * travelers
        ceiling = destination.daily_max * share * days * travelers
        breakdown[name] = [round(baseline * low, 2), round(ceiling * high, 2)]
    minimum = sum(item[0] for item in breakdown.values())
    maximum = sum(item[1] for item in breakdown.values())
    return {"minimum": round(minimum, 2), "maximum": round(maximum, 2), "per_traveler_min": round(minimum / travelers, 2), "per_traveler_max": round(maximum / travelers, 2), "breakdown": breakdown, "currency": "USD", "days": days, "travelers": travelers, "style": style}
