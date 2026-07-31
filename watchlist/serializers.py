from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from watchlist.models import Movie, Review, StreamPlatform


class ReviewSerializer(serializers.ModelSerializer):
    # Show the username instead of the user id (read-only).
    review_user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        # `movie` is set from the URL in the view, so exclude it here.
        exclude = ("movie",)
        read_only_fields = ("active", "created", "updated")

    def validate_rating(self, value):
        """Field-level validation: rating must be between 1 and 5."""
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


class MovieSerializer(serializers.ModelSerializer):
    # Nested reviews (read-only) for the detail view.
    reviews = ReviewSerializer(many=True, read_only=True)
    platform_name = serializers.CharField(source="platform.name", read_only=True)
    # Object-level computed field.
    len_title = serializers.SerializerMethodField()

    class Meta:
        model = Movie
        fields = "__all__"
        read_only_fields = ("avg_rating", "number_rating", "created")

    def get_len_title(self, obj):
        return len(obj.title)

    def validate_title(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Title is too short.")
        return value

    def validate(self, data):
        """Object-level validation: title and storyline must differ."""
        title = data.get("title", getattr(self.instance, "title", None))
        storyline = data.get("storyline", getattr(self.instance, "storyline", None))
        if title and storyline and title == storyline:
            raise serializers.ValidationError(
                "Title and storyline should not be identical."
            )
        return data


class StreamPlatformSerializer(serializers.ModelSerializer):
    # Nested movies using a hyperlinked relation.
    movies = MovieSerializer(many=True, read_only=True)

    class Meta:
        model = StreamPlatform
        fields = "__all__"


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, style={"input_type": "password"}
    )
    password2 = serializers.CharField(
        write_only=True, style={"input_type": "password"}, label="Confirm password"
    )

    class Meta:
        model = User
        fields = ("username", "email", "password", "password2")
        extra_kwargs = {"email": {"required": True}}

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with that email already exists.")
        return value

    def validate(self, data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        validate_password(data["password"])
        return data

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )
        return user
