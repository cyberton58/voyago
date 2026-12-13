from rest_framework import serializers
from .models import Flight
class FlightSerializer(serializers.ModelSerializer):
    destination_name = serializers.CharField(source="destination.city", read_only=True)
    class Meta:
        model = Flight
        fields = "__all__"
