import secrets
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

CONSENT_VERSION = '2026-10-v1'

PROVINCE_CHOICES = [
    ('AB', 'Alberta'), ('BC', 'British Columbia'), ('MB', 'Manitoba'),
    ('NB', 'New Brunswick'), ('NL', 'Newfoundland and Labrador'),
    ('NS', 'Nova Scotia'), ('NT', 'Northwest Territories'), ('NU', 'Nunavut'),
    ('ON', 'Ontario'), ('PE', 'Prince Edward Island'), ('QC', 'Quebec'),
    ('SK', 'Saskatchewan'), ('YT', 'Yukon'),
]


class TalentProfile(models.Model):
    JOB_TYPES = [('full_time', 'Full-time'), ('contract', 'Contract'),
                 ('part_time', 'Part-time'), ('any', 'Any')]
    WORK_SETUPS = [('in_person', 'In-person'), ('hybrid', 'Hybrid'),
                   ('remote', 'Remote'), ('any', 'Any')]
    RELOCATION = [('yes', 'Yes'), ('no', 'No'), ('maybe', 'Maybe')]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='talent_profile')
    opted_in = models.BooleanField(default=False)
    consent_version = models.CharField(max_length=20, blank=True)
    opted_in_at = models.DateTimeField(null=True, blank=True)
    opted_out_at = models.DateTimeField(null=True, blank=True)

    # The core app stores city/country only, so province is asked here.
    province = models.CharField(max_length=2, choices=PROVINCE_CHOICES, blank=True)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES, blank=True)
    work_setup = models.CharField(max_length=20, choices=WORK_SETUPS, blank=True)
    relocation = models.CharField(max_length=10, choices=RELOCATION, blank=True)
    relocation_cities = models.CharField(max_length=255, blank=True)
    available_from = models.DateField(null=True, blank=True)
    work_authorized = models.BooleanField(null=True)  # yes/no only

    last_confirmed_at = models.DateTimeField(null=True, blank=True)
    reconfirm_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def opt_in(self):
        now = timezone.now()
        self.opted_in = True
        self.consent_version = CONSENT_VERSION
        self.opted_in_at = now
        self.last_confirmed_at = now
        self.opted_out_at = None

    def opt_out(self):
        self.opted_in = False
        self.opted_out_at = timezone.now()

    def is_stale(self, days=90):
        return (not self.last_confirmed_at or
                timezone.now() - self.last_confirmed_at > timedelta(days=days))

    def __str__(self):
        return f"{self.user} ({'in' if self.opted_in else 'out'})"


class EmployerRole(models.Model):
    """A role BCN is sourcing for (entered by admin or the outreach agent)."""
    company = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    city = models.CharField(max_length=100, blank=True)
    province = models.CharField(max_length=2, choices=PROVINCE_CHOICES, default='AB')
    posting_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.company}"


def _token():
    return secrets.token_urlsafe(32)


class Introduction(models.Model):
    """Per-role consent: nothing is shared until the candidate approves."""
    STATUS = [('pending', 'Pending candidate'), ('approved', 'Approved'),
              ('declined', 'Declined'), ('shared', 'Shared with employer'),
              ('expired', 'Expired')]

    talent = models.ForeignKey(TalentProfile, on_delete=models.CASCADE,
                               related_name='introductions')
    role = models.ForeignKey(EmployerRole, on_delete=models.CASCADE,
                             related_name='introductions')
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    token = models.CharField(max_length=64, unique=True, default=_token)
    requested_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    shared_at = models.DateTimeField(null=True, blank=True)
    # Empty means the request email hasn't gone out (yet): admin can resend it
    email_sent_at = models.DateTimeField(null=True, blank=True)
    expires_days = 7

    # Wording shown to the member on their profile page.
    MEMBER_STATUS = {'pending': 'Waiting for your answer', 'approved': 'You said yes',
                     'declined': 'You said no', 'shared': 'Shared with the employer',
                     'expired': 'Expired, no answer'}

    class Meta:
        unique_together = ('talent', 'role')
        ordering = ['-requested_at']

    def clean(self):
        """No introduction without current consent: in the pool, reconfirmed within
        90 days, and a yes to being authorized to work in Canada."""
        from django.core.exceptions import ValidationError
        t = getattr(self, 'talent', None)
        if t is None:
            return
        if not t.opted_in:
            raise ValidationError({'talent': 'This member has left the Talent Pool.'})
        if t.is_stale():
            raise ValidationError({'talent': "This member hasn't reconfirmed in 90 days. "
                                             'Wait for them to confirm before asking.'})
        if t.work_authorized is not True:
            raise ValidationError({'talent': "This member hasn't confirmed they can work in Canada."})

    @classmethod
    def eligible_talent(cls):
        cutoff = timezone.now() - timedelta(days=90)
        return TalentProfile.objects.filter(opted_in=True, work_authorized=True,
                                            last_confirmed_at__gte=cutoff)

    def is_expired(self):
        return timezone.now() > self.requested_at + timedelta(days=self.expires_days)

    def can_share(self):
        return self.status == 'approved' and self.talent.opted_in

    def mark_shared(self):
        """Record that BCN sent the profile to the employer. Only after the member said yes."""
        if not self.can_share():
            return False
        # Re-checked in the database at the moment of sharing, in case the member
        # left the pool after the admin page loaded.
        now = timezone.now()
        updated = Introduction.objects.filter(
            pk=self.pk, status='approved', talent__opted_in=True,
        ).update(status='shared', shared_at=now)
        if updated:
            self.status, self.shared_at = 'shared', now
        return bool(updated)

    def member_status(self):
        return self.MEMBER_STATUS.get(self.status, self.status)

    @classmethod
    def expire_pending(cls):
        """Close pending requests older than expires_days. Returns how many."""
        cutoff = timezone.now() - timedelta(days=cls.expires_days)
        return cls.objects.filter(status='pending', requested_at__lt=cutoff).update(status='expired')

    def __str__(self):
        return f"{self.talent.user} → {self.role} ({self.status})"
