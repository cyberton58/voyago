from rest_framework import generics, permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model, login, logout as django_logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.views import View
from rest_framework import status
from .serializers import RegisterSerializer
from .models import TravelPreference
from .preferences import TravelPreferenceSerializer, INTEREST_CHOICES
from budgets.models import Budget
from destinations.models import Destination
from trips.models import Trip
from favorites.models import Favorite
from budgets.service import estimate

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class EmailLoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user): return super().get_token(user)
    def validate(self, attrs):
        identity = attrs.get(self.username_field, "")
        if "@" in identity:
            user = get_user_model().objects.filter(email__iexact=identity).first()
            if user: attrs[self.username_field] = user.get_username()
        result = super().validate(attrs)
        login(self.context["request"]._request, self.user)
        return result

class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailLoginSerializer

class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        u = request.user
        return Response({"id": u.id, "username": u.username, "email": u.email, "first_name": u.first_name, "last_name": u.last_name})
    def patch(self, request):
        s = RegisterSerializer(request.user, data=request.data, partial=True)
        s.fields.pop("password", None)
        s.is_valid(raise_exception=True); s.save()
        return Response(s.data)

class TravelPreferenceView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return TravelPreference.objects.filter(user=self.request.user).first()
    def get(self, request):
        preference = self.get_object()
        if preference:
            return Response(TravelPreferenceSerializer(preference).data)
        return Response({"budget_min": "500.00", "budget_max": "4000.00", "interests": [], "travel_style": "standard", "preferred_destinations": [], "duration_min": 3, "duration_max": 10})
    def post(self, request):
        if TravelPreference.objects.filter(user=request.user).exists():
            return Response({"detail": "Travel preferences already exist. Use PATCH to update them."}, status=status.HTTP_409_CONFLICT)
        serializer = TravelPreferenceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    def patch(self, request):
        preference = self.get_object()
        if preference is None:
            return Response({"detail": "Complete onboarding before editing preferences."}, status=status.HTTP_404_NOT_FOUND)
        serializer = TravelPreferenceSerializer(preference, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class RecommendationsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        try:
            prefs = request.user.travel_preferences
        except TravelPreference.DoesNotExist:
            return Response({"detail": "Complete travel preferences to see recommendations.", "onboarding_required": True}, status=status.HTTP_409_CONFLICT)
        terms = set(prefs.interests)
        preferred_ids = set(prefs.preferred_destinations.values_list("id", flat=True))
        days = (prefs.duration_min + prefs.duration_max) // 2
        ranked = []
        for destination in Destination.objects.all():
            text = " ".join((destination.city, destination.country, destination.tagline, destination.description, destination.best_for)).lower()
            synonyms = {"food": ("food", "feast", "cuisine", "market", "taste", "culinary"), "culture": ("culture", "heritage", "temple", "architecture", "tradition"), "nature": ("nature", "mountain", "wild", "scenic", "landscape", "island"), "beaches": ("beach", "coast", "sea", "coastal", "island"), "adventure": ("adventure", "wild", "mountain", "outdoor", "hike"), "history": ("history", "historic", "heritage", "temple", "ancient", "tiled"), "city life": ("city", "walkable", "urban", "streets"), "relaxation": ("relax", "calm", "slow", "flow", "quiet", "daydream"), "nightlife": ("nightlife", "night", "evening", "lively"), "art": ("art", "architecture", "tiled", "design", "gallery")}
            matches = [interest for interest in terms if any(signal in text for signal in synonyms.get(interest, (interest,)))]
            score = len(matches) * 3 + (4 if destination.id in preferred_ids else 0)
            quote = estimate(destination, days, 1, prefs.travel_style)
            within_budget = quote["minimum"] <= prefs.budget_max and quote["maximum"] >= prefs.budget_min
            if within_budget:
                score += 2
            ranked.append((score, destination, quote, matches, destination.id in preferred_ids))
        ranked.sort(key=lambda row: (row[0], -row[2]["maximum"]), reverse=True)
        return Response({"duration_days": days, "results": [{"duration_days": days, "destination": {"id": d.id, "slug": d.slug, "city": d.city, "country": d.country, "tagline": d.tagline, "image_url": d.image_url, "daily_min": d.daily_min, "daily_max": d.daily_max, "best_for": d.best_for}, "estimated_min": quote["minimum"], "estimated_max": quote["maximum"], "matched_interests": matches, "preferred": pref, "within_budget": quote["minimum"] <= prefs.budget_max and quote["maximum"] >= prefs.budget_min} for _, d, quote, matches, pref in ranked[:8]]})

class DashboardSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        user = request.user
        try:
            preferences = user.travel_preferences
            preference_ready = True
        except TravelPreference.DoesNotExist:
            preferences = None
            preference_ready = False
        budgets = Budget.objects.filter(user=user)
        trips = Trip.objects.filter(user=user).select_related("destination")
        total = budgets.count()
        average = sum((b.maximum for b in budgets[:100]), start=0) / max(min(total, 100), 1) if total else 0
        recent = [{"id": trip.id, "destination": str(trip.destination), "start_date": trip.start_date, "end_date": trip.end_date, "travelers": trip.travelers, "style": trip.style} for trip in trips[:4]]
        return Response({"name": user.first_name or user.username, "preference_ready": preference_ready, "travel_style": preferences.travel_style if preferences else None, "budget_min": preferences.budget_min if preferences else None, "budget_max": preferences.budget_max if preferences else None, "duration_min": preferences.duration_min if preferences else None, "duration_max": preferences.duration_max if preferences else None, "stats": {"saved_trips": trips.count(), "favorites": Favorite.objects.filter(user=user).count(), "estimates": total, "average_estimate": round(float(average), 2)}, "recent_trips": recent, "preferred_destinations": list(preferences.preferred_destinations.values_list("city", flat=True)) if preferences else []})

class LogoutView(APIView):
    # Logout only destroys the current browser session; it never returns private data.
    # Keep it idempotent so an expired access token can still terminate the session.
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        django_logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)

class SessionBootstrapView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        login(request._request, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)

class HomePageView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect("dashboard")
        return render(request, "index.html")

class DashboardPageView(LoginRequiredMixin, View):
    login_url = "/?login=1"
    def get(self, request):
        return render(request, "dashboard.html")

class OnboardingPageView(LoginRequiredMixin, View):
    login_url = "/?login=1"
    def get(self, request):
        return render(request, "onboarding.html", {"interests": [(item, item.title()) for item in INTEREST_CHOICES]})
