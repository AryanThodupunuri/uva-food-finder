from django.urls import path
from .views_api import me
from . import views

app_name = "accounts"

urlpatterns = [
    path("api/me/", me, name="api-me"),
    path("dashboard/role-redirect/", views.role_redirect, name="role_redirect"),
    path("dashboard/club/", views.club_dashboard, name="club_dashboard"),
    path("dashboard/student/", views.student_dashboard, name="student_dashboard"),
    path("membership/request/", views.request_membership, name="request_membership"),
    path("membership/status/", views.membership_status, name="membership_status"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/<int:user_id>/", views.view_profile, name="view_profile"),
    path("conversation/start/<int:user_id>/", views.start_conversation, name="start_conversation"),
    path("messages/", views.conversation_list, name="conversation_list"),
    path("messages/<int:conversation_id>/", views.conversation_detail, name="conversation_detail"),
    # Redirect login/signup to Google OAuth (these override allauth's default login/signup)
    path("login/", views.redirect_to_google_login, name="account_login_redirect"),
    path("signup/", views.redirect_to_google_signup, name="account_signup_redirect"),
]
