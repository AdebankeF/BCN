from django.contrib import admin
from .models import (
    Profile, JobTitle, SkillProfile, GapReport,
    ShareToken, KitFailure, OutcomeTracking, Transaction,
    MemberConnection, VerifiedEmployer,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'country', 'journey_stage', 'show_in_directory', 'open_to_referrals', 'created_at']
    list_filter = ['journey_stage', 'country', 'show_in_directory', 'open_to_referrals']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'city', 'professional_headline']


@admin.register(JobTitle)
class JobTitleAdmin(admin.ModelAdmin):
    list_display = ['title', 'sector', 'tier', 'max_score_without_cert']
    list_filter = ['sector', 'tier']
    search_fields = ['title']
    list_editable = ['tier', 'max_score_without_cert']


@admin.register(SkillProfile)
class SkillProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'source', 'current_title', 'target_title', 'created_at']
    list_filter = ['source']
    search_fields = ['user__username', 'current_title', 'target_title']


@admin.register(GapReport)
class GapReportAdmin(admin.ModelAdmin):
    list_display = ['user', 'matcher_version', 'rescored_at', 'created_at']
    list_filter = ['matcher_version']
    search_fields = ['user__username']


@admin.register(ShareToken)
class ShareTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'is_active', 'view_count', 'created_at']
    list_filter = ['is_active']
    search_fields = ['token', 'user__username']


@admin.register(KitFailure)
class KitFailureAdmin(admin.ModelAdmin):
    list_display = ['email', 'event_type', 'created_at']
    list_filter = ['event_type']


@admin.register(OutcomeTracking)
class OutcomeTrackingAdmin(admin.ModelAdmin):
    list_display = ['user', 'status', 'role_landed', 'responded_at']
    list_filter = ['status']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount_cad', 'status', 'created_at']
    list_filter = ['status']


@admin.register(MemberConnection)
class MemberConnectionAdmin(admin.ModelAdmin):
    list_display = ['requester', 'target', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['requester__username', 'target__username', 'message']


@admin.register(VerifiedEmployer)
class VerifiedEmployerAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'website', 'directory_url', 'verified_at']
    list_filter = ['status', 'verified_at']
    search_fields = ['name', 'website', 'notes']
