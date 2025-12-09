# AI Citation

# Description: Added profile_photo ImageField to UserProfile model for storing user profile pictures.

# AI Use: Generated with Cursor/Auto on December 08, 2024

#   Prompt: "Now, Add an ImageField to UserProfile in models.py for the first step in implementing profile photos"

# Notes: Added ImageField with upload_to="profile_photos/", optional (blank=True, null=True), and FileExtensionValidator for image formats (jpg, jpeg, png).

from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from django.core.validators import FileExtensionValidator


# Simple profile model to hold role information for each user.
class UserProfile(models.Model):
	ROLE_CLUB = "club"
	ROLE_STUDENT = "student"
	ROLE_CHOICES = [
		(ROLE_CLUB, "Club Member"),
		(ROLE_STUDENT, "Student"),
	]


	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
	role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)

	# Profile info
	major = models.CharField(max_length=100, blank=True)
	class_year = models.PositiveSmallIntegerField(blank=True, null=True)
	birthday = models.DateField(blank=True, null=True)
	club_name = models.CharField(max_length=200, blank=True)
	
	# New profile fields
	short_bio = models.TextField(blank=True)
	sustainability_interests = models.TextField(blank=True)
	nickname = models.CharField(max_length=50, blank=True)
	profile_photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True,
									  validators=[FileExtensionValidator(allowed_extensions=["jpg","jpeg","png"])],
									  help_text="Upload a profile photo (JPG, JPEG, or PNG)")

	def __str__(self):
		return f"{self.user.email} ({self.role})"
	
	def get_display_name(self):
		"""Return nickname if set, otherwise return user's full name from Google Account."""
		if self.nickname:
			return self.nickname
		return self.user.get_full_name() or self.user.email


# Signal: create or save profile automatically when a User is created/updated.
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(sender, instance, created, **kwargs):
	# When a new user is created by Google OAuth (allauth), this signal will
	# create a UserProfile with the default role (student). If you want to
	# assign roles automatically based on domain/email or socialaccount data,
	# add that logic here. Example places to inspect the social login data:
	# - In allauth signals: `allauth.socialaccount.signals.social_account_added`
	# - In adapters: override `allauth.account.adapter.DefaultAccountAdapter`
	# For a simple mapping, you could maintain a dict of club emails and set
	# `profile.role = "club"` when `instance.email in CLUB_EMAILS`.
	if created:
		UserProfile.objects.create(user=instance)
	else:
		# ensure profile exists for existing users
		UserProfile.objects.get_or_create(user=instance)


class ClubMembershipRequest(models.Model):
	STATUS_PENDING = "pending"
	STATUS_APPROVED = "approved"
	STATUS_DENIED = "denied"
	STATUS_CHOICES = [
		(STATUS_PENDING, "Pending"),
		(STATUS_APPROVED, "Approved"),
		(STATUS_DENIED, "Denied"),
	]

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership_requests")
	club_name = models.CharField(max_length=200, blank=True, help_text="The name of the club you're requesting membership for")
	message = models.TextField(blank=True)
	# proof can be an image or PDF; in production this should be stored on S3
	proof = models.FileField(upload_to="membership_proofs/", blank=True, null=True,
							 validators=[FileExtensionValidator(allowed_extensions=["jpg","jpeg","png","pdf"])])
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
	reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewed_requests")
	reviewed_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self):
		return f"{self.user.email} - {self.status}"

	def approve(self, reviewer):
		self.status = self.STATUS_APPROVED
		self.reviewer = reviewer
		self.reviewed_at = timezone.now()
		self.save()
		# Refresh user from database to ensure we have latest data
		self.user.refresh_from_db()
		profile = getattr(self.user, "profile", None)
		if profile:
			profile.role = UserProfile.ROLE_CLUB
			# Copy club name from request to profile if provided
			if self.club_name:
				profile.club_name = self.club_name
			profile.save(update_fields=["role", "club_name"] if self.club_name else ["role"])
		else:
			# If profile doesn't exist, create it with club role and club name
			profile = UserProfile.objects.create(
				user=self.user, 
				role=UserProfile.ROLE_CLUB,
				club_name=self.club_name if self.club_name else ""
			)

	def deny(self, reviewer):
		self.status = self.STATUS_DENIED
		self.reviewer = reviewer
		self.reviewed_at = timezone.now()
		self.save()


class Conversation(models.Model):
	"""Conversation between two users."""
	participant1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations_as_participant1")
	participant2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations_as_participant2")
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-updated_at"]
		# Ensure unique conversation per pair (order doesn't matter)
		constraints = [
			models.UniqueConstraint(
				fields=["participant1", "participant2"],
				name="unique_conversation_pair"
			)
		]

	def __str__(self):
		return f"{self.participant1.email} & {self.participant2.email}"

	def get_other_participant(self, user):
		"""Get the other participant in this conversation."""
		if user == self.participant1:
			return self.participant2
		elif user == self.participant2:
			return self.participant1
		else:
			return None

	def get_last_message(self):
		"""Get the last message in this conversation."""
		return self.messages.last()


class DirectMessage(models.Model):
	"""Individual message in a conversation."""
	conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
	sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_direct_messages")
	content = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)
	read = models.BooleanField(default=False)

	class Meta:
		ordering = ["created_at"]

	def __str__(self):
		return f"{self.sender.email} - {self.created_at}"
