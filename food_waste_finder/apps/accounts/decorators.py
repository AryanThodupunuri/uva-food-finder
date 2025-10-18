from functools import wraps
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

def non_club_required(view_func):
    """
    Allow only non-club users to access a view.
    Assumes request.user.profile.role exists; defaults to 'student' if missing.
    """
    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        role = getattr(profile, "role", "student")
        if str(role).lower() == "club":
            return redirect("accounts:club_dashboard")
        return view_func(request, *args, **kwargs)
    return _wrapped
