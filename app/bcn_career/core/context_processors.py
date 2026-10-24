from django.conf import settings

from .faq import organization_schema

DEFAULT_DESCRIPTION = ('Free career tool from Black Catalyst Network. Upload your resume or list your skills to see the Canadian '
                       'roles you fit, your skill gaps and next steps. Built for Black professionals and skilled '
                       'newcomers in Canada.')


# Pages on the main website (AdebankeF/BCN-website: src/site.config.ts), shown in the app footer.
WEBSITE_PAGES = [
    ('/our-story/', 'Our Story'),
    ('/programs/', 'Programs & Pricing'),
    ('/employers/', 'For Employers'),
    ('/resources/', 'Resources'),
    ('/contact/', 'Contact'),
]


# The header's "Explore careers" link stays highlighted on its tabs (core.views.EXPLORE_TABS).
EXPLORE_PAGES = ['emerging', 'hiring_from_canada', 'resume_template']


def website_links():
    base = settings.WEBSITE_URL.rstrip('/')
    if not settings.NEW_WEBSITE_LIVE:
        return [(base + '/', 'blackcatalystnetwork.ca')]
    return [(base + path, label) for path, label in WEBSITE_PAGES]


def site_meta(request):
    """Canonical and Open Graph URLs come from SITE_URL, never the request's Host header."""
    return {
        'site_url': settings.SITE_URL.rstrip('/'),
        'default_description': DEFAULT_DESCRIPTION,
        'default_og_title': 'BCN Career Assessment | Black Catalyst Network',
        'website_links': website_links(),
        'explore_pages': EXPLORE_PAGES,
        'organization_schema': organization_schema(settings.SITE_URL),
    }
