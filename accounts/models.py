from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class TravelPreference(models.Model):
    STYLE_CHOICES = [("budget", "Budget"), ("standard", "Standard"), ("luxury", "Luxury")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="travel_preferences")
    budget_min = models.DecimalField(max_digits=10, decimal_places=2, default=500, validators=[MinValueValidator(0)])
    budget_max = models.DecimalField(max_digits=10, decimal_places=2, default=4000, validators=[MinValueValidator(1)])
    interests = models.JSONField(default=list)
    travel_style = models.CharField(max_length=12, choices=STYLE_CHOICES, default="standard")
    preferred_destinations = models.ManyToManyField("destinations.Destination", blank=True, related_name="preferred_by")
    duration_min = models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(60)])
    duration_max = models.PositiveSmallIntegerField(default=10, validators=[MinValueValidator(1), MaxValueValidator(60)])
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(budget_max__gte=models.F("budget_min")), name="preference_budget_range_valid"),
            models.CheckConstraint(condition=models.Q(duration_max__gte=models.F("duration_min")), name="preference_duration_range_valid"),
        ]

    def __str__(self):
        return f"Travel preferences for {self.user}"
