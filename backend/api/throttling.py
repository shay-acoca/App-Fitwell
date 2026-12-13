"""
Rate-limit classes that count in the 'shared' cache.

The default cache is in-process memory, so with several gunicorn workers each
worker would keep its own counter and a "5 per minute" limit would really be
"5 per minute per worker". In production the 'shared' cache is the database
(see CACHES in config/settings.py), so every worker sees the same counters.
"""
from django.core.cache import caches
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, UserRateThrottle


class SharedAnonRateThrottle(AnonRateThrottle):
    cache = caches['shared']


class SharedUserRateThrottle(UserRateThrottle):
    cache = caches['shared']


class SharedScopedRateThrottle(ScopedRateThrottle):
    cache = caches['shared']
