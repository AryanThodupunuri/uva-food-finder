from django import forms
from django.contrib.auth import get_user_model
from .models import ClubMembershipRequest, UserProfile

User = get_user_model()


class ClubMembershipRequestForm(forms.ModelForm):
    class Meta:
        model = ClubMembershipRequest
        fields = ("message", "proof")


class UserNamesForm(forms.ModelForm):
    first_name = forms.CharField(required=False, label="First name")
    last_name = forms.CharField(required=False, label="Last name")

    class Meta:
        model = User
        fields = ("first_name", "last_name")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("class_year", "major", "birthday", "club_name")
        widgets = {
            "birthday": forms.DateInput(attrs={"type": "date"}),
        }
        help_texts = {
            "class_year": "e.g., 2027",
            "major": "e.g., Computer Science",
        }
