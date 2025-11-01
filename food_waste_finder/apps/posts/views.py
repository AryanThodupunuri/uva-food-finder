from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.urls import reverse
from .forms import CreatePostForm, MessageForm
from .models import PostModel, Message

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


def post_detail(request, pk: int):
	"""Display post details with chat messages."""
	post = get_object_or_404(PostModel, pk=pk)
	
	# Fetch all messages for this post (chronologically ordered - oldest first)
	# The Message model has ordering = ["created_at"] in Meta, so we get chronological order
	messages_list = post.messages.all()
	
	# Handle POST requests for message creation
	if request.method == "POST" and request.user.is_authenticated:
		message_form = MessageForm(request.POST)
		if message_form.is_valid():
			message = message_form.save(commit=False)
			message.post = post
			message.sender = request.user
			message.save()
			django_messages.success(request, "Message sent!")
			# Redirect to avoid resubmission on refresh, with anchor to chat section
			url = reverse("posts:detail", kwargs={"pk": pk})
			return redirect(url + "#chat-section")
		# If form is invalid, message_form will contain errors and be rendered below
	else:
		# Initialize empty form for GET requests
		message_form = MessageForm()
	
	return render(request, "posts/detail.html", {
		"post": post,
		"messages": messages_list,
		"message_form": message_form,
	})
