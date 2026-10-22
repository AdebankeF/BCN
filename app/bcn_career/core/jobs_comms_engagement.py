"""Communications, community and stakeholder roles (Banks, 2026-10-23): a communications background
leads to many Canadian roles beyond "Communications Advisor", especially in government and stakeholder
work. No certificate caps these scores; hiring is on experience and writing samples.

seed_jobs adds these to its JOBS list. Their summaries live in role_summaries.ROLE_INFO.
"""

COMMS_JOBS = [
    {'id': 'internal_comms_specialist', 'sector': 'marketing',
     'title': 'Internal Communications Specialist / Advisor', 'tier': 3,
     'core_skills': ['Internal communications', 'Employee engagement', 'Writing and editing',
                     'Communications planning', 'Stakeholder communication'],
     'supporting_skills': ['Intranet (SharePoint)', 'Issues management', 'Engagement analytics'],
     'missing_certifications': [],
     'terminology_gap': 'Postings also say "Employee Communications Advisor" or "Employee Experience Specialist". '
                        'Banks, insurers, utilities, hospitals and governments all hire for this.',
     'recommended_actions': ['Show 3 samples: a staff announcement, an intranet page and a leader message',
                             'Show results from employee surveys or listening programs you ran',
                             'Optional: join IABC for events and the CMP certification later'],
     'max_score_without_cert': 100},

    {'id': 'issues_management_advisor', 'sector': 'marketing',
     'title': 'Issues Management Advisor', 'tier': 3,
     'core_skills': ['Issues management', 'Crisis communication', 'Media relations', 'Briefing notes',
                     'Stakeholder communication'],
     'supporting_skills': ['Media monitoring', 'Writing and editing', 'Communications planning'],
     'missing_certifications': [],
     'terminology_gap': 'Governments, health systems, utilities, energy companies and large employers hire for '
                        'this. Postings also say "Issues and Crisis Communications Advisor" or "Issues Manager".',
     'recommended_actions': ['Show an issue or crisis you handled: what happened, what you did, the result',
                             'Write a sample briefing note and holding statement on a current issue',
                             'Learn media monitoring tools, such as Meltwater or Cision'],
     'max_score_without_cert': 100},

    {'id': 'community_manager', 'sector': 'marketing',
     'title': 'Community Manager / Community Engagement Specialist', 'tier': 3,
     'core_skills': ['Community management', 'Community engagement', 'Event coordination', 'Content creation',
                     'Engagement analytics'],
     'supporting_skills': ['Social media', 'Partnerships', 'Stakeholder communication'],
     'missing_certifications': [],
     'terminology_gap': 'Tech companies, non-profits, associations and member organisations hire community '
                        'managers. Running a WhatsApp, LinkedIn or church community counts: describe its size, '
                        'events and results.',
     'recommended_actions': ['Show a community you built or ran, with its growth and events',
                             'Learn one community platform, such as Circle, Discourse or Common Room',
                             'Track and report engagement, not just member numbers'],
     'max_score_without_cert': 100},

    {'id': 'stakeholder_engagement_advisor', 'sector': 'public_sector',
     'title': 'Stakeholder Engagement Advisor', 'tier': 3,
     'core_skills': ['Stakeholder management', 'Public consultation', 'Stakeholder communication',
                     'Relationship building', 'Report writing'],
     'supporting_skills': ['Event coordination', 'Issues management', 'Communications planning'],
     'missing_certifications': [],
     'terminology_gap': 'Governments, cities, utilities, energy companies and large projects hire these. '
                        'Postings also say "Engagement Advisor", "Public Engagement Specialist" or '
                        '"Community Relations Advisor".',
     'recommended_actions': ['Show consultations, town halls or partner work you led and what changed because of it',
                             'Optional: IAP2 Foundations in Public Participation',
                             'Write a one-page "what we heard" summary as a sample'],
     'max_score_without_cert': 100},

    {'id': 'government_relations_advisor', 'sector': 'public_sector',
     'title': 'Government Relations / Public Affairs Advisor', 'tier': 3,
     'core_skills': ['Government relations', 'Issues management', 'Stakeholder management', 'Briefing notes',
                     'Communications planning'],
     'supporting_skills': ['Media relations', 'Policy research', 'Advocacy'],
     'missing_certifications': [],
     'terminology_gap': '"Corporate Affairs" or "Public Affairs" roles in Nigeria are closest to this. '
                        'Associations, non-profits, energy companies and large employers hire for it.',
     'recommended_actions': ['Learn how bills and regulations are made in Alberta and federally',
                             'Show a briefing note or advocacy campaign you worked on',
                             'Follow Alberta Hansard and committee meetings on issues in your field'],
     'max_score_without_cert': 100},
]
