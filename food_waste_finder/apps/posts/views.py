from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required
def post_create(request):
	profile = getattr(request.user, "profile", None)
	return render(request, "posts/create_post.html", {"user": request.user, "profile": profile})
