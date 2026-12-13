from rest_framework import serializers
from destinations.models import Destination
from .models import Trip
class TripSerializer(serializers.ModelSerializer):
    destination = serializers.SlugRelatedField(slug_field="slug", queryset=Destination.objects.all())
    destination_name = serializers.CharField(source="destination.city", read_only=True)
    class Meta:
        model = Trip
        fields = "__all__"
        read_only_fields = ("user", "created_at")
    def validate(self, data):
        if data.get("end_date", getattr(self.instance, "end_date", None)) <= data.get("start_date", getattr(self.instance, "start_date", None)):
            raise serializers.ValidationError("Return date must be after departure date.")
        return data
