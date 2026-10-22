from django.conf import settings

DEFAULT_DESCRIPTION = ('Free career tool from Black Catalyst Network. Upload your resume or list your skills to see the Canadian '
                       'roles you fit, your skill gaps and next steps. Built for Black professionals and skilled '
                       'newcomers in Canada.')


def site_meta(request):
    """Canonical and Open Graph URLs come from SITE_URL, never the request's Host header."""
    return {
        'site_url': settings.SITE_URL.rstrip('/'),
        'default_description': DEFAULT_DESCRIPTION,
        'default_og_title': 'BCN Career Assessment | Black Catalyst Network',
    }
