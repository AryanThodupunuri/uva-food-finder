from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .forms import ClubMembershipRequestForm
from .models import ClubMembershipRequest, UserProfile

from django.contrib import messages

from .forms import (
    ClubMembershipRequestForm,
    UserNamesForm,         
    ProfileForm,           
)

# from .decorators import non_club_required

@login_required
def role_redirect(request):
	"""After login, redirect users to the appropriate dashboard based on role."""
	profile = getattr(request.user, "profile", None)
	role = profile.role if profile else "student"
	if role == "club":
		return redirect("accounts:club_dashboard")
	return redirect("accounts:student_dashboard")


@login_required
def club_dashboard(request):
	profile = getattr(request.user, "profile", None)
	return render(request, "accounts/club_dashboard.html", {"user": request.user, "profile": profile})


@login_required
def student_dashboard(request):
    profile = getattr(request.user, "profile", None)
    role = getattr(profile, "role", "student")

    # block club members right here
    if str(role).lower() == "club":
        return redirect("accounts:club_dashboard")

    latest_req = ClubMembershipRequest.objects.filter(user=request.user).order_by("-created_at").first()
    is_pending = bool(latest_req and getattr(latest_req, "status", "").lower() == "pending")

    return render(request, "accounts/student_dashboard.html", {
        "user": request.user,
        "profile": profile,
        "latest_req": latest_req,
        "is_pending": is_pending,
    })


@login_required
def edit_profile(request):
    # ensure a profile row exists
    profile = getattr(request.user, "profile", None)
    if profile is None:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == "POST":
        uform = UserNamesForm(request.POST, instance=request.user)
        pform = ProfileForm(request.POST, instance=profile)
        if uform.is_valid() and pform.is_valid():
            uform.save()
            pform.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:student_dashboard")
    else:
        uform = UserNamesForm(instance=request.user)
        pform = ProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"uform": uform, "pform": pform})


@login_required
def request_membership(request):
	existing = ClubMembershipRequest.objects.filter(user=request.user).order_by("-created_at").first()
	if request.method == "POST":
		form = ClubMembershipRequestForm(request.POST, request.FILES)
		if form.is_valid():
			req = form.save(commit=False)
			req.user = request.user
			req.save()
			return redirect("accounts:membership_status")
	else:
		form = ClubMembershipRequestForm()
	return render(request, "accounts/request_membership.html", {"form": form, "existing": existing})


@login_required
def membership_status(request):
	latest = ClubMembershipRequest.objects.filter(user=request.user).order_by("-created_at").first()
	return render(request, "accounts/membership_status.html", {"request_obj": latest})
