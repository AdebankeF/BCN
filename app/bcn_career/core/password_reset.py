"""Forgot-password flow, built on Django's own reset views.

The page always says "check your email", whether or not the address has an
account, so it can't be used to find out who is a member. Requests are rate
limited, and a failed send is logged instead of showing an error page.
"""
import logging

from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import PasswordResetForm
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.shortcuts import render
from django.urls import reverse_lazy

from . import throttle

log = logging.getLogger(__name__)

RESET_MAX_PER_EMAIL = 3
RESET_MAX_PER_IP = 10
RESET_WINDOW_SECONDS = 60 * 60


class SafeResetForm(PasswordResetForm):
    def send_mail(self, *args, **kwargs):
        try:
            super().send_mail(*args, **kwargs)
        except Exception:
            log.exception('Password reset email could not be sent')


class ForgotPasswordView(auth_views.PasswordResetView):
    form_class = SafeResetForm
    template_name = 'screens/password_reset.html'
    email_template_name = 'emails/password_reset.txt'
    subject_template_name = 'emails/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_sent')

    def post(self, request, *args, **kwargs):
        email = request.POST.get('email', '').strip().lower()
        ip = throttle.client_ip(request)
        if (throttle.is_limited('reset-email', email, RESET_MAX_PER_EMAIL)
                or throttle.is_limited('reset-ip', ip, RESET_MAX_PER_IP)):
            return render(request, self.template_name, {
                'error': 'Too many requests. Please wait an hour and try again.'}, status=429)
        throttle.hit('reset-email', email, RESET_WINDOW_SECONDS)
        throttle.hit('reset-ip', ip, RESET_WINDOW_SECONDS)
        return super().post(request, *args, **kwargs)


class ResetSentView(auth_views.PasswordResetDoneView):
    template_name = 'screens/password_reset_sent.html'


class SetNewPasswordView(auth_views.PasswordResetConfirmView):
    template_name = 'screens/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')

    def form_valid(self, form):
        response = super().form_valid(form)
        send_password_changed(form.user)
        return response


def send_password_changed(user):
    """Tell the member their password changed, so a reset they didn't ask for doesn't go unnoticed
    (break test, 2026-11-28). A failed send is logged; the new password still works."""
    try:
        send_mail('Your BCN career app password was changed',
                  render_to_string('emails/password_changed.txt', {'user': user}), None, [user.email])
    except Exception:
        log.exception('Password changed email could not be sent')


class ResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = 'screens/password_reset_complete.html'
