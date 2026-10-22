import csv

from django.contrib import admin, messages
from django.db import models
from django.http import HttpResponse

from core.csv_safe import safe_row
from .emails import send_introduction_request
from .models import EmployerRole, Introduction, TalentProfile


@admin.action(description='Export selected (opted-in, confirmed in last 90 days) to CSV')
def export_csv(modeladmin, request, queryset):
    resp = HttpResponse(content_type='text/csv')
    resp['Content-Disposition'] = 'attachment; filename=talent_pool.csv'
    w = csv.writer(resp)
    w.writerow(['user_id', 'first_name', 'last_name', 'email', 'province', 'job_type',
                'work_setup', 'relocation', 'relocation_cities', 'available_from',
                'work_authorized', 'last_confirmed_at'])
    for p in queryset.filter(opted_in=True).select_related('user'):
        if p.is_stale():
            continue  # consent not reconfirmed in 90 days
        w.writerow(safe_row([p.user_id, p.user.first_name, p.user.last_name, p.user.email,
                             p.province, p.job_type, p.work_setup, p.relocation, p.relocation_cities,
                             p.available_from, p.work_authorized, p.last_confirmed_at]))
    return resp


@admin.register(TalentProfile)
class TalentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'opted_in', 'province', 'job_type', 'work_setup',
                    'available_from', 'last_confirmed_at']
    list_filter = ['opted_in', 'province', 'job_type', 'work_setup', 'relocation',
                   'work_authorized', 'available_from']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['consent_version', 'opted_in_at', 'opted_out_at', 'reconfirm_sent_at']
    actions = [export_csv]


@admin.register(EmployerRole)
class EmployerRoleAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'city', 'province', 'created_at']
    list_filter = ['province']
    search_fields = ['title', 'company']
    formfield_overrides = {models.URLField: {'assume_scheme': 'https'}}


@admin.action(description='Mark as shared with employer (approved only)')
def mark_shared(modeladmin, request, queryset):
    shared = sum(intro.mark_shared() for intro in queryset.select_related('talent'))
    skipped = queryset.count() - shared
    modeladmin.message_user(request, f'Marked {shared} as shared with the employer.')
    if skipped:
        modeladmin.message_user(
            request, f'Skipped {skipped}: only introductions the member approved, '
            'from members still in the pool, can be shared.', messages.WARNING)


EMAIL_FAILED = ("The request email to {who} didn't send. They can still answer it on their "
                "profile page. Select it and run \"Resend introduction email\" once email works.")


@admin.action(description='Resend introduction email (pending only)')
def resend_request(modeladmin, request, queryset):
    sent = failed = 0
    for intro in queryset.filter(status='pending').select_related('talent__user', 'role'):
        if intro.is_expired():
            continue
        if send_introduction_request(intro):
            sent += 1
        else:
            failed += 1
    modeladmin.message_user(request, f'Resent {sent} introduction emails.')
    if failed:
        modeladmin.message_user(request, f'{failed} still failed. Check the email settings.',
                                messages.ERROR)


@admin.register(Introduction)
class IntroductionAdmin(admin.ModelAdmin):
    list_display = ['talent', 'role', 'status', 'requested_at', 'email_sent_at', 'responded_at', 'shared_at']
    list_filter = ['status', ('email_sent_at', admin.EmptyFieldListFilter)]
    # Only the member can approve or decline, so status is never edited by hand.
    readonly_fields = ['status', 'token', 'email_sent_at', 'responded_at', 'shared_at']
    actions = [mark_shared, resend_request]

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # Only members with current consent and work authorization can be asked about a role.
        if db_field.name == 'talent':
            kwargs['queryset'] = Introduction.eligible_talent().select_related('user')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if not change and not send_introduction_request(obj):
            self.message_user(request, EMAIL_FAILED.format(who=obj.talent.user), messages.ERROR)
