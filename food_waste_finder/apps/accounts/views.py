from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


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
	return render(request, "accounts/club_dashboard.html", {"user": request.user})


@login_required
def student_dashboard(request):
	return render(request, "accounts/student_dashboard.html", {"user": request.user})
