from django.utils.cache import patch_cache_control

# The app never needs the camera, microphone, location, payments or USB,
# so browsers are told to block them on every page.
PERMISSIONS_POLICY = 'camera=(), microphone=(), geolocation=(), payment=(), usb=()'

# Content-Security-Policy (security review, 2026-10-26): browsers run only scripts, styles and fonts
# served by this site. If a bug ever let someone slip a <script> or an onclick into a page, the browser
# would refuse to run it. So: no inline <script>, <style>, style="" or on...="" in templates (put them in
# static/js or static/css; core/test_csp.py checks every template), and no outside scripts or fonts.
CONTENT_SECURITY_POLICY = '; '.join([
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


class PermissionsPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('Permissions-Policy', PERMISSIONS_POLICY)
        response.setdefault('Content-Security-Policy', CONTENT_SECURITY_POLICY)
        return response


class NoStoreForMembersMiddleware:
    """Pages shown to a signed-in member are never kept by the browser, so pressing Back after
    signing out (on a shared or library computer) can't bring a member's page back (break test, 2026-11-28)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated and not response.has_header('Cache-Control'):
            patch_cache_control(response, no_store=True, private=True)
        return response
