from django.urls import path
from .views_api import me

app_name = "accounts"

urlpatterns = [
    path("api/me/", me, name="api-me"),
]
