"""Pure helpers (no ROS imports) so they can be unit-tested with plain pytest."""
import math


def yaw_to_quaternion(yaw_deg):
    """Return (x, y, z, w) for a rotation of ``yaw_deg`` degrees about +Z."""
    half = math.radians(yaw_deg) / 2.0
    return 0.0, 0.0, math.sin(half), math.cos(half)


def spoken_name(param_name):
    """Map a parameter key to the phrase a person says: 'living_room' -> 'living room'."""
    return param_name.replace('_', ' ')


def match_location(text, location_names):
    """Return the location whose spoken name occurs in ``text``, or None.

    Longest names are tried first so 'living room' wins over a shorter
    name that happens to be a substring of it.
    """
    text = f' {text.lower()} '
    for name in sorted(location_names, key=len, reverse=True):
        if f' {spoken_name(name)} ' in text:
            return name
    return None


def contains_any(text, words):
    """Return True if any whole word of ``words`` occurs in ``text``."""
    tokens = set(text.lower().split())
    return any(w in tokens for w in words)
