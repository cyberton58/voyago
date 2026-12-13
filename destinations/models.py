from django.db import models
class Destination(models.Model):
    city = models.CharField(max_length=100, db_index=True)
    country = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(unique=True)
    tagline = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    image_url = models.URLField()
    daily_min = models.DecimalField(max_digits=9, decimal_places=2, default=80)
    daily_max = models.DecimalField(max_digits=9, decimal_places=2, default=250)
    flight_min = models.DecimalField(max_digits=9, decimal_places=2, default=350)
    flight_max = models.DecimalField(max_digits=9, decimal_places=2, default=900)
    best_for = models.CharField(max_length=120, blank=True)
    class Meta:
        ordering = ["city"]
    def __str__(self):
        return f"{self.city}, {self.country}"
