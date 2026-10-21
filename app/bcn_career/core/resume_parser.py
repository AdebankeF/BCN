"""
Resume skill extraction.
Pulls text out of uploaded PDFs (no external AI yet) and finds which of the
BCN skill lexicon terms actually appear in the document. Falls back to an
empty list (so the user reviews and adds skills manually) rather than faking
a profile.
"""

import re

from .normalize import skills_in_text

try:
    import pdfplumber
    PDF_READY = True
except Exception:
    PDF_READY = False


def _skill_lexicon():
    """Build the full list of skills/certs we can recognise, from the KB."""
    from .models import JobTitle

    seen = {}
    for job in JobTitle.objects.all():
        for skill in list(job.core_skills) + list(job.supporting_skills) + list(job.missing_certifications):
            seen[skill.strip()] = True
    return sorted(seen.keys(), key=len, reverse=True)


def extract_text_from_pdf(file_obj):
    """Extract plain text from a PDF file object. Returns '' if unreadable."""
    if not PDF_READY:
        return ''
    try:
        with pdfplumber.open(file_obj) as pdf:
            parts = []
            for page in pdf.pages:
                text = page.extract_text() or ''
                parts.append(text)
            return '\n'.join(parts)
    except Exception:
        return ''


def extract_skills(file_obj):
    """Return (skills, source_flag, warning_or_None)."""
    text = extract_text_from_pdf(file_obj)
    if not text.strip():
        return [], False, (
            "We couldn't read text from this file (it may be a scanned image). "
            "No skills were pre-filled — please add your skills below."
        )

    text_lower = ' '.join(text.lower().split())
    lexicon = _skill_lexicon()

    matched = []
    for skill in lexicon:
        needle = re.sub(r'\s+', ' ', skill.lower().strip())
        # Normalize separators in the document the same way
        if needle and re.sub(r'[/\\()]', ' ', needle) in text_lower:
            matched.append(skill)

    # Foreign phrasing the lexicon misses ("deposit mobilisation", "CBN regulations")
    for skill in skills_in_text(text_lower):
        if skill not in matched:
            matched.append(skill)

    # De-duplicate near-identical results and cap the list
    seen = set()
    cleaned = []
    for skill in matched:
        base = re.sub(r'[^a-z]', '', skill.lower())
        if base and base not in seen:
            seen.add(base)
            cleaned.append(skill)

    if not cleaned:
        return [], True, (
            "We scanned your resume but didn't recognise known skill keywords. "
            "Please add your skills below so we can still match you."
        )

    return cleaned[:12], True, None