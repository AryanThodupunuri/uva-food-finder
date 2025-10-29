from django.urls import path
from . import views

app_name = "posts"

urlpatterns = [
    path("create/", views.post_create, name="post_create"),
    path("", views.post_list, name="list"),
    path("<int:pk>/", views.post_detail, name="detail"),
]
