"""Sign in by email, ignoring letter case.

Accounts store the email as typed at sign-up (the username is the email), but
the login form lowercases what it's given, and SQLite compares exactly. So
"Ada@Example.com" could sign up and then never sign in. This backend matches
the username or email case-insensitively. It still works for admin accounts
whose username isn't an email.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q


class EmailOrUsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or password is None:
            return None
        User = get_user_model()
        users = User.objects.filter(
            Q(username__iexact=username) | Q(email__iexact=username)).order_by('id')
        for user in users:
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        if not users:
            User().set_password(password)  # same work as a real check, so timing doesn't reveal accounts
        return None
