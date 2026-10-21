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


MAX_DOCX_XML_BYTES = 10 * 1024 * 1024  # guards against zip bombs


def sniff_type(file_obj):
    """Real file type from its first bytes, not the name or what the browser claims:
    'pdf', 'docx', 'doc' (old binary Word), or None."""
    import zipfile
    pos = file_obj.tell() if hasattr(file_obj, 'tell') else 0
    head = file_obj.read(8)
    file_obj.seek(pos)
    if head.startswith(b'%PDF-'):
        return 'pdf'
    if head.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
        return 'doc'
    if head.startswith(b'PK\x03\x04'):
        try:
            with zipfile.ZipFile(file_obj) as z:
                ok = 'word/document.xml' in z.namelist()
        except zipfile.BadZipFile:
            ok = False
        file_obj.seek(pos)
        return 'docx' if ok else None
    return None


def extract_text_from_docx(file_obj):
    """Plain text of a .docx (paragraph by paragraph). Returns '' if unreadable."""
    import zipfile
    from xml.etree import ElementTree
    w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    try:
        with zipfile.ZipFile(file_obj) as z:
            info = z.getinfo('word/document.xml')
            if info.file_size > MAX_DOCX_XML_BYTES:
                return ''
            root = ElementTree.fromstring(z.read(info))
    except Exception:
        return ''
    paragraphs = []
    for p in root.iter(f'{w}p'):
        text = ''.join(t.text or '' for t in p.iter(f'{w}t'))
        if text.strip():
            paragraphs.append(text)
    return '\n'.join(paragraphs)


def extract_skills(file_obj, kind='pdf'):
    """Return (skills, source_flag, warning_or_None)."""
    text = extract_text_from_docx(file_obj) if kind == 'docx' else extract_text_from_pdf(file_obj)
    if hasattr(file_obj, 'seek'):
        file_obj.seek(0)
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