from rest_framework import viewsets
from .models import Flight
from .serializers import FlightSerializer
class FlightViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Flight.objects.select_related("destination").all()
    serializer_class = FlightSerializer
    filterset_fields = {"origin": ["iexact", "icontains"], "destination__slug": ["exact"], "departure_at": ["date"]}
    ordering_fields = ["price", "departure_at"]
