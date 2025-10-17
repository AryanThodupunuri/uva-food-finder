from django import forms
from .models import ClubMembershipRequest

class ClubMembershipRequestForm(forms.ModelForm):
    class Meta:
        model = ClubMembershipRequest
        fields = ("message", "proof")
