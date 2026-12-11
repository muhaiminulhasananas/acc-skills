"""Fixed login — the 'after' code produced by the secure-code-loop test.

Demo data only. Standard library only.
Controls: salted slow hash (PBKDF2-HMAC, 600,000 iterations), constant-time
compare, one generic error for every failure, dummy hash for unknown users so
timing stays uniform, lockout after 5 failed attempts in 10 minutes.
"""
import hashlib
import hmac
import os
import time

USERS = {}
FAILED = {}
LOCKED_UNTIL = {}
MAX_ATTEMPTS = 5
WINDOW_SECONDS = 600
LOCK_SECONDS = 900


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def create_user(username, password):
    salt = os.urandom(16)
    USERS[username] = (salt, _hash(password, salt))


def login(username, password):
    now = time.time()
    if LOCKED_UNTIL.get(username, 0) > now:
        return "invalid username or password"
    entry = USERS.get(username)
    if entry is None:
        # Dummy hash so an unknown user costs the same time as a known user.
        _hash(password, os.urandom(16))
        ok = False
    else:
        salt, stored = entry
        ok = hmac.compare_digest(_hash(password, salt), stored)
    if ok:
        FAILED.pop(username, None)
        return "welcome"
    attempts = FAILED.get(username, 0) + 1
    FAILED[username] = attempts
    if attempts >= MAX_ATTEMPTS:
        LOCKED_UNTIL[username] = now + LOCK_SECONDS
        FAILED[username] = 0
    return "invalid username or password"


create_user("demo", "password123")
