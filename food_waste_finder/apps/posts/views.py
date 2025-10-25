from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .forms import CreatePostForm
from .models import PostModel

@login_required
def post_create(request):
	profile = getattr(request.user, "profile", None)
	if request.method == "POST":
		form = CreatePostForm(request.POST, request.FILES)
		if form.is_valid():
			req = form.save(commit=False)
			req.user = request.user
			req.save()
			return redirect("posts:post_success")
	else:
		form = CreatePostForm()
	return render(request, "posts/create_post.html",
				  {
					"user": request.user,
				   	"profile": profile,
				   	"form": form
				   })

@login_required
def post_view(request):
	profile = getattr(request.user, "profile", None)
	posts = PostModel.objects.all().values()
	return render(request, "posts/list.html",
				  {
					  "user": request.user,
					  "profile": profile,
					  "posts": posts
				  })

@login_required
def post_success(request):
	profile = getattr(request.user, "profile", None)
	return render(request, "posts/success.html",
				  {
					  "user": request.user,
					  "profile": profile,
				  })