"""
Resume skill extraction.
Pulls text out of uploaded PDFs (no external AI yet) and finds which of the
BCN skill lexicon terms actually appear in the document. Falls back to an
empty list (so the user reviews and adds skills manually) rather than faking
a profile.
"""

import re
from collections import namedtuple

from .normalize import skills_in_text

try:
    import pdfplumber
    PDF_READY = True
except Exception:
    PDF_READY = False


def _skill_lexicon():
    """Build the full list of skills/certs we can recognize, from the KB."""
    from .models import JobTitle

    seen = {}
    for job in JobTitle.objects.all():
        for skill in list(job.core_skills) + list(job.supporting_skills) + list(job.missing_certifications):
            seen[skill.strip()] = True
    return sorted(seen.keys(), key=len, reverse=True)


# A resume is a few pages; reading only the first ones stops a huge PDF tying up the server
MAX_PDF_PAGES = 10


def extract_text_from_pdf(file_obj):
    """Extract plain text from a PDF file object. Returns '' if unreadable."""
    if not PDF_READY:
        return ''
    try:
        with pdfplumber.open(file_obj) as pdf:
            parts = []
            for page in pdf.pages[:MAX_PDF_PAGES]:
                text = page.extract_text() or ''
                parts.append(text)
            return '\n'.join(parts)
    except Exception:
        return ''


# Was 12, which cut a typical Business Analyst resume down to its generic skills.
# 25 cut experienced communications resumes short (Banks, 2026-10-23).
MAX_RESUME_SKILLS = 35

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


# Word makes at most 3 headers and 3 footers per section; a header is a few KB
MAX_HEADER_PARTS = 12
MAX_HEADER_XML_BYTES = 512 * 1024

# A picture smaller than this (in points, 72 to an inch) is an icon or a bullet, not a photo
MIN_PICTURE_SIDE = 40

ResumeRead = namedtuple('ResumeRead', 'text pages has_picture layout')
UNREAD = ResumeRead('', None, False, {})
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def _docx_layout(z):
    """Where a Word resume keeps its text: header/footer text, and whether any text sits in a table,
    a text box or a multi-column layout. Hiring software often misreads all four."""
    from xml.etree import ElementTree

    def xml(name):
        info = z.getinfo(name)
        return ElementTree.fromstring(z.read(info)) if info.file_size <= MAX_DOCX_XML_BYTES else None

    def has_text(node):
        return any((t.text or '').strip() for t in node.iter(f'{W}t'))

    header_text = []
    # A real resume has a few headers and footers; a crafted file can hold hundreds, each up to the size cap
    parts = [n for n in z.namelist() if re.fullmatch(r'word/(header|footer)\d*\.xml', n)]
    for name in parts[:MAX_HEADER_PARTS]:
        if z.getinfo(name).file_size <= MAX_HEADER_XML_BYTES:
            root = xml(name)
            if root is not None:
                header_text.append(' '.join(t.text or '' for t in root.iter(f'{W}t')))
    body = xml('word/document.xml')
    if body is None:
        return {'header_text': '\n'.join(header_text)}
    return {
        'header_text': '\n'.join(header_text),
        'tables': any(has_text(tbl) for tbl in body.iter(f'{W}tbl')),
        'text_boxes': any(has_text(box) for box in body.iter(f'{W}txbxContent')),
        'columns': any(int(cols.get(f'{W}num', '1') or 1) > 1 for cols in body.iter(f'{W}cols')),
    }


def read_resume(file_obj, kind='pdf'):
    """ResumeRead(text, pages, has_picture, layout) for the resume check. pages is None for Word
    files, which have no page count until Word lays them out; layout is filled for Word files only.
    Never raises: an unreadable file gives UNREAD."""
    import zipfile
    pos = file_obj.tell() if hasattr(file_obj, 'tell') else 0
    try:
        if kind == 'docx':
            text = extract_text_from_docx(file_obj)
            file_obj.seek(pos)
            try:
                with zipfile.ZipFile(file_obj) as z:
                    has_picture = any(n.startswith('word/media/') for n in z.namelist())
                    layout = _docx_layout(z)
            except Exception:
                has_picture, layout = False, {}
            return ResumeRead(text, None, has_picture, layout)
        if not PDF_READY:
            return UNREAD
        try:
            with pdfplumber.open(file_obj) as pdf:
                pages = pdf.pages[:MAX_PDF_PAGES]
                text = '\n'.join(page.extract_text() or '' for page in pages)
                has_picture = any(
                    (img.get('width') or 0) >= MIN_PICTURE_SIDE and (img.get('height') or 0) >= MIN_PICTURE_SIDE
                    for page in pages for img in page.images)
                return ResumeRead(text, len(pdf.pages), has_picture, {})
        except Exception:
            return UNREAD
    finally:
        if hasattr(file_obj, 'seek'):
            file_obj.seek(pos)


def extract_skills(file_obj, kind='pdf', text=None):
    """Return (skills, source_flag, warning_or_None). Pass text when the file was already read."""
    if text is None:
        text = extract_text_from_docx(file_obj) if kind == 'docx' else extract_text_from_pdf(file_obj)
    if hasattr(file_obj, 'seek'):
        file_obj.seek(0)
    if not text.strip():
        return [], False, (
            "We couldn't read text from this file (it may be a scanned image). "
            "No skills were pre-filled — please add your skills below."
        )

    cleaned = skills_from_text(text)

    if not cleaned:
        return [], True, (
            "We scanned your resume but didn't recognize known skill keywords. "
            "Please add your skills below so we can still match you."
        )

    return cleaned[:MAX_RESUME_SKILLS], True, None


def skills_from_text(text):
    """Known skills mentioned in free text, in the order they appear, without near-duplicates."""
    text_lower = ' '.join(text.lower().split())
    lexicon = _skill_lexicon()

    # (position in the resume, skill): skills are kept in the order the resume mentions
    # them, so the cap below never drops short, specific skills (SQL, Jira) in favour
    # of long generic ones ("Stakeholder communication").
    found = []
    for skill in lexicon:
        needle = re.sub(r'\s+', ' ', skill.lower().strip())
        # Normalize separators in the document the same way
        pos = text_lower.find(re.sub(r'[/\\()]', ' ', needle)) if needle else -1
        if pos >= 0:
            found.append((pos, skill))

    # Foreign phrasing the lexicon misses ("deposit mobilisation", "CBN regulations")
    for phrase_pos, skill in skills_in_text(text_lower, with_positions=True):
        found.append((phrase_pos, skill))

    matched = []
    for _, skill in sorted(found, key=lambda x: x[0]):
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

    return cleaned
