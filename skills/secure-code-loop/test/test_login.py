"""Security tests for the login module under test.

Run against the vulnerable module (must FAIL) and the fixed module (must PASS):
    LOGIN_MODULE=login_vulnerable python3 test_login.py
    LOGIN_MODULE=login_fixed python3 test_login.py

Demo data only. Each test uses its own username so lockout state never leaks
between tests. The test adapts to the module's interface: the vulnerable
module has no create_user and no lockout, and that absence itself fails
the tests that need those controls.
"""
import importlib
import os
import time

mod = importlib.import_module(os.environ.get("LOGIN_MODULE", "login_fixed"))

passed = []
failed = []


def check(name, condition):
    (passed if condition else failed).append(name)
    print(("PASS " if condition else "FAIL ") + name)


HAS_CREATE = hasattr(mod, "create_user")
HAS_LOCK = hasattr(mod, "LOCKED_UNTIL")

# Test users: the fixed module creates them; the vulnerable module only has
# the built-in demo user with password "password123".
if HAS_CREATE:
    mod.create_user("alice", "correct-horse")
    mod.create_user("bob", "correct-horse")
    mod.create_user("carol", "correct-horse")
    USER, PW = "alice", "correct-horse"
    LOCK_USER = "bob"
else:
    USER, PW = "demo", "password123"
    LOCK_USER = "demo"

# T-0: happy path — right password works.
check("T-0 right password returns welcome", mod.login(USER, PW) == "welcome")

# T-1: brute force — 5 failed attempts lock the account; the right password
# still fails while locked, and works again after the lock expires.
for _ in range(5):
    mod.login(LOCK_USER, "wrong")
check("T-1 locked after 5 failures, right password refused",
      mod.login(LOCK_USER, PW) == "invalid username or password")
if HAS_LOCK:
    mod.LOCKED_UNTIL[LOCK_USER] = time.time() - 1
    check("T-1 lock expires, right password works again",
          mod.login(LOCK_USER, PW) == "welcome")
else:
    check("T-1 lock expires, right password works again", False)

# T-2: enumeration — unknown user and wrong password give identical responses.
check("T-2 unknown user and wrong password give identical responses",
      mod.login("nobody", "whatever") == mod.login(USER, "wrong"))

# T-3: timing — the compare must be constant-time.
source = open(mod.__file__).read()
check("T-3 constant-time compare used", "compare_digest" in source)
check("T-3 no plain equality on password hashes", "hexdigest() ==" not in source)

# T-4: weak storage — salted slow hash, same password gives different hashes.
if HAS_CREATE:
    mod.create_user("dave", "same-password")
    mod.create_user("erin", "same-password")
    check("T-4 same password gives different stored hashes",
          mod.USERS["dave"] != mod.USERS["erin"])
else:
    check("T-4 same password gives different stored hashes", False)
check("T-4 slow salted hash used", "pbkdf2_hmac" in source)

print(f"\n{len(passed)} passed, {len(failed)} failed")
if failed:
    print("FAILED: " + ", ".join(failed))
    raise SystemExit(1)
