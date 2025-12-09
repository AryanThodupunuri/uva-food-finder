from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.db.models import Q
from django.views.decorators.http import require_http_methods
from allauth.socialaccount.providers.google.views import oauth2_login
from .forms import ClubMembershipRequestForm
from .models import ClubMembershipRequest, UserProfile, Conversation, DirectMessage

User = get_user_model()

from .forms import (
    ClubMembershipRequestForm,
    ProfileForm,
    StartConversationForm,
    DirectMessageForm,
)

# from .decorators import non_club_required

@require_http_methods(["GET", "POST"])
def redirect_to_google_login(request):
	"""Redirect login page to Google OAuth."""
	return redirect('/accounts/google/login/')

@require_http_methods(["GET", "POST"])
def redirect_to_google_signup(request):
	"""Redirect signup page to Google OAuth."""
	return redirect('/accounts/google/login/')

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


# AI Citation

# Description: Updated edit_profile view to handle file uploads by including request.FILES when instantiating ProfileForm.

# AI Use: Generated with Cursor/Auto on December 08, 2024

#   Prompt: "Update the view (edit_profile) to handle file uploads"

# Notes: Added request.FILES parameter to ProfileForm instantiation to enable profile photo uploads.

@login_required
def edit_profile(request):
    # ensure a profile row exists
    profile = getattr(request.user, "profile", None)
    if profile is None:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == "POST":
        pform = ProfileForm(request.POST, request.FILES, instance=profile)
        if pform.is_valid():
            pform.save()
            return redirect("accounts:student_dashboard")
    else:
        pform = ProfileForm(instance=profile)

    show_club_field = profile.role == UserProfile.ROLE_CLUB
    return render(request, "accounts/profile_edit.html", {
        "pform": pform,
        "user": request.user,
        "profile": profile,
        "show_club_field": show_club_field,
    })


def view_profile(request, user_id):
    """View a user's public profile."""
    profile_user = get_object_or_404(User, id=user_id)
    profile = getattr(profile_user, "profile", None)
    
    # Check if there's an existing conversation with this user
    existing_conversation = None
    if request.user.is_authenticated and request.user != profile_user:
        existing_conversation = Conversation.objects.filter(
            (Q(participant1=request.user) & Q(participant2=profile_user)) |
            (Q(participant1=profile_user) & Q(participant2=request.user))
        ).first()
    
    return render(request, "accounts/profile_view.html", {
        "profile_user": profile_user,
        "profile": profile,
        "existing_conversation": existing_conversation,
    })


@login_required
def start_conversation(request, user_id):
    """Start or open a conversation with a specific user."""
    other_user = get_object_or_404(User, id=user_id)
    
    # Prevent users from messaging themselves
    if request.user == other_user:
        from django.contrib import messages
        messages.error(request, "You cannot start a conversation with yourself.")
        return redirect("accounts:view_profile", user_id=user_id)
    
    # Ensure consistent ordering: always put user with lower ID as participant1
    # This prevents duplicate conversations regardless of order
    if request.user.id < other_user.id:
        participant1, participant2 = request.user, other_user
    else:
        participant1, participant2 = other_user, request.user
    
    # Get or create conversation
    conversation, created = Conversation.objects.get_or_create(
        participant1=participant1,
        participant2=participant2,
    )
    
    # Redirect to the conversation
    return redirect("accounts:conversation_detail", conversation_id=conversation.id)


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


@login_required
def conversation_list(request):
	"""Display all conversations for the logged-in user."""
	# Fetch all conversations where user is participant1 or participant2
	conversations = Conversation.objects.filter(
		Q(participant1=request.user) | Q(participant2=request.user)
	).order_by("-updated_at")
	
	# Handle POST request to start new conversation
	if request.method == "POST":
		form = StartConversationForm(request.POST, current_user=request.user)
		if form.is_valid():
			email = form.cleaned_data["email"]
			other_user = User.objects.get(email=email)
			
			# Ensure consistent ordering: always put user with lower ID as participant1
			# This prevents duplicate conversations regardless of order
			if request.user.id < other_user.id:
				participant1, participant2 = request.user, other_user
			else:
				participant1, participant2 = other_user, request.user
			
			# Get or create conversation
			conversation, created = Conversation.objects.get_or_create(
				participant1=participant1,
				participant2=participant2,
			)
			
			# Redirect to the conversation
			return redirect("accounts:conversation_detail", conversation_id=conversation.id)
	else:
		form = StartConversationForm(current_user=request.user)
	
	# Prepare conversation data for template
	conversation_list = []
	for conv in conversations:
		other_participant = conv.get_other_participant(request.user)
		last_message = conv.get_last_message()
		
		conversation_list.append({
			"conversation": conv,
			"other_participant": other_participant,
			"last_message": last_message,
		})
	
	return render(request, "accounts/conversation_list.html", {
		"conversations": conversation_list,
		"form": form,
	})


@login_required
def conversation_detail(request, conversation_id):
	"""Display messages in a conversation and handle sending new messages."""
	# Get conversation
	conversation = get_object_or_404(Conversation, id=conversation_id)
	
	# Check if user is actually a participant
	if conversation.participant1 != request.user and conversation.participant2 != request.user:
		from django.http import HttpResponseForbidden
		return HttpResponseForbidden("You don't have permission to view this conversation.")
	
	# Get other participant
	other_participant = conversation.get_other_participant(request.user)
	
	# Fetch all messages for this conversation (chronologically ordered)
	messages_list = conversation.messages.all()
	
	# Mark messages as read when viewed (only messages not sent by current user)
	conversation.messages.filter(
		sender=other_participant,
		read=False
	).update(read=True)
	
	# Handle POST requests for message creation
	if request.method == "POST" and request.user.is_authenticated:
		message_form = DirectMessageForm(request.POST)
		if message_form.is_valid():
			message = message_form.save(commit=False)
			message.conversation = conversation
			message.sender = request.user
			message.save()
			
			# Update conversation's updated_at timestamp
			from django.utils import timezone
			conversation.updated_at = timezone.now()
			conversation.save(update_fields=["updated_at"])
			
			# Redirect to avoid resubmission on refresh, with anchor to chat section
			url = reverse("accounts:conversation_detail", kwargs={"conversation_id": conversation.id})
			return redirect(url + "#chat-section")
		# If form is invalid, message_form will contain errors and be rendered below
	else:
		# Initialize empty form for GET requests
		message_form = DirectMessageForm()
	
	return render(request, "accounts/conversation_detail.html", {
		"conversation": conversation,
		"other_participant": other_participant,
		"messages": messages_list,
		"message_form": message_form,
	})
