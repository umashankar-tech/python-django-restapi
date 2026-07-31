from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Browsable API login/logout
    path("api-auth/", include("rest_framework.urls")),
    # Our watchlist API
    path("api/", include("watchlist.urls")),
]
