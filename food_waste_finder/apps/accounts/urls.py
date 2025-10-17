from django.urls import path
from .views_api import me
from . import views

app_name = "accounts"

urlpatterns = [
    path("api/me/", me, name="api-me"),
    path("dashboard/role-redirect/", views.role_redirect, name="role_redirect"),
    path("dashboard/club/", views.club_dashboard, name="club_dashboard"),
    path("dashboard/student/", views.student_dashboard, name="student_dashboard"),
]
