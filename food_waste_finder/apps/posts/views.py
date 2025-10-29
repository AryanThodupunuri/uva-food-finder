from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CreatePostForm
from .models import PostModel

@login_required
def post_create(request):
	profile = getattr(request.user, "profile", None)
	if request.method == "POST":
		form = CreatePostForm(request.POST, request.FILES)
		if form.is_valid():
			post = form.save()
			# Redirect to posts list after successful creation
			return redirect("posts:list")
	else:
		form = CreatePostForm()
	return render(request, "posts/create_post.html",
				  {
					"user": request.user,
				   	"profile": profile,
				   	"form": form
				   })


def post_list(request):
	"""Public list of posts (most recent first)."""
	posts = PostModel.objects.order_by("-id").all()
	return render(request, "posts/list.html", {"posts": posts})
