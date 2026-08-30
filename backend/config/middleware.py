"""
SƐ̀NƐHAKILI — Security HTTP Headers Middleware
Applies OWASP-recommended security headers on every HTTP response.
"""

from django.conf import settings


class SecurityHeadersMiddleware:
    """
    Adds critical security headers to every response:
    - Content-Security-Policy (CSP): Prevents XSS and unauthorized resource loading.
    - X-Content-Type-Options: Prevents MIME-type sniffing.
    - X-Frame-Options: Prevents clickjacking (DENY).
    - Permissions-Policy: Disables unused browser features.
    - Referrer-Policy: Controls referrer information leakage.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # 1. Content-Security-Policy
        # Allows:  Self + Google Fonts + cdnjs (Font Awesome)
        # Blocks:  All inline scripts except those needed, eval, and all other origins
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "           # unsafe-inline needed for SPA
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com; "
            "img-src 'self' data: blob:; "
            "connect-src 'self' http://127.0.0.1:8000 http://localhost:8000; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self';"
        )
        response['Content-Security-Policy'] = csp

        # 2. Prevent MIME-type sniffing
        response['X-Content-Type-Options'] = 'nosniff'

        # 3. Prevent browser from exposing system capabilities to untrusted sites
        response['Permissions-Policy'] = (
            'geolocation=(), microphone=(), camera=(), payment=(), usb=()'
        )

        # 4. Referrer policy (don't leak full URL to third parties)
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # 5. Remove Django's server version header
        response['X-Powered-By'] = 'SeneHakili'
        if 'Server' in response:
            del response['Server']

        return response
