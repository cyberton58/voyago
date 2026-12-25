from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from destinations.views import DestinationViewSet
from trips.views import TripViewSet
from budgets.views import BudgetEstimateView, BudgetHistoryView
from flights.views import FlightViewSet
from favorites.views import FavoriteViewSet
from accounts.views import RegisterView, ProfileView, EmailTokenObtainPairView, TravelPreferenceView, RecommendationsView, DashboardSummaryView, DashboardPageView, OnboardingPageView, HomePageView, LogoutView, SessionBootstrapView

router = DefaultRouter()
router.register("destinations", DestinationViewSet)
router.register("trips", TripViewSet, basename="trip")
router.register("flights", FlightViewSet)
router.register("favorites", FavoriteViewSet, basename="favorite")
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/auth/register/", RegisterView.as_view()),
    path("api/auth/token/", EmailTokenObtainPairView.as_view()),
    path("api/auth/token/refresh/", TokenRefreshView.as_view()),
    path("api/auth/session/", SessionBootstrapView.as_view()),
    path("api/auth/logout/", LogoutView.as_view()),
    path("api/profile/", ProfileView.as_view()),
    path("api/preferences/", TravelPreferenceView.as_view()),
    path("api/recommendations/", RecommendationsView.as_view()),
    path("api/dashboard/", DashboardSummaryView.as_view()),
    path("api/budgets/", BudgetHistoryView.as_view()),
    path("api/budgets/estimate/", BudgetEstimateView.as_view()),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("dashboard/", DashboardPageView.as_view(), name="dashboard"),
    path("onboarding/", OnboardingPageView.as_view(), name="onboarding"),
    path("", HomePageView.as_view(), name="home"),
]
