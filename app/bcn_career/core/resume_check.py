"""Resume check: plain-language feedback on common resume problems (Banks, 2026-11-03).

Rule-based, no AI: the resume text never leaves BCN's server. Each check looks for one thing a
Canadian recruiter or hiring software trips over, most often in CVs written for Nigeria and
elsewhere. Messages are plain sentences that say what we found and what to do. They never promise
interviews, and never suggest inventing anything (Banks, 2026-11-03: checks in plain language).

`check_resume` returns a list of {'key', 'text'} in order of importance. An empty list means none of
the problems below were found, not that the resume is perfect.
"""
import re

MAX_PAGES = 2
# Word files have no page count until Word lays them out; about 500 words fill a resume page
WORDS_PER_PAGE = 500
FEW_WORDS = 120
# The results check needs enough lines to judge, and flags a resume when under 1 in 6 lines has one
MIN_LINES_FOR_RESULTS = 6
MIN_RESULT_SHARE = 1 / 6
FIRST_PERSON_LIMIT = 6

# Personal details Canadian resumes leave out: (label in the message, pattern). Labels as people
# write them ("Date of birth:", "Marital status"), so a sentence that only mentions a word isn't flagged.
PERSONAL_DETAILS = [
    ('date of birth', r'\b(date of birth|d\.o\.b\.?|dob\s*:|birth\s?date)'),
    ('age', r'^\s*age\s*[:\-]?\s*\d{2}\b'),
    ('marital status', r'\bmarital status\b'),
    ('religion', r'^\s*religion\s*[:\-]'),
    ('gender', r'^\s*(gender|sex)\s*[:\-]'),
    ('nationality', r'^\s*nationality\s*[:\-]'),
    ('state of origin', r'\b(state of origin|local government area|l\.g\.a\b|^\s*lga\s*[:\-])'),
    ('next of kin', r'\bnext of kin\b'),
    ('number of children', r'\b(number of children|no\.? of children|dependants\s*:)'),
]

# ID and immigration document numbers: never on a resume
ID_NUMBERS = [
    ('Social Insurance Number (SIN)', r'\b(social insurance number|s\.i\.n\.?\s*[:#]|\bsin\s*(no\.?|number|#)?\s*[:#]?\s*\d{3}[\s-]?\d{3}[\s-]?\d{3})'),
    ('passport number', r'\bpassport\s*(no\b\.?|number|#)'),
    ('permit or visa number', r'\b(permit|visa)\s*(no\b\.?|number|#)|\buci\s*(no\b\.?|number|#|:)'),
    ('NIN or BVN', r'\b(nin|bvn)\s*(no\b\.?|number|#)?\s*[:#]?\s*\d{6,}'),
]

EMAIL = re.compile(r'[\w.+-]+@[\w-]+(\.[\w-]+)+')
REFERENCES = re.compile(r'references?\s+(are\s+|will\s+be\s+)?(available|provided|furnished)?\s*(up)?on\s+request', re.I)
CV_TITLE = re.compile(r'^\s*curriculum\s+vitae\s*$', re.I | re.M)
OBJECTIVE = re.compile(r'^\s*(career\s+|professional\s+|job\s+)?objectives?\s*:?\s*$', re.I | re.M)
EXPERIENCE_HEADING = re.compile(
    r'^\s*(professional\s+|work\s+|relevant\s+|employment\s+|career\s+|volunteer\s+)?'
    r'(experience|employment(\s+history)?|work\s+history|career\s+history)\b', re.I | re.M)
SKILLS_HEADING = re.compile(
    r'^\s*(key\s+|core\s+|technical\s+|professional\s+)?(skills|competencies|areas\s+of\s+expertise|expertise)\b',
    re.I | re.M)
FIRST_PERSON = re.compile(r'\b(I|my|me|My)\b')

YEAR = re.compile(r'\b(19|20)\d{2}\b')
DATE_NUMBERS = re.compile(r'\b\d{1,2}[/.-]\d{1,2}([/.-]\d{2,4})?\b')
PHONE = re.compile(r'\+?\d[\d\s().-]{7,}\d')
RESULT = re.compile(r'\d+(\.\d+)?\s*%|[$₦£€]\s?\d|\b\d[\d,]*(\.\d+)?\s*(k|m|million|thousand)?\+?\b', re.I)


def _found(pattern, text):
    return re.search(pattern, text, re.I | re.M) is not None


def _join(items):
    if len(items) == 1:
        return items[0]
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def _statement_lines(text):
    """Lines long enough to be a duty or an achievement (6+ words)."""
    return [line for line in text.splitlines() if len(line.split()) >= 6]


def _has_result(line):
    line = PHONE.sub(' ', DATE_NUMBERS.sub(' ', YEAR.sub(' ', line)))
    return RESULT.search(line) is not None


def check_resume(text, pages=None, has_picture=False, check_readability=True):
    """Plain-language findings for a resume's text, most important first."""
    words = len(text.split())
    findings = []

    def add(key, message):
        findings.append({'key': key, 'text': message})

    if check_readability and words == 0:
        add('unreadable', "We couldn't read any text in this file. It may be a scanned picture of "
                          "your resume. Rebuild it in the resume template, save it as .docx or PDF, "
                          "and check it again.")
        return findings

    ids = [label for label, pattern in ID_NUMBERS if _found(pattern, text)]
    if ids:
        add('id_numbers', f'Take out your {_join(ids)}. Never put ID or immigration document '
                          f'numbers on a resume.')

    personal = [label for label, pattern in PERSONAL_DETAILS if _found(pattern, text)]
    if personal:
        add('personal_details', f'Take out your {_join(personal)}. Resumes in Canada leave out '
                                f'personal details like these.')

    if has_picture:
        add('picture', "Your resume has a picture in it. If it's a photo of you, take it out. "
                       "Resumes in Canada don't include one.")

    if check_readability and 0 < words < FEW_WORDS:
        add('few_words', 'We could only read a little of your resume. Hiring software may have the '
                         'same problem. Rebuild it in the resume template and check it again.')

    if pages and pages > MAX_PAGES:
        add('too_long', f'Your resume is {pages} pages long. Cut it to {MAX_PAGES} pages. Keep the jobs '
                        f'and details that fit the job you want.')
    elif pages is None and words > WORDS_PER_PAGE * MAX_PAGES:
        add('too_long', f'Your resume looks longer than {MAX_PAGES} pages. Cut it to {MAX_PAGES} pages. '
                        f'Keep the jobs and details that fit the job you want.')

    if words >= FEW_WORDS and not EMAIL.search(text):
        add('no_email', 'Add your email address at the top, under your name.')

    if words >= FEW_WORDS and not EXPERIENCE_HEADING.search(text):
        add('no_experience_heading', 'Add a heading called "Work experience" above your jobs, so '
                                     'hiring software can find them. Volunteer work counts too.')

    if words >= FEW_WORDS and not SKILLS_HEADING.search(text):
        add('no_skills_heading', 'Add a "Skills" section that lists your skills and the tools you use.')

    if CV_TITLE.search(text):
        add('cv_title', 'Put your name at the top instead of "Curriculum Vitae". In Canada it\'s '
                        'called a resume, and it starts with your name.')

    if OBJECTIVE.search(text):
        add('objective', 'Swap your "Objective" for a short summary: 2 or 3 lines on the work you do '
                         'and what you\'re good at.')

    lines = _statement_lines(text)
    if len(lines) >= MIN_LINES_FOR_RESULTS:
        with_results = sum(1 for line in lines if _has_result(line))
        if with_results / len(lines) < MIN_RESULT_SHARE:
            add('few_results', 'Most of your lines list duties. Where you can, add a result: how '
                               'many, how much, how fast, or what changed. Only use numbers you can '
                               'explain in an interview.')

    if len(FIRST_PERSON.findall(text)) >= FIRST_PERSON_LIMIT:
        add('first_person', 'Leave out "I" and "my". Start each line with what you did, like '
                            '"Led", "Built" or "Trained".')

    if REFERENCES.search(text):
        add('references', 'Take out "References available on request". Employers ask for '
                          'references when they need them.')

    return findings
