from django.contrib import admin
from .models import TravelPreference

@admin.register(TravelPreference)
class TravelPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "budget_min", "budget_max", "travel_style", "duration_min", "duration_max", "updated_at")
    search_fields = ("user__username", "user__email")
