"""Homepage FAQ (AEO/SEO handover, 2026-10-24). The visible questions and the FAQPage schema are both built
from this list, so they always match word for word. No salaries, demand claims or promised outcomes, and no
community figure: the homepage carries none (Banks, 2026-10-22)."""
import json

from django.utils.safestring import mark_safe

LANDING_FAQ = [
    ('What is the BCN Career App, and who is it for?',
     'The BCN Career App is a free tool from Black Catalyst Network, a community of Black professionals across '
     'Canada. It is built by a newcomer, for newcomers: it shows Black professionals and skilled '
     'newcomers where their experience fits in Canada, instead of leaving them to guess which Canadian job '
     'titles match the work they already know how to do.'),
    ('How does it work?',
     'Upload your resume, or type in your skills. The app matches you to Canadian job titles with a score for '
     'each one, shows the skills you already have, the gaps for each role, and the certifications and next '
     'steps that would help. You can email yourself the report, join the community directory, and opt in to '
     'the Talent Pool.'),
    ('Do I need Canadian experience to use it?',
     'No. The app is built for people whose experience was gained outside Canada. It translates what you have '
     'done into Canadian job titles and the skills those roles ask for, so you can see where you already fit.'),
    ('What does "Canadian experience required" actually mean?',
     'Often it means knowing how things are done here, not a separate skill: different resume formats, interview '
     'expectations, and different names for the same work. The app helps with that translation, showing you '
     'the Canadian title for your experience and what to add next.'),
    ('Does it cost anything?',
     'No. The BCN Career App is free, and candidates never pay.'),
    ('Which employers hire people based in Canada?',
     'Our international employers page lists companies headquartered outside Canada that hire people based in '
     'Canada: remotely from Canada, in their Canadian offices, or by sponsoring a move abroad. Each listing '
     'says what to check before you apply, such as which countries it hires from, and the page shows when it was last '
     'checked.'),
    ('What are emerging careers?',
     'Newer and fast-growing careers in Canada, the US and worldwide, drawn from sources including LinkedIn, '
     'the World Economic Forum and the US Bureau of Labor Statistics, with the skills that transfer into them. '
     'The page also flags roles expected to shrink, so you can see both sides.'),
    ('Is there a free resume template?',
     'Yes. The BCN Free ATS Resume Template is a Canadian-format template that hiring software can read, with '
     'entry-level and senior versions and a short guide. No signup is needed.'),
    ('Is my resume private?',
     'Yes. Uploaded resumes get random filenames and are never served at a public web address. Resume files '
     'are deleted after six months without any activity on your account, and deleting your account removes '
     'your member data.'),
    ('Does BCN guarantee me a job or a referral?',
     'No. BCN never promises a job or an outcome. Talent Pool introductions only happen for a '
     'specific role and only with your specific yes for that role.'),
]


def faq_schema(faq=LANDING_FAQ):
    """FAQPage JSON-LD for a <script type="application/ld+json"> block."""
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq],
    }
    return safe_json(data)


def organization_schema(site_url):
    """Site-wide Organization + WebSite JSON-LD."""
    base = site_url.rstrip('/') + '/'
    data = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Organization', '@id': base + '#organization', 'name': 'Black Catalyst Network',
             'url': base, 'logo': base + 'static/images/og-image.png',
             'description': 'Free career tool from Black Catalyst Network. Upload your resume or list your skills '
                            'to see the Canadian roles you fit, your skill gaps and next steps. Built for Black '
                            'professionals and skilled newcomers in Canada.',
             'email': 'info@blackcatalystnetwork.ca',
             # BCN's profiles as Banks confirms them; never guess (Banks, 2026-10-24)
             'sameAs': ['https://blackcatalystnetwork.ca', 'https://www.linkedin.com/company/black-catalyst-network/', 'https://www.facebook.com/Blackcatalystnetwork', 'https://x.com/blackcatalystIn',
                        'https://www.instagram.com/blackcatalystnetwork', 'https://www.youtube.com/@BlackCatalystNetwork',
                        'https://www.youtube.com/channel/UC8gldfwmjSV3zVTc_AdBaRA']},
            {'@type': 'WebSite', '@id': base + '#website', 'url': base, 'name': 'BCN Career App',
             'publisher': {'@id': base + '#organization'}},
        ],
    }
    return safe_json(data)


def safe_json(data):
    # Escape <, > and & so nothing in the text can close the <script> tag
    text = json.dumps(data, ensure_ascii=False)
    return mark_safe(text.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026'))
