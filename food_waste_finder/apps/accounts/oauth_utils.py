"""Utilities to assign roles to users based on OAuth/social account data.

This module demonstrates a simple approach: you can map specific emails
or email domains to the `club` role. It's intentionally small and safe:
it only updates the `UserProfile.role` when the profile exists.

Integration points (Allauth):
- `allauth.account.signals.user_signed_up`
- `allauth.socialaccount.signals.social_account_added`
- `allauth.socialaccount.signals.social_account_updated`

You can adapt the mapping rules to query a database of club members,
inspect the socialaccount.extra_data, or consult an external API.
"""
from django.conf import settings
from django.dispatch import receiver

from allauth.account.signals import user_signed_up
from allauth.socialaccount.signals import social_account_added, social_account_updated


# Small configuration: which exact emails or domains should be club members.
# Update these lists as needed or replace with a DB-backed lookup.
CLUB_EMAILS = {
    # 'alice@example.com',
    'a07student@gmail.com',
}

CLUB_DOMAINS = {
    # 'club.university.edu',
}


def determine_role_from_social(socialaccount):
    """Return 'club' or 'student' based on socialaccount data.

    socialaccount is an instance of `allauth.socialaccount.models.SocialAccount`.
    We look at the verified email if present, otherwise fall back to the
    account's email.
    """
    extra = getattr(socialaccount, "extra_data", {}) or {}
    email = extra.get("email") or socialaccount.user.email
    if not email:
        return "student"

    email = email.lower()
    if email in CLUB_EMAILS:
        return "club"

    domain = email.split("@")[-1]
    if domain in CLUB_DOMAINS:
        return "club"

    return "student"


def apply_role_to_profile(user, role):
    profile = getattr(user, "profile", None)
    if not profile:
        return
    
    # Import here to avoid circular import during app loading
    from .models import ClubMembershipRequest
    
    # Check if user has an approved membership request - if so, don't override their role
    # This prevents OAuth signals from resetting roles that were set via admin approval
    has_approved_request = ClubMembershipRequest.objects.filter(
        user=user,
        status=ClubMembershipRequest.STATUS_APPROVED
    ).exists()
    
    if has_approved_request and profile.role == "club":
        # User has approved membership - don't override their club role
        return
    
    # Only change role if it's different to avoid unnecessary writes.
    if profile.role != role:
        profile.role = role
        profile.save(update_fields=["role"])


@receiver(user_signed_up)
def handle_user_signed_up(request, user, **kwargs):
    """Called when a new user signs up through allauth.

    If the signup included a social account, the social signals below will also
    run. This handler is conservative: it does nothing unless you want to
    implement any additional first-time signup logic here.
    """
    # noop for now — social signals handle role assignment
    return


@receiver(social_account_added)
def handle_social_account_added(request, sociallogin, **kwargs):
    # sociallogin is an instance of SocialLogin; sociallogin.account is the SocialAccount
    socialaccount = sociallogin.account
    role = determine_role_from_social(socialaccount)
    apply_role_to_profile(socialaccount.user, role)


@receiver(social_account_updated)
def handle_social_account_updated(request, sociallogin, **kwargs):
    socialaccount = sociallogin.account  
    role = determine_role_from_social(socialaccount)
    apply_role_to_profile(socialaccount.user, role)
