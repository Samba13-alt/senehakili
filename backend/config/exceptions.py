"""
SƐ̀NƐHAKILI — Custom Exception Handler
Returns safe error responses that never leak internal stack traces or server details.
"""

import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('django.security')


def senehakili_exception_handler(exc, context):
    """
    Custom DRF exception handler.
    - Sanitizes error responses to avoid leaking internal info.
    - Logs unexpected server errors (500) with full context for audit.
    """
    response = exception_handler(exc, context)

    if response is not None:
        # Wrap error in a standard envelope
        response.data = {
            'success': False,
            'error': response.data,
            'status_code': response.status_code,
        }
        return response

    # Unhandled exception (500) — log but return safe generic message
    logger.error(
        f"SƐ̀NƐHAKILI UNHANDLED EXCEPTION | "
        f"View: {context.get('view', 'Unknown')} | "
        f"Error: {exc}",
        exc_info=True
    )

    return Response(
        {
            'success': False,
            'error': 'Une erreur interne est survenue. Veuillez réessayer ou contacter le support.',
            'status_code': 500,
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
