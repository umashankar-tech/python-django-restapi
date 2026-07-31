from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class StreamPlatform(models.Model):
    """A streaming service such as Netflix, Prime Video, etc."""

    name = models.CharField(max_length=100, unique=True)
    about = models.CharField(max_length=250)
    website = models.URLField(max_length=200)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Movie(models.Model):
    """A movie / show available on a stream platform."""

    title = models.CharField(max_length=150)
    storyline = models.TextField()
    platform = models.ForeignKey(
        StreamPlatform,
        on_delete=models.CASCADE,
        related_name="movies",
    )
    active = models.BooleanField(default=True)
    # Denormalised rating cache, kept up to date by the Review signals/logic.
    avg_rating = models.FloatField(default=0)
    number_rating = models.IntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.title


class Review(models.Model):
    """A user's review + rating for a movie."""

    review_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    description = models.CharField(max_length=300, null=True, blank=True)
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    active = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created"]
        # A user can review a given movie only once.
        unique_together = ("review_user", "movie")

    def __str__(self):
        return f"{self.rating} | {self.movie.title} | {self.review_user.username}"
