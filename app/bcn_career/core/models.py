import uuid
from django.db import models
from django.contrib.auth.models import User


JOURNEY_CHOICES = [
    ('pre_arrival', 'Pre-arrival'),
    ('just_arrived', 'Just arrived (under 6 months)'),
    ('been_here', 'Been here a while (1+ years)'),
]

SECTOR_CHOICES = [
    ('finance', 'Finance & Banking / AML'),
    ('technology', 'Technology'),
    ('customer_success', 'Customer Success'),
    ('ux_ui', 'UX/UI Design'),
    ('human_resources', 'Human Resources'),
    ('marketing', 'Marketing & Communications'),
    ('engineering', 'Engineering'),
    ('education', 'Education'),
    ('legal', 'Legal'),
    ('supply_chain', 'Supply Chain & Logistics'),
    ('insurance_accounting', 'Insurance & Accounting'),
    ('product_marketing', 'Product Marketing & Management'),
    ('public_sector', 'Government & Public Sector'),
]

SECTOR_STATUS = {
    'finance': 'complete',
    'technology': 'complete',
    'customer_success': 'complete',
    'ux_ui': 'complete',
    'human_resources': 'complete',
    'marketing': 'complete',
    'engineering': 'complete',
    'education': 'complete',
    'legal': 'complete',
    'supply_chain': 'complete',
    'insurance_accounting': 'complete',
    'product_marketing': 'complete',
    'public_sector': 'complete',
}


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    journey_stage = models.CharField(max_length=20, choices=JOURNEY_CHOICES, blank=True)
    target_sectors = models.JSONField(default=list, blank=True)
    show_in_directory = models.BooleanField(default=False, help_text="Opt in to appear in the community network directory")
    professional_headline = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    linkedin_url = models.CharField(max_length=300, blank=True)
    open_to_referrals = models.BooleanField(default=False, help_text="Open to peer referrals / introductions")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"


class MemberConnection(models.Model):
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('accepted', 'Accepted'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_sent')
    target = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connections_received')
    message = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('requester', 'target')

    def __str__(self):
        return f"{self.requester.username} → {self.target.username} ({self.status})"


class JobTitle(models.Model):
    TIER_CHOICES = [(1, 'Tier 1'), (2, 'Tier 2'), (3, 'Tier 3')]

    id = models.CharField(max_length=50, primary_key=True)
    sector = models.CharField(max_length=30, choices=SECTOR_CHOICES)
    title = models.CharField(max_length=200)
    tier = models.IntegerField(choices=TIER_CHOICES)
    core_skills = models.JSONField(default=list)
    supporting_skills = models.JSONField(default=list)
    missing_certifications = models.JSONField(default=list)
    terminology_gap = models.TextField(blank=True)
    recommended_actions = models.JSONField(default=list)
    max_score_without_cert = models.IntegerField(default=70)
    newcomer_typically_has = models.JSONField(default=list, blank=True)
    newcomer_typically_missing = models.JSONField(default=list, blank=True)
    special_warning = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Job titles"
        ordering = ['sector', 'title']

    def __str__(self):
        return f"{self.title} ({self.get_sector_display()})"


def resume_path(instance, filename):
    """Random file name, so a resume's location can't be guessed from the member's name."""
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return f"resumes/{uuid.uuid4().hex}{'.' + ext if ext in ('pdf', 'docx') else ''}"


class SkillProfile(models.Model):
    SOURCE_CHOICES = [
        ('resume_upload', 'Resume Upload'),
        ('manual_entry', 'Manual Entry'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skill_profiles')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    resume_file = models.FileField(upload_to=resume_path, blank=True, null=True)
    extracted_skills = models.JSONField(default=list)
    years_experience = models.IntegerField(null=True, blank=True)
    highest_credential = models.CharField(max_length=200, blank=True)
    current_title = models.CharField(max_length=200, blank=True)
    target_title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile for {self.user.username} ({self.source})"


class GapReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gap_reports')
    skill_profile = models.ForeignKey(SkillProfile, on_delete=models.CASCADE)
    results = models.JSONField(default=list)
    # Which matcher produced these results ('' = before versioning, 2026-10-21)
    matcher_version = models.CharField(max_length=20, blank=True)
    rescored_at = models.DateTimeField(null=True, blank=True,
                                       help_text="When a matcher fix changed this member's saved scores")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Gap report for {self.user.username} ({self.created_at:%Y-%m-%d})"


class ShareToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    gap_report = models.ForeignKey(GapReport, on_delete=models.CASCADE)
    token = models.CharField(max_length=32, unique=True)
    is_active = models.BooleanField(default=True)
    view_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Share: {self.user.username} ({self.token})"


class KitFailure(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    email = models.EmailField()
    event_type = models.CharField(max_length=50)
    sector = models.CharField(max_length=30, blank=True)
    journey_stage = models.CharField(max_length=20, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class OutcomeTracking(models.Model):
    STATUS_CHOICES = [
        ('landed', 'Landed a role'),
        ('still_looking', 'Still looking'),
        ('making_progress', 'Making progress'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, blank=True)
    role_landed = models.CharField(max_length=200, blank=True)
    company_type = models.CharField(max_length=200, blank=True)
    how_bcn_helped = models.TextField(blank=True)
    testimonial_consent = models.BooleanField(default=False)
    responded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Kept after account deletion (tax records) but unlinked from the person
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    stripe_session_id = models.CharField(max_length=200, blank=True)
    amount_cad = models.IntegerField(default=20000)  # cents
    currency = models.CharField(max_length=3, default='cad')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)


class VerifiedEmployer(models.Model):
    """Employers BCN has checked. Job Bank postings are shown only from these
    (Banks, 2026-10-10: about half of Job Bank postings are fake)."""
    STATUS_CHOICES = [
        ('pending', 'Not checked yet'),
        ('verified', 'Verified by BCN'),
        ('suspect', 'SUSPECT - do not show'),
    ]

    name = models.CharField(max_length=200, unique=True, help_text="Employer name as it appears on Job Bank")
    website = models.URLField(help_text="The company's own website")
    directory_url = models.URLField(blank=True, help_text="Where the company or role also appears (Chamber, AAA, industry association)")
    # New employers start unchecked, so adding one never shows its postings by itself
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, help_text="Log the check: website, directory, red flags looked for (posting repeated for years, Gmail/Yahoo-only contact, no web presence beyond job postings)")
    verified_at = models.DateField(null=True, blank=True, help_text="Date of the last check that marked this employer verified")

    class Meta:
        ordering = ['name']

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.status == 'verified' and not self.notes.strip():
            raise ValidationError({'notes': 'Log the check before marking an employer verified.'})

    def save(self, *args, **kwargs):
        if self.status == 'verified' and not self.verified_at:
            from django.utils import timezone
            self.verified_at = timezone.localdate()
        elif self.status != 'verified':
            self.verified_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


NEWSLETTER_CONSENT_TEXT = ("Yes, send me the BCN newsletter with career tips, events and "
                           "opportunities. I can unsubscribe at any time.")


class NewsletterSubscriber(models.Model):
    """CASL consent record for the BCN newsletter. BCN has no newsletter tool yet,
    so the list lives here and is exported to CSV from admin (Banks, 2026-10-21)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='newsletter')
    email = models.EmailField(help_text="Email the member agreed with")
    consented_at = models.DateTimeField()
    consent_text = models.TextField(help_text="The exact checkbox wording the member ticked")
    source = models.CharField(max_length=100, help_text="Where the member agreed")
    unsubscribed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-consented_at']

    @property
    def is_subscribed(self):
        return self.unsubscribed_at is None

    def __str__(self):
        return f"{self.email} ({'subscribed' if self.is_subscribed else 'unsubscribed'})"
