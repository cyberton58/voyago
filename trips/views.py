from rest_framework import permissions, viewsets
from .models import Trip
from .serializers import TripSerializer
class TripViewSet(viewsets.ModelViewSet):
    serializer_class = TripSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return Trip.objects.filter(user=self.request.user).select_related("destination")
    def perform_create(self, serializer): serializer.save(user=self.request.user)
