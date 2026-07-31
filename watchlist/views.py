from django.contrib.auth.models import User
from rest_framework import generics, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from watchlist.models import Movie, Review, StreamPlatform
from watchlist.permissions import IsAdminOrReadOnly, IsReviewUserOrReadOnly
from watchlist.serializers import (
    MovieSerializer,
    RegisterSerializer,
    ReviewSerializer,
    StreamPlatformSerializer,
)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
class RegisterView(APIView):
    """POST username/email/password -> creates a user and returns a token."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "username": user.username,
                "email": user.email,
                "token": token.key,
            },
            status=201,
        )


# ---------------------------------------------------------------------------
# Stream platforms  (ViewSet -> full CRUD via a router)
# ---------------------------------------------------------------------------
class StreamPlatformViewSet(viewsets.ModelViewSet):
    queryset = StreamPlatform.objects.all()
    serializer_class = StreamPlatformSerializer
    permission_classes = [IsAdminOrReadOnly]


# ---------------------------------------------------------------------------
# Movies  (generic class-based views)
# ---------------------------------------------------------------------------
class MovieListCreateView(generics.ListCreateAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = Movie.objects.all()
        # Simple filtering by query params: ?platform=1&active=true
        platform = self.request.query_params.get("platform")
        if platform:
            queryset = queryset.filter(platform_id=platform)
        titlemy = self.request.query_params.get("title")
        if title:
            queryset = queryset.filter(title__icontains=title)
        return queryset


class MovieDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [IsAdminOrReadOnly]


# ---------------------------------------------------------------------------
# Reviews  (nested under a movie)
# ---------------------------------------------------------------------------
class ReviewListView(generics.ListAPIView):
    """List every review for a given movie (read-only, public)."""

    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Review.objects.filter(movie_id=self.kwargs["movie_pk"])


class ReviewCreateView(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        movie = generics.get_object_or_404(Movie, pk=self.kwargs["movie_pk"])
        user = self.request.user

        # Guard: one review per user per movie.
        if Review.objects.filter(movie=movie, review_user=user).exists():
            raise ValidationError("You have already reviewed this movie.")

        review = serializer.save(movie=movie, review_user=user)

        # Update the movie's cached average rating.
        if movie.number_rating == 0:
            movie.avg_rating = review.rating
        else:
            movie.avg_rating = (
                movie.avg_rating * movie.number_rating + review.rating
            ) / (movie.number_rating + 1)
        movie.number_rating += 1
        movie.save()


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsReviewUserOrReadOnly]
