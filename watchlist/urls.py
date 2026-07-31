from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from watchlist.views import (
    MovieDetailView,
    MovieListCreateView,
    RegisterView,
    ReviewCreateView,
    ReviewDetailView,
    ReviewListView,
    StreamPlatformViewSet,
)

# Router gives us full CRUD for stream platforms.
router = DefaultRouter()
router.register("platforms", StreamPlatformViewSet, basename="streamplatform")

urlpatterns = [
    # Auth
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", obtain_auth_token, name="login"),  # POST username+password -> token

    # Movies
    path("movies/", MovieListCreateView.as_view(), name="movie-list"),
    path("movies/<int:pk>/", MovieDetailView.as_view(), name="movie-detail"),

    # Reviews (nested under a movie)
    path("movies/<int:movie_pk>/reviews/", ReviewListView.as_view(), name="review-list"),
    path(
        "movies/<int:movie_pk>/reviews/create/",
        ReviewCreateView.as_view(),
        name="review-create",
    ),
    path("reviews/<int:pk>/", ReviewDetailView.as_view(), name="review-detail"),

    # Stream platforms (router)
    path("", include(router.urls)),
]
