from django.utils.translation import gettext_lazy as _
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from api.serializers import EmailTokenObtainPairSerializer
from api.throttling import SharedScopedRateThrottle
from web import login_guard


class EmailTokenObtainPairView(TokenObtainPairView):
    """
    Login view that uses email instead of username.
    Limited to the 'auth' rate (5 attempts per minute by default) per client IP,
    and locked per account after repeated failures (web/login_guard.py), so that
    changing the X-Forwarded-For header does not give unlimited attempts.
    """
    serializer_class = EmailTokenObtainPairSerializer
    throttle_classes = [SharedScopedRateThrottle]
    throttle_scope = 'auth'

    def post(self, request, *args, **kwargs):
        email = request.data.get('email', '') if hasattr(request.data, 'get') else ''
        if login_guard.is_locked(request, email):
            return Response({'detail': _('Too many failed attempts. Try again in 15 minutes.')},
                            status=status.HTTP_429_TOO_MANY_REQUESTS)
        try:
            response = super().post(request, *args, **kwargs)
        except exceptions.APIException:
            # wrong password, unknown account or invalid payload
            login_guard.register_failure(request, email)
            raise
        login_guard.clear_failures(request, email)
        return response


class ThrottledTokenRefreshView(TokenRefreshView):
    """Refresh endpoint with its own, looser rate ('token_refresh')."""
    throttle_classes = [SharedScopedRateThrottle]
    throttle_scope = 'token_refresh'
