from django.conf import settings
from django.db import models
class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets")
    destination = models.ForeignKey("destinations.Destination", on_delete=models.PROTECT)
    origin = models.CharField(max_length=120)
    start_date = models.DateField()
    end_date = models.DateField()
    travelers = models.PositiveSmallIntegerField()
    style = models.CharField(max_length=12)
    currency = models.CharField(max_length=3, default="USD")
    minimum = models.DecimalField(max_digits=11, decimal_places=2)
    maximum = models.DecimalField(max_digits=11, decimal_places=2)
    breakdown = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "created_at"])]
class Expense(models.Model):
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name="expenses")
    category = models.CharField(max_length=40)
    minimum = models.DecimalField(max_digits=11, decimal_places=2)
    maximum = models.DecimalField(max_digits=11, decimal_places=2)
    note = models.CharField(max_length=200, blank=True)
