"""Sample result on the homepage. One card at random per visit (Banks, 2026-10-26: the landing page is
built around one match card, always a sample role, never a real member's results), drawn from different
fields so the app doesn't read as finance-only. Labelled "Sample result" on the page; skills and licence
notes match each role's real data in seed_jobs / jobs_lanes."""

SAMPLES = [
    {'title': 'Data Analyst', 'sector': 'technology', 'score': 82, 'matched': 3, 'total': 4,
     'note': 'Missing: Power BI or Tableau'},
    {'title': 'Registered Nurse (RN)', 'sector': 'health_community', 'score': 70, 'matched': 5, 'total': 5,
     'note': 'Score stops at 70% until you hold your RN licence'},
    {'title': 'Project Coordinator', 'sector': 'technology', 'score': 84, 'matched': 4, 'total': 5,
     'note': 'Missing: Microsoft Project or Asana'},
    {'title': 'Early Childhood Educator', 'sector': 'health_community', 'score': 70, 'matched': 4, 'total': 5,
     'note': 'Missing: Alberta child care staff certification'},
    {'title': 'Bookkeeper', 'sector': 'insurance_accounting', 'score': 85, 'matched': 4, 'total': 5,
     'note': 'Missing: GST/HST basics'},
    {'title': 'Settlement Worker', 'sector': 'health_community', 'score': 64, 'matched': 3, 'total': 5,
     'note': 'Missing: Case management, Information sessions'},
    {'title': 'Software Developer', 'sector': 'technology', 'score': 85, 'matched': 4, 'total': 4,
     'note': 'Missing: AWS or Azure certification (preferred)'},
    {'title': 'Graphic Designer', 'sector': 'creative_language', 'score': 62, 'matched': 3, 'total': 5,
     'note': 'Missing: Typography, Design portfolio'},
]
