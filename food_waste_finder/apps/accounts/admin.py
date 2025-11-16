from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ("user", "role")
	search_fields = ("user__email", "user__username")

from .models import ClubMembershipRequest


@admin.register(ClubMembershipRequest)
class ClubMembershipRequestAdmin(admin.ModelAdmin):
	list_display = ("user", "club_name", "status", "created_at", "reviewer", "reviewed_at")
	list_filter = ("status",)
	search_fields = ("user__email", "user__username", "club_name")
	actions = ("mark_approved", "mark_denied")

	def mark_approved(self, request, queryset):
		for obj in queryset:
			if obj.status != obj.STATUS_APPROVED:
				obj.approve(reviewer=request.user)
	mark_approved.short_description = "Mark selected requests as approved"

	def mark_denied(self, request, queryset):
		for obj in queryset:
			if obj.status != obj.STATUS_DENIED:
				obj.deny(reviewer=request.user)
	mark_denied.short_description = "Mark selected requests as denied"
