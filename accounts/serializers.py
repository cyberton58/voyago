from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from rest_framework import serializers

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "password")
    def validate_password(self, value):
        validate_password(value, self.instance)
        return value
    def validate_email(self, value):
        if value and get_user_model().objects.filter(email__iexact=value).exclude(pk=getattr(self.instance, "pk", None)).exists():
            raise serializers.ValidationError("An account already uses this email address.")
        return value
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
