from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.models import GapReport, SkillProfile
from .emails import RECONFIRM_SALT
from .forms import TalentOptInForm
from .models import Introduction, TalentProfile

NEXT_STEP_URL = 'results'
RECONFIRM_MAX_AGE = 60 * 60 * 24 * 30  # reconfirm links work for 30 days

ALBERTA_CITIES = {
    'calgary', 'edmonton', 'grande prairie', 'peace river', 'fort mcmurray',
    'lloydminster', 'cold lake', 'whitecourt', 'medicine hat', 'lethbridge',
    'brooks', 'red deer', 'airdrie', 'strathmore', 'cochrane', 'chestermere',
    'okotoks', 'high river',
}


def _extracted_summary(user):
    """Profession, skills and experience the app already extracted (not re-asked)."""
    sp = SkillProfile.objects.filter(user=user).order_by('-created_at').first()
    if not sp:
        return None
    profession = sp.current_title or sp.target_title
    if not profession:
        gr = GapReport.objects.filter(user=user).order_by('-created_at').first()
        if gr and gr.results:
            profession = gr.results[0]['job_title']
    return {
        'profession': profession or '—',
        'skills': sp.extracted_skills[:8],
        'years': sp.years_experience,
    }


@login_required
def talent_opt_in(request):
    """Optional step after match results. Skippable; the box starts unticked."""
    profile = TalentProfile.objects.filter(user=request.user).first()
    if request.method == 'POST':
        if 'skip' in request.POST:
            return redirect(NEXT_STEP_URL)
        form = TalentOptInForm(request.POST, instance=profile or TalentProfile(user=request.user))
        if form.is_valid():
            if form.cleaned_data.get('join'):
                profile = form.save(commit=False)
                profile.opt_in()
                profile.reconfirm_sent_at = None
                profile.save()
                messages.success(request, "You're in the BCN Talent Pool.")
            elif profile and profile.opted_in:
                # Unticking the box leaves the pool. Answers on this form are not saved.
                profile.refresh_from_db()
                profile.opt_out()
                profile.save()
                messages.info(request, "You've left the Talent Pool.")
            elif not profile or not profile.opted_in:
                # Continue without the tick would look like joining; say so instead of leaving quietly
                form.add_error('join', 'Tick this box to join, or choose Skip for now.')
                return render(request, 'talent/opt_in.html', {
                    'form': form, 'summary': _extracted_summary(request.user)})
            # Not joining: nothing is saved without consent.
            return redirect(NEXT_STEP_URL)
    else:
        initial = {'join': bool(profile and profile.opted_in)}
        if not (profile and profile.province):
            city = getattr(getattr(request.user, 'profile', None), 'city', '')
            if city.strip().lower() in ALBERTA_CITIES:
                initial['province'] = 'AB'
        form = TalentOptInForm(instance=profile, initial=initial)
    return render(request, 'talent/opt_in.html', {
        'form': form,
        'summary': _extracted_summary(request.user),
    })


@login_required
def talent_toggle(request):
    """Profile settings: join/leave anytime."""
    if request.method == 'POST':
        profile = TalentProfile.objects.filter(user=request.user).first()
        if profile and profile.opted_in:
            profile.opt_out()
            profile.save()
            messages.info(request, "You've left the Talent Pool.")
        else:
            return redirect('talent_opt_in')
    return redirect('profile')


def introduction_respond(request, token, answer):
    """Candidate approves or declines one employer introduction (no login needed)."""
    if answer not in ('yes', 'no'):
        raise Http404
    intro = get_object_or_404(Introduction.objects.select_related('talent', 'role'), token=token)
    if intro.status == 'pending' and intro.is_expired():
        intro.status = 'expired'
        intro.save()
    if intro.status != 'pending' or not intro.talent.opted_in:
        return render(request, 'talent/intro_closed.html', {'intro': intro})
    # GET only shows a confirm button, so link scanners in mail apps can't answer for them.
    if request.method == 'POST':
        # Conditional update: only a still-pending, unexpired request from a member still
        # in the pool can be answered, even if the expiry job or another click runs at once.
        cutoff = timezone.now() - timedelta(days=Introduction.expires_days)
        updated = Introduction.objects.filter(
            pk=intro.pk, status='pending', requested_at__gte=cutoff, talent__opted_in=True,
        ).update(status='approved' if answer == 'yes' else 'declined', responded_at=timezone.now())
        intro.refresh_from_db()
        if not updated:
            return render(request, 'talent/intro_closed.html', {'intro': intro})
        return render(request, 'talent/intro_done.html', {'intro': intro})
    return render(request, 'talent/intro_confirm.html', {'intro': intro, 'answer': answer})


def reconfirm(request, token, action):
    """One-click 90-day check-in. Token = signed user id (see talent_reconfirm)."""
    if action not in ('still', 'update', 'leave'):
        raise Http404
    # "Leave" is the unsubscribe link in every email; CASL needs it to keep working
    # (at least 60 days), so it never expires. The other actions do.
    max_age = None if action == 'leave' else RECONFIRM_MAX_AGE
    try:
        user_id = signing.loads(token, salt=RECONFIRM_SALT, max_age=max_age)
    except signing.BadSignature:
        return render(request, 'talent/intro_closed.html')
    profile = get_object_or_404(TalentProfile, user_id=user_id)
    if request.method == 'POST':
        if action == 'still':
            profile.last_confirmed_at = timezone.now()
        elif action == 'leave':
            profile.opt_out()
        profile.save()
        if action == 'update':
            return redirect('talent_opt_in')
        return render(request, 'talent/reconfirm_done.html', {'action': action})
    return render(request, 'talent/reconfirm_confirm.html', {'action': action})
