from django.urls import path
from . import views

app_name = "posts"

urlpatterns = [
    path("create/", views.post_create, name="post_create"),
    path("view/", views.post_view, name="post_view"),
    path("create/success/", views.post_success, name="post_success"),
]
