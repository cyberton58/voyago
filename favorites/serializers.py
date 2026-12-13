from rest_framework import serializers
from .models import Favorite
class FavoriteSerializer(serializers.ModelSerializer):
    destination_name = serializers.CharField(source="destination.city", read_only=True)
    class Meta:
        model = Favorite
        fields = ["id", "destination", "destination_name", "created_at"]
        read_only_fields = ["created_at"]
