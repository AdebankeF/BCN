"""Simple per-key rate limits kept in Django's cache.

With the default in-memory cache each server process counts separately. That is
fine for one process; use a shared cache (Redis, database) if you run several.
"""
from django.core.cache import cache


def _key(name, ident):
    return f'throttle:{name}:{ident}'


def is_limited(name, ident, limit):
    return cache.get(_key(name, ident), 0) >= limit


def hit(name, ident, window_seconds):
    key = _key(name, ident)
    if cache.add(key, 1, window_seconds):
        return 1
    try:
        return cache.incr(key)
    except ValueError:  # expired between add and incr
        cache.add(key, 1, window_seconds)
        return 1


def reset(name, ident):
    cache.delete(_key(name, ident))


def client_ip(request):
    return request.META.get('REMOTE_ADDR', '')
