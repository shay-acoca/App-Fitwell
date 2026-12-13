from api.throttling import SharedScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from api.serializers import EmailTokenObtainPairSerializer


class EmailTokenObtainPairView(TokenObtainPairView):
    """
    Login view that uses email instead of username.
    Limited to the 'auth' rate (5 attempts per minute by default) per client IP.
    """
    serializer_class = EmailTokenObtainPairSerializer
    throttle_classes = [SharedScopedRateThrottle]
    throttle_scope = 'auth'


class ThrottledTokenRefreshView(TokenRefreshView):
    """Refresh endpoint with its own, looser rate ('token_refresh')."""
    throttle_classes = [SharedScopedRateThrottle]
    throttle_scope = 'token_refresh'
