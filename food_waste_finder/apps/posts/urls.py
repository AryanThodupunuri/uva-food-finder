from django.urls import path
from . import views

app_name = "posts"

urlpatterns = [
    path("posts/create", views.post_create, name="post_create"),
]
