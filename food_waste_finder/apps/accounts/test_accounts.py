from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from allauth.socialaccount.models import SocialAccount

from apps.accounts.models import ClubMembershipRequest, UserProfile


User = get_user_model()


class AccountsModelsAndApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        # create a normal user and an admin user
        self.user = User.objects.create_user(username="student1", email="student1@example.com", password="pass")
        self.admin = User.objects.create_user(username="admin", email="admin@example.com", password="pass")
        self.admin.is_staff = True
        self.admin.is_superuser = True
        self.admin.save()

    def test_userprofile_created_on_user_creation(self):
        # user.profile should be created by signal
        profile = getattr(self.user, "profile", None)
        self.assertIsNotNone(profile)
        self.assertIsInstance(profile, UserProfile)
        self.assertEqual(profile.role, UserProfile.ROLE_STUDENT)

    def test_club_membership_request_approve_sets_role(self):
        # create a membership request and approve it
        req = ClubMembershipRequest.objects.create(user=self.user, message="Please add me")
        self.assertEqual(req.status, ClubMembershipRequest.STATUS_PENDING)

        req.approve(reviewer=self.admin)
        req.refresh_from_db()
        self.user.refresh_from_db()
        self.assertEqual(req.status, ClubMembershipRequest.STATUS_APPROVED)
        # user profile role should be updated
        self.assertEqual(self.user.profile.role, UserProfile.ROLE_CLUB)

    def test_me_api_returns_role(self):
        # ensure the me API returns the user's role
        # login the test client
        self.client.force_login(self.user)
        url = reverse("accounts:api-me")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("email", data)
        self.assertIn("role", data)
        self.assertEqual(data["email"], self.user.email)
        self.assertEqual(data["role"], self.user.profile.role)

    def test_duplicate_socialaccount_uid_not_allowed(self):
        # creating two SocialAccount objects with the same (provider, uid)
        # should not be allowed (unique constraint). Create one, then
        # attempt to create another with the same uid and expect IntegrityError.
        sa = SocialAccount.objects.create(user=self.user, provider="google", uid="google-123")
        self.assertIsNotNone(sa.id)

        other = User.objects.create_user(username="student2", email="student2@example.com", password="pass")
        with self.assertRaises(IntegrityError):
            SocialAccount.objects.create(user=other, provider="google", uid="google-123")
