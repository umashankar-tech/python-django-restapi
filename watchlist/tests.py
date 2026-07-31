from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from watchlist.models import Movie, Review, StreamPlatform


class BaseSetUp(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin", password="adminpass123"
        )
        self.user = User.objects.create_user(username="john", password="StrongPass123!")
        self.admin_token = Token.objects.create(user=self.admin)
        self.user_token = Token.objects.create(user=self.user)

        self.platform = StreamPlatform.objects.create(
            name="Netflix", about="Streaming", website="https://netflix.com"
        )
        self.movie = Movie.objects.create(
            title="Inception", storyline="Dream heist", platform=self.platform
        )

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)


class AuthTests(BaseSetUp):
    def test_register_returns_token(self):
        data = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = self.client.post("/api/register/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", response.data)

    def test_register_password_mismatch(self):
        data = {
            "username": "bob",
            "email": "bob@example.com",
            "password": "StrongPass123!",
            "password2": "different",
        }
        response = self.client.post("/api/register/", data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MoviePermissionTests(BaseSetUp):
    def test_list_movies_is_public(self):
        response = self.client.get("/api/movies/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_admin_cannot_create_movie(self):
        self.auth(self.user_token)
        response = self.client.post(
            "/api/movies/",
            {"title": "X", "storyline": "y", "platform": self.platform.id},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_movie(self):
        self.auth(self.admin_token)
        response = self.client.post(
            "/api/movies/",
            {"title": "Tenet", "storyline": "Time inversion", "platform": self.platform.id},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class ReviewTests(BaseSetUp):
    def test_review_requires_auth(self):
        response = self.client.post(
            f"/api/movies/{self.movie.id}/reviews/create/", {"rating": 5}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_review_updates_rating(self):
        self.auth(self.user_token)
        response = self.client.post(
            f"/api/movies/{self.movie.id}/reviews/create/",
            {"rating": 4, "description": "Great"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.number_rating, 1)
        self.assertEqual(self.movie.avg_rating, 4)

    def test_cannot_review_twice(self):
        self.auth(self.user_token)
        url = f"/api/movies/{self.movie.id}/reviews/create/"
        self.client.post(url, {"rating": 4})
        response = self.client.post(url, {"rating": 3})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_rating_rejected(self):
        self.auth(self.user_token)
        response = self.client.post(
            f"/api/movies/{self.movie.id}/reviews/create/", {"rating": 9}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_author_can_delete_review(self):
        review = Review.objects.create(
            review_user=self.user, rating=5, movie=self.movie
        )
        other = User.objects.create_user(username="eve", password="StrongPass123!")
        other_token = Token.objects.create(user=other)
        self.auth(other_token)
        response = self.client.delete(f"/api/reviews/{review.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
