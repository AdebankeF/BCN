"""Matching helper for the outreach agent: who in the pool fits an employer role?"""
import re

from core.matching import score_match
from core.models import JobTitle, SkillProfile
from core.normalize import normalize_title
from .models import TalentProfile

STOP = {'and', 'the', 'for', 'with', 'senior', 'junior', 'intermediate', 'lead'}
MIN_SCORE = 50  # 'close' band or better in the core matcher


def _words(text):
    return {w for w in re.sub(r'[^a-z0-9 ]', ' ', (text or '').lower()).split()
            if len(w) >= 3 and w not in STOP}


def _title_words(title):
    """Words of a title plus its Canadian equivalent ("Relationship Officer" -> Account Manager)."""
    words = _words(title)
    eq = normalize_title(title)
    if eq:
        words |= _words(eq['canadian_title'])
    return words


def _location_ok(profile, role):
    return profile.province == role.province or profile.relocation in ('yes', 'maybe')


def candidates_for(role, min_matches=2):
    """Return opted-in, fresh, work-authorized candidates for a role.

    A candidate fits when their latest skills score MIN_SCORE+ against a knowledge-base
    job whose title shares a word with the role title, or their own current/target
    title (or its Canadian equivalent) shares a word with it. Returns [] when fewer than min_matches fit.
    """
    role_words = _words(role.title)
    jobs = [j for j in JobTitle.objects.all() if role_words & _words(j.title)]

    pool = TalentProfile.objects.filter(opted_in=True, work_authorized=True).select_related('user')
    matched = []
    for p in pool:
        if p.is_stale() or not _location_ok(p, role):
            continue
        sp = SkillProfile.objects.filter(user=p.user).order_by('-created_at').first()
        if not sp:
            continue
        title_fit = role_words & (_title_words(sp.current_title) | _title_words(sp.target_title))
        skill_fit = any(score_match(sp.extracted_skills, j, sp.highest_credential)['score'] >= MIN_SCORE for j in jobs)
        if title_fit or skill_fit:
            matched.append(p)
    return matched if len(matched) >= min_matches else []
