"""
Brute-force protection for the web login form.

Failed attempts are counted per (client IP, email) pair in the cache. After
settings.LOGIN_MAX_FAILURES failures the pair is locked for
settings.LOGIN_LOCKOUT_SECONDS. A successful login clears the counter.
Counting per pair (not per IP alone) avoids locking a whole office or
mobile network because of one person.
"""
import hashlib

from django.conf import settings
from django.core.cache import caches

from api.signals import get_client_ip


def _cache():
    return caches['shared']


def _key(request, email):
    ident = f"{get_client_ip(request) or 'unknown'}|{(email or '').strip().lower()}"
    return "login-fail:" + hashlib.sha256(ident.encode()).hexdigest()


def is_locked(request, email):
    return _cache().get(_key(request, email), 0) >= settings.LOGIN_MAX_FAILURES


def register_failure(request, email):
    key = _key(request, email)
    try:
        _cache().incr(key)
    except ValueError:
        _cache().set(key, 1, settings.LOGIN_LOCKOUT_SECONDS)


def clear_failures(request, email):
    _cache().delete(_key(request, email))
