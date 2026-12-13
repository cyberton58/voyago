from django.contrib import admin
from .models import Destination
@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("city", "country", "daily_min", "daily_max")
    search_fields = ("city", "country")
    prepopulated_fields = {"slug": ("city",)}
