"""
Brute-force protection for the web login form and the JWT login endpoint.

Two counters live in the shared cache, both for settings.LOGIN_LOCKOUT_SECONDS:
- per (client IP, email) pair: locked after settings.LOGIN_MAX_FAILURES failures.
  Counting per pair (not per IP alone) avoids locking a whole office or mobile
  network because of one person.
- per account (email only): locked after settings.LOGIN_MAX_FAILURES_PER_ACCOUNT
  failures, whatever the IP. The client IP comes from X-Forwarded-For, which a
  client can set itself, so the pair counter alone could be bypassed by sending
  a different header on every attempt. The account limit is higher so that
  someone else's typos cannot lock a user out easily.
A successful login clears both counters.
"""
import hashlib

from django.conf import settings
from django.core.cache import caches

from api.signals import get_client_ip


def _cache():
    return caches['shared']


def _email(email):
    return (email or '').strip().lower()


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _pair_key(request, email):
    return "login-fail:" + _hash(f"{get_client_ip(request) or 'unknown'}|{_email(email)}")


def _account_key(email):
    return "login-fail-account:" + _hash(_email(email))


def _count(key):
    return _cache().get(key, 0)


def is_locked(request, email):
    if _count(_pair_key(request, email)) >= settings.LOGIN_MAX_FAILURES:
        return True
    return bool(_email(email)) and _count(_account_key(email)) >= settings.LOGIN_MAX_FAILURES_PER_ACCOUNT


def _incr(key):
    try:
        _cache().incr(key)
    except ValueError:
        _cache().set(key, 1, settings.LOGIN_LOCKOUT_SECONDS)


def register_failure(request, email):
    _incr(_pair_key(request, email))
    if _email(email):
        _incr(_account_key(email))


def clear_failures(request, email):
    _cache().delete(_pair_key(request, email))
    _cache().delete(_account_key(email))
