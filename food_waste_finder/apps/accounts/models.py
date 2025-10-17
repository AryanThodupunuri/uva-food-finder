from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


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

	def __str__(self):
		return f"{self.user.email} ({self.role})"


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
