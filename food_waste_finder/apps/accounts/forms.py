# AI Citation

# Description: Updated ProfileForm to include profile_photo field for uploading profile pictures.

# AI Use: Generated with Cursor/Auto on December 08, 2024

#   Prompt: "Update the form to include the photo field"

# Notes: Added profile_photo to fields list and configured FileInput widget with accept attribute for image files.

from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import ClubMembershipRequest, UserProfile, DirectMessage

User = get_user_model()


class ClubMembershipRequestForm(forms.ModelForm):
    club_name = forms.CharField(
        max_length=200,
        required=True,
        label="Club Name",
        help_text="Enter the name of the club you're requesting membership for",
        widget=forms.TextInput(attrs={
            "placeholder": "e.g., Environmental Club, Sustainability Society"
        })
    )
    
    class Meta:
        model = ClubMembershipRequest
        fields = ("club_name", "message", "proof")
        widgets = {
            "message": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Tell us why you're requesting membership..."
            }),
        }


class UserNamesForm(forms.ModelForm):
    first_name = forms.CharField(required=False, label="First name")
    last_name = forms.CharField(required=False, label="Last name")

    class Meta:
        model = User
        fields = ("first_name", "last_name")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("profile_photo", "class_year", "major", "birthday", "short_bio", "sustainability_interests", "nickname")
        widgets = {
            "profile_photo": forms.FileInput(attrs={"accept": "image/jpeg,image/jpg,image/png"}),
            "birthday": forms.DateInput(attrs={"type": "date"}),
            "short_bio": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us about yourself..."}),
            "sustainability_interests": forms.Textarea(attrs={"rows": 4, "placeholder": "What sustainability topics interest you?"}),
            "nickname": forms.TextInput(attrs={"placeholder": "Optional nickname/handle"}),
        }
        help_texts = {
            "profile_photo": "Upload a profile photo (JPG, JPEG, or PNG format)",
            "class_year": "e.g., 2027",
            "major": "e.g., Computer Science",
            "nickname": "If set, this will be displayed instead of your name throughout the app",
        }


class StartConversationForm(forms.Form):
	"""Form to start a new conversation by finding a user by email."""
	email = forms.EmailField(
		label="Email address",
		help_text="Enter the email address of the user you want to message",
		widget=forms.EmailInput(attrs={
			"placeholder": "user@example.com",
			"autocomplete": "email"
		})
	)

	def __init__(self, *args, current_user=None, **kwargs):
		super().__init__(*args, **kwargs)
		self.current_user = current_user

	def clean_email(self):
		email = self.cleaned_data.get("email")
		
		# Ensure user exists
		try:
			user = User.objects.get(email=email)
		except User.DoesNotExist:
			raise ValidationError("No user found with this email address.")
		
		# Ensure user is not self
		if self.current_user and user == self.current_user:
			raise ValidationError("You cannot start a conversation with yourself.")
		
		return email


class DirectMessageForm(forms.ModelForm):
	"""Form for creating direct messages."""
	class Meta:
		model = DirectMessage
		fields = ["content"]
		widgets = {
			"content": forms.Textarea(attrs={
				"rows": 3,
				"placeholder": "Type your message...",
				"maxlength": 1000,
			}),
		}

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.fields["content"].label = ""
		self.fields["content"].required = True
