from django import forms
from .models import ClubMembershipRequest
from django.contrib.auth import get_user_model


class ClubMembershipRequestForm(forms.ModelForm):
    class Meta:
        model = ClubMembershipRequest
        fields = ("message", "proof")


from .models import Profile

User = get_user_model()

class UserNamesForm(forms.ModelForm):
    first_name = forms.CharField(required=False, label="First name")
    last_name = forms.CharField(required=False, label="Last name")

    class Meta:
        model = User
        fields = ("first_name", "last_name")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("class_year", "major", "birthday")
        widgets = {
            "birthday": forms.DateInput(attrs={"type": "date"}),
        }
        help_texts = {
            "class_year": "e.g., 2027",
            "major": "e.g., Computer Science",
        }

