from rest_framework import serializers
from destinations.models import Destination
from .models import TravelPreference

INTEREST_CHOICES = ("culture", "food", "nature", "beaches", "adventure", "history", "city life", "relaxation", "nightlife", "art")


class TravelPreferenceSerializer(serializers.ModelSerializer):
    preferred_destinations = serializers.SlugRelatedField(slug_field="slug", queryset=Destination.objects.all(), many=True, required=False)
    interests = serializers.ListField(child=serializers.ChoiceField(choices=INTEREST_CHOICES), allow_empty=False)

    class Meta:
        model = TravelPreference
        fields = ("budget_min", "budget_max", "interests", "travel_style", "preferred_destinations", "duration_min", "duration_max", "updated_at")
        read_only_fields = ("updated_at",)

    def validate(self, attrs):
        low_budget = attrs.get("budget_min", getattr(self.instance, "budget_min", 0))
        high_budget = attrs.get("budget_max", getattr(self.instance, "budget_max", 0))
        if high_budget < low_budget:
            raise serializers.ValidationError({"budget_max": "Maximum budget must be at least the minimum budget."})
        low_days = attrs.get("duration_min", getattr(self.instance, "duration_min", 1))
        high_days = attrs.get("duration_max", getattr(self.instance, "duration_max", 1))
        if high_days < low_days:
            raise serializers.ValidationError({"duration_max": "Maximum trip duration must be at least the minimum duration."})
        return attrs

    def create(self, validated_data):
        destinations = validated_data.pop("preferred_destinations", [])
        preference = TravelPreference.objects.create(**validated_data)
        preference.preferred_destinations.set(destinations)
        return preference

    def update(self, instance, validated_data):
        destinations = validated_data.pop("preferred_destinations", None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if destinations is not None:
            instance.preferred_destinations.set(destinations)
        return instance
