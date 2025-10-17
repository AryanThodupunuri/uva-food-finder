from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


@login_required
def me(request):
    """Return basic authenticated user info including role.

    Example response:
    {
        "email": "user@example.com",
        "name": "First Last",
        "role": "student"
    }

    Integration note: call this endpoint from the React frontend after the
    Google OAuth flow completes (the user will be authenticated via session
    cookie if you use Django allauth). Use `credentials: 'include'` with
    fetch() when using session cookies.
    """
    user = request.user
    profile = getattr(user, "profile", None)
    role = profile.role if profile else "student"
    return JsonResponse({
        "email": user.email,
        "name": user.get_full_name() or user.username,
        "role": role,
    })
