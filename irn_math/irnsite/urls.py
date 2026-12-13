from django.urls import path
from quiz import views

urlpatterns = [path("", views.home, name="home"), path("start/", views.start, name="start"), path("quiz/<uuid:run_id>/", views.quiz, name="quiz"), path("submit/<uuid:run_id>/", views.submit, name="submit"), path("leaderboard/", views.leaderboard, name="leaderboard")]
