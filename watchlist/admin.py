from django.contrib import admin

from watchlist.models import Movie, Review, StreamPlatform


@admin.register(StreamPlatform)
class StreamPlatformAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "website")


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "platform", "avg_rating", "number_rating", "active")
    list_filter = ("platform", "active")
    search_fields = ("title",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "movie", "review_user", "rating", "created")
    list_filter = ("rating", "active")
