from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from .models import Destination
from .serializers import DestinationSerializer

class DestinationCatalogPagination(PageNumberPagination):
    page_size = 250

class DestinationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer
    lookup_field = "slug"
    search_fields = ["city", "country", "tagline"]
    filterset_fields = ["country"]
    pagination_class = DestinationCatalogPagination
