"""
BCN Career Skills Matching Engine
Weighted scoring: core skills = 2 pts, supporting = 1 pt
Certification cap at 70% if the member doesn't hold any of the job's certifications.
The cap is final: no title or credential boost lifts a score past it.
"""

import re

from .normalize import normalize_skills, normalize_title


def normalize_skill(skill):
    """Normalize a skill string for comparison."""
    s = skill.lower()
    s = re.sub(r'[/\\()]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    # Common synonyms / aliases
    ALIASES = {
        'crm': 'customer relationship management',
        'hris': 'human resource information system',
        'ats': 'applicant tracking system',
        'sql': 'structured query language',
        'pm': 'project management',
        'ux': 'user experience',
        'ui': 'user interface',
        'cs': 'customer success',
        'qa': 'quality assurance',
        'devops': 'development operations',
        'ml': 'machine learning',
        'ai': 'artificial intelligence',
        'bi': 'business intelligence',
        'pa': 'personal assistant',
        'ea': 'executive assistant',
    }
    words = s.split()
    expanded = []
    for w in words:
        expanded.append(ALIASES.get(w, w))
    return ' '.join(expanded)


def build_skill_set(skills):
    """Build a normalized set of skills with partial matches."""
    normalized = set()
    for skill in skills:
        ns = normalize_skill(skill)
        normalized.add(ns)
        # Add individual words (lower threshold to 2 chars for abbreviations)
        for word in ns.split():
            if len(word) >= 2:
                normalized.add(word)
    return normalized


def skill_matches(user_skills, required_skill):
    """Check if a user's skills match a required skill — generous matching."""
    normalized = normalize_skill(required_skill)

    # Exact match
    if normalized in user_skills:
        return True

    # Partial containment — check both directions
    for us in user_skills:
        if len(us) >= 3 and us in normalized:
            return True
        if len(normalized) >= 3 and normalized in us:
            return True

    # Word-level match — lower threshold to 40% for compound skills
    required_words = [w for w in normalized.split() if len(w) >= 2]
    if required_words:
        matched = sum(1 for w in required_words if w in user_skills)
        if matched >= max(1, len(required_words) * 0.4):
            return True

    # Check if ANY user skill word appears in ANY required skill word
    user_words = set()
    for us in user_skills:
        for w in us.split():
            if len(w) >= 3:
                user_words.add(w)

    req_words = set()
    for w in normalized.split():
        if len(w) >= 3:
            req_words.add(w)

    overlap = user_words & req_words
    if overlap and len(overlap) >= 1:
        return True

    return False


CERT_WORDS = {'certified', 'certification', 'certificate', 'cert', 'designation',
              'license', 'licence', 'licensed', 'chartered'}
CERT_GENERIC = CERT_WORDS | {'preferred', 'level', 'for', 'lawyers', 'the', 'of'}


def _cert_tokens(text, drop_brackets=False):
    """'P.Eng' -> ['PEng'], 'CompTIA A+' -> ['CompTIA', 'A']; keeps original case."""
    text = (text or '').replace('.', '')
    if drop_brackets:
        text = re.sub(r'\([^)]*\)', ' ', text)
    return re.findall(r'[A-Za-z0-9]+', text)


def _is_acronym(token):
    return len(token) >= 2 and token.isupper()


def held_certifications(user_skills, highest_credential, job):
    """Which of the job's certifications the member says they hold.

    A cert counts when its name words (or its acronym, e.g. CAMS, CPHR) appear in
    the member's highest credential, or in a skill that reads like a credential
    ("CAMS certified", "Licensed paralegal"). A bare acronym on its own also counts,
    unless the job lists it as a skill too ("CPA enrollment", "AWS"), since then
    it may only describe the skill.
    """
    entries = [(t, True) for t in [highest_credential] if t]
    entries += [(s, False) for s in user_skills or []]
    entries = [({w.lower() for w in _cert_tokens(t)}, is_cred) for t, is_cred in entries]
    skill_words = {w.lower() for s in list(job.core_skills) + list(job.supporting_skills)
                   for w in _cert_tokens(s)}

    held = []
    for cert in job.missing_certifications:
        for alt in re.split(r'\s+or\s+', cert):
            tokens = [w for w in _cert_tokens(alt, drop_brackets=True) if w.lower() not in CERT_GENERIC]
            acronyms = [w.lower() for w in tokens if _is_acronym(w)]
            key = acronyms or [w.lower() for w in tokens]
            if not key:
                continue
            for words, is_cred in entries:
                if not set(key) <= words:
                    continue
                bare = (len(key) == 1 and acronyms and words == set(key)
                        and key[0] not in skill_words)
                if is_cred or words & CERT_WORDS or bare:
                    held.append(cert)
                    break
            if cert in held:
                break
    return held


def score_match(user_skills, job, highest_credential=None):
    """
    Score a user's skills against a job title.
    Returns a dict with score, matched/missing skills, band, and notes.
    """
    skill_set = build_skill_set(normalize_skills(user_skills))

    # Score core skills
    core_matched = []
    core_missing = []
    for skill in job.core_skills:
        if skill_matches(skill_set, skill):
            core_matched.append(skill)
        else:
            core_missing.append(skill)

    # Score supporting skills
    supporting_matched = []
    supporting_missing = []
    for skill in job.supporting_skills:
        if skill_matches(skill_set, skill):
            supporting_matched.append(skill)
        else:
            supporting_missing.append(skill)

    # Calculate weighted score
    core_weight = 2
    supporting_weight = 1
    max_core = len(job.core_skills) * core_weight
    max_supporting = len(job.supporting_skills) * supporting_weight
    total_max = max_core + max_supporting

    earned_core = len(core_matched) * core_weight
    earned_supporting = len(supporting_matched) * supporting_weight
    total_earned = earned_core + earned_supporting

    raw_score = (total_earned / total_max * 100) if total_max > 0 else 0

    # Certification cap: applies only when the member holds none of the job's certs
    held = held_certifications(user_skills, highest_credential, job)
    missing_certs = [c for c in job.missing_certifications if c not in held]
    cert_missing = bool(job.missing_certifications) and not held
    cert_capped = False
    if cert_missing and raw_score > job.max_score_without_cert:
        raw_score = job.max_score_without_cert
        cert_capped = True

    score = round(raw_score)

    # Determine band
    if score >= 80:
        band = 'strong'
    elif score >= 50:
        band = 'close'
    else:
        band = 'not_shown'

    return {
        'job': job,
        'score': score,
        'core_matched': core_matched,
        'core_missing': core_missing,
        'supporting_matched': supporting_matched,
        'supporting_missing': supporting_missing,
        'cert_missing': cert_missing,
        'cert_capped': cert_capped,
        'certs_held': held,
        'missing_certifications': missing_certs,
        'band': band,
        'terminology_note': job.terminology_gap or None,
        'special_warning': job.special_warning or None,
        'total_core': len(job.core_skills),
    }


def get_results_for_user(user_skills, target_sectors, target_title=None, highest_credential=None,
                         current_title=None):
    """Run matching against all jobs, return sorted results.
    Shows jobs from selected sectors at 30%+, plus top matches from other sectors.
    Optionally boosts jobs that match the user's stated target title or credential.
    Jobs that are the Canadian equivalent of the user's current or target title
    (e.g. "Relationship Officer" -> Account Manager) show at 30%+ from any sector
    and get a small boost plus a terminology note.
    """
    from .models import JobTitle

    # Canadian equivalents of the user's own titles: job id -> note
    equivalents = {}
    for t in (current_title, target_title):
        eq = normalize_title(t)
        if eq:
            for job_id in eq['job_ids']:
                equivalents.setdefault(job_id, eq['note'])

    target_words = set()
    if target_title:
        for w in re.sub(r'[^a-z0-9 ]', ' ', target_title.lower()).split():
            if len(w) >= 3 and w not in {'and', 'the', 'for', 'with'}:
                target_words.add(w)

    credential_norm = (highest_credential or '').lower()
    cert_boost_jobs = []
    if 'ican' in credential_norm:
        cert_boost_jobs.append('financial_analyst')

    # Primary: selected sectors, 30%+ threshold
    primary_jobs = JobTitle.objects.filter(sector__in=target_sectors)
    results = []
    for job in primary_jobs:
        result = score_match(user_skills, job, highest_credential)
        if result['score'] >= 30:
            result['from_selected_sector'] = True
            results.append(result)

    # Secondary: other sectors, 50%+ threshold (shows transferable skills)
    other_jobs = JobTitle.objects.exclude(sector__in=target_sectors)
    for job in other_jobs:
        result = score_match(user_skills, job, highest_credential)
        threshold = 30 if job.id in equivalents else 50
        if result['score'] >= threshold:
            result['from_selected_sector'] = False
            results.append(result)

    # Apply target-title and credential boosts (never reduce a score)
    for r in results:
        target_boost = 0
        job_words = set()
        for w in re.sub(r'[^a-z0-9 ]', ' ', r['job'].title.lower()).split():
            if len(w) >= 3:
                job_words.add(w)
        overlap = target_words & job_words
        if overlap and r['job'].id not in cert_boost_jobs:
            max_boost = 15
            boost = min(8 + 3 * len(overlap), max_boost)
            target_boost = boost
            r['score'] = min(100, r['score'] + boost)
            r['target_bump'] = True
            r['recomputed_band'] = 'strong' if r['score'] >= 80 else ('close' if r['score'] >= 50 else 'not_shown')
            r['band'] = r['recomputed_band']
        if r['job'].id in cert_boost_jobs:
            r['score'] = min(100, r['score'] + 5)
            r['credential_bump'] = True
            r['band'] = 'strong' if r['score'] >= 80 else ('close' if r['score'] >= 50 else r['band'])
        if r['job'].id in equivalents:
            # Doesn't stack past the target-title cap, and never lifts a cert-capped score
            boost = min(10, 15 - target_boost)
            ceiling = r['job'].max_score_without_cert if r['cert_missing'] else 100
            r['score'] = max(r['score'], min(ceiling, r['score'] + boost))
            r['title_equivalent'] = True
            r['terminology_note'] = equivalents[r['job'].id]
            r['band'] = 'strong' if r['score'] >= 80 else ('close' if r['score'] >= 50 else 'not_shown')
        # The certification cap is final: boosts never lift a score past it
        if r['cert_missing'] and r['score'] > r['job'].max_score_without_cert:
            r['score'] = r['job'].max_score_without_cert
            r['cert_capped'] = True
            r['band'] = 'strong' if r['score'] >= 80 else ('close' if r['score'] >= 50 else 'not_shown')

    # Sort: selected sectors first, then strong > close, then by score
    results.sort(key=lambda r: (
        0 if r.get('from_selected_sector') else 1,
        0 if r['band'] == 'strong' else 1,
        -r['score']
    ))

    return results[:15]
