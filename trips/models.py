from django.conf import settings
from django.db import models
class Trip(models.Model):
    STYLE_CHOICES = [(x, x.title()) for x in ("budget", "standard", "luxury")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips")
    destination = models.ForeignKey("destinations.Destination", on_delete=models.PROTECT, related_name="trips")
    origin = models.CharField(max_length=120)
    start_date = models.DateField()
    end_date = models.DateField()
    travelers = models.PositiveSmallIntegerField(default=1)
    style = models.CharField(max_length=12, choices=STYLE_CHOICES, default="standard")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-start_date"]
        indexes = [models.Index(fields=["user", "start_date"])]
    def __str__(self): return f"{self.destination} ({self.start_date})"
