from django.db import migrations


PLATFORMS = [
    {
        "name": "Netflix",
        "about": "Movies, TV shows and originals streamed on demand.",
        "website": "https://www.netflix.com",
    },
    {
        "name": "Prime Video",
        "about": "Amazon's streaming service for films and series.",
        "website": "https://www.primevideo.com",
    },
    {
        "name": "Disney+",
        "about": "Home of Disney, Pixar, Marvel and Star Wars.",
        "website": "https://www.disneyplus.com",
    },
]

# platform name -> list of movies
MOVIES = {
    "Netflix": [
        {
            "title": "Inception",
            "storyline": "A thief who steals corporate secrets through dream-sharing "
            "technology is given the inverse task of planting an idea.",
        },
        {
            "title": "The Irishman",
            "storyline": "An aging hitman recalls his time with the mob and his "
            "involvement with union boss Jimmy Hoffa.",
        },
    ],
    "Prime Video": [
        {
            "title": "The Tomorrow War",
            "storyline": "A man is drafted to fight in a future war where the fate of "
            "humanity relies on his ability to confront the past.",
        },
        {
            "title": "Sound of Metal",
            "storyline": "A heavy-metal drummer's life is thrown into freefall when he "
            "begins to lose his hearing.",
        },
    ],
    "Disney+": [
        {
            "title": "Soul",
            "storyline": "A musician who has lost his passion for music is transported "
            "out of his body and must find his way back.",
        },
        {
            "title": "Turning Red",
            "storyline": "A confident teenager turns into a giant red panda whenever she "
            "gets too excited.",
        },
    ],
}


def seed_data(apps, schema_editor):
    StreamPlatform = apps.get_model("watchlist", "StreamPlatform")
    Movie = apps.get_model("watchlist", "Movie")

    for platform_data in PLATFORMS:
        platform, _ = StreamPlatform.objects.get_or_create(
            name=platform_data["name"],
            defaults={
                "about": platform_data["about"],
                "website": platform_data["website"],
            },
        )
        for movie_data in MOVIES.get(platform.name, []):
            Movie.objects.get_or_create(
                title=movie_data["title"],
                platform=platform,
                defaults={"storyline": movie_data["storyline"]},
            )


def unseed_data(apps, schema_editor):
    StreamPlatform = apps.get_model("watchlist", "StreamPlatform")
    Movie = apps.get_model("watchlist", "Movie")

    titles = [m["title"] for movies in MOVIES.values() for m in movies]
    Movie.objects.filter(title__in=titles).delete()
    StreamPlatform.objects.filter(
        name__in=[p["name"] for p in PLATFORMS]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("watchlist", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_data, unseed_data),
    ]
