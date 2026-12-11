"""Deliberately vulnerable login — the 'before' code for the secure-code-loop test.

Demo data only. This file exists to prove the loop catches real holes:
it must FAIL the security tests in test_login.py.
"""
import hashlib

USERS = {"demo": hashlib.sha256(b"password123").hexdigest()}


def login(username, password):
    if username not in USERS:
        return "user not found"
    if hashlib.sha256(password.encode()).hexdigest() == USERS[username]:
        return "welcome"
    return "wrong password"
