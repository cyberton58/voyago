from datetime import date
from rest_framework import permissions, status, generics, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from destinations.models import Destination
from .models import Budget
from .serializers import EstimateSerializer
from .service import estimate

class BudgetHistorySerializer(serializers.ModelSerializer):
    destination_name = serializers.CharField(source="destination.city", read_only=True)
    class Meta:
        model = Budget
        fields = ("id", "destination_name", "origin", "start_date", "end_date", "travelers", "style", "currency", "minimum", "maximum", "breakdown", "created_at")

class BudgetHistoryView(generics.ListAPIView):
    serializer_class = BudgetHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return Budget.objects.filter(user=self.request.user).select_related("destination")

class BudgetEstimateView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        s = EstimateSerializer(data=request.data); s.is_valid(raise_exception=True); data = s.validated_data
        try: destination = Destination.objects.get(slug=data["destination"])
        except Destination.DoesNotExist: return Response({"destination": "Unknown destination."}, status=status.HTTP_404_NOT_FOUND)
        result = estimate(destination, (data["end_date"] - data["start_date"]).days, data["travelers"], data["style"])
        if request.user.is_authenticated:
            Budget.objects.create(user=request.user, destination=destination, origin=data["origin"], start_date=data["start_date"], end_date=data["end_date"], travelers=data["travelers"], style=data["style"], minimum=result["minimum"], maximum=result["maximum"], breakdown={k: [str(v) for v in pair] for k, pair in result["breakdown"].items()})
        return Response(result)
