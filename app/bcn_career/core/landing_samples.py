"""Sample results on the homepage (Banks, 2026-10-22): one pair at random per visit, from different
fields, so the app doesn't read as finance-only. Illustrative, labelled "Sample results" on the page;
skills and licence notes match each role's real data in seed_jobs / jobs_lanes."""

SAMPLE_PAIRS = [
    [{'title': 'Data Analyst', 'score': 82, 'matched': 3, 'total': 4, 'note': 'Missing: Power BI or Tableau'},
     {'title': 'Registered Nurse (RN)', 'score': 70, 'matched': 5, 'total': 5,
      'note': 'Score stops at 70% until you hold your RN licence'}],
    [{'title': 'Project Coordinator', 'score': 84, 'matched': 4, 'total': 5, 'note': 'Missing: Microsoft Project or Asana'},
     {'title': 'Early Childhood Educator', 'score': 70, 'matched': 4, 'total': 5,
      'note': 'Missing: Alberta child care staff certification'}],
    [{'title': 'Bookkeeper', 'score': 85, 'matched': 4, 'total': 5, 'note': 'Missing: GST/HST basics'},
     {'title': 'Settlement Worker', 'score': 64, 'matched': 3, 'total': 5,
      'note': 'Missing: Case management, Information sessions'}],
    [{'title': 'Software Developer', 'score': 85, 'matched': 4, 'total': 4,
      'note': 'Missing: AWS or Azure certification (preferred)'},
     {'title': 'Graphic Designer', 'score': 62, 'matched': 3, 'total': 5, 'note': 'Missing: Typography, Design portfolio'}],
]
