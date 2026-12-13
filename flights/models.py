from django.db import models
class Flight(models.Model):
    origin = models.CharField(max_length=120, db_index=True)
    destination = models.ForeignKey("destinations.Destination", on_delete=models.CASCADE, related_name="flights")
    airline = models.CharField(max_length=100)
    flight_number = models.CharField(max_length=20)
    departure_at = models.DateTimeField()
    arrival_at = models.DateTimeField()
    price = models.DecimalField(max_digits=9, decimal_places=2)
    booking_url = models.URLField(blank=True)
    class Meta:
        ordering = ["price"]
