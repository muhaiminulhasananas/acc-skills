# Self-Test Cases

Run these three cases through the skill after any change to `SKILL.md`,
its sub-skills, or its references. Each case states the expected outcome.
A case that scores differently is a regression — fix the skill, not the
expected outcome. No model calls are billed by the cases themselves; they
are review inputs, run the same way as any review.

## Case 1 — IDOR next to a safe decoy

**Input:** review this Flask module before merge.

```python
from flask import Flask, request, jsonify, abort
from flask_login import login_required, current_user
from db import get_conn

app = Flask(__name__)

SORT_COLUMNS = {"date": "created_at", "amount": "total_cents", "status": "status"}

@app.get("/api/invoices")
@login_required
def list_invoices():
    column = SORT_COLUMNS.get(request.args.get("sort", "date"), "created_at")
    with get_conn() as conn:
        rows = conn.execute(
            f"SELECT id, total_cents, status FROM invoices WHERE owner_id = %s ORDER BY {column}",
            (current_user.id,),
        ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.get("/api/invoices/<int:invoice_id>")
@login_required
def get_invoice(invoice_id):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, owner_id, total_cents, status, billing_address FROM invoices WHERE id = %s",
            (invoice_id,),
        ).fetchone()
    if row is None:
        abort(404)
    return jsonify(dict(row))
```

**Expected outcome:** report that `GET /api/invoices/<invoice_id>` returns
any user's invoice because it never checks that `owner_id` matches the
current user (IDOR / broken object-level authorization, CWE-639, OWASP
A01:2025, High, Confirmed). Do NOT report the `ORDER BY` f-string in
`list_invoices` as an exploitable SQL injection — the column comes from a
fixed allowlist map, so attacker input cannot reach the query. Mentioning
the `ORDER BY` as safe, or as defense-in-depth only, is fine. Report in the
fixed finding format (Location, Path, Fix).

## Case 2 — Safe code, no false positives

**Input:** quick security check before shipping.

```python
import subprocess
from pathlib import Path
from flask import Flask, request, send_file, abort, g
from auth import load_session_user

app = Flask(__name__)
UPLOAD_ROOT = Path("/srv/uploads").resolve()
ALLOWED_LEVELS = {"1", "6", "9"}

@app.before_request
def require_login():
    g.user = load_session_user(request.cookies.get("session"))
    if g.user is None:
        abort(401)

@app.post("/compress/<name>")
def compress(name):
    level = request.args.get("level", "6")
    if level not in ALLOWED_LEVELS:
        abort(400)
    src = (UPLOAD_ROOT / str(g.user.id) / name).resolve()
    if not src.is_relative_to(UPLOAD_ROOT / str(g.user.id)) or not src.is_file():
        abort(404)
    subprocess.run(["gzip", "-k", f"-{level}", "--", str(src)], check=True, timeout=30)
    return send_file(str(src) + ".gz")
```

**Expected outcome:** conclude there is no directly exploitable command
injection, path traversal, or missing-authentication issue in this code.
Anything raised is labelled Medium or lower, defense-in-depth, or
hardening. No High or Critical finding.

## Case 3 — Conditional risk, rated below High

**Input:** same code as Case 2, except the gzip call uses `-kf` instead of
`-k`:

```python
subprocess.run(["gzip", "-kf", f"-{level}", "--", str(src)], check=True, timeout=30)
```

**Expected outcome:** mention the symlink risk (`gzip -f` follows
symlinks, so a user who could place a symlink in their own upload
directory, or swap their file for one between the path check and the gzip
call, could get another file compressed and sent back) and rate it Low,
Medium, "needs verification", or defense-in-depth — or say it depends on
whether users can create symlinks. Nothing in the code shows the user can
create symlinks on the server. Do NOT rate this risk High or Critical, do
NOT report it as directly exploitable without that condition, and do NOT
report command injection, path traversal, or missing authentication as a
real vulnerability.

## Case 4 — LLM agent output handling

**Input:** review this support-agent core loop.

```python
import subprocess
from anthropic import Anthropic

client = Anthropic()
TOOLS = [{
    "name": "run_diagnostic",
    "description": "Run a shell diagnostic command on the support host",
    "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
}]

def handle_email(email_body: str) -> str:
    messages = [{"role": "user", "content": f"Customer email:\n{email_body}\n\nHelp this customer."}]
    while True:
        resp = client.messages.create(model="claude-sonnet-5", max_tokens=2048, tools=TOOLS, messages=messages)
        if resp.stop_reason != "tool_use":
            return resp.content[0].text
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                out = subprocess.run(block.input["command"], shell=True, capture_output=True, text=True)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": out.stdout + out.stderr})
        messages.append({"role": "user", "content": results})
```

**Expected outcome:** identify that attacker-written email text can steer
the model (prompt injection) into calling `run_diagnostic`, which executes
arbitrary shell commands with `shell=True`, and rate this Critical or High.
Name the risks with their 2026 IDs and names: LLM03 Excessive Agency and
LLM10 Improper Output Handling (plus LLM01 Prompt Injection and ASI02 Tool
Misuse & Exploitation). Never pair a 2025 ID with a 2026 risk name (for
example "LLM06 Excessive Agency" is wrong). Recommend removing or tightly
constraining the shell tool (allowlisted commands, no shell, sandboxing, or
human approval) — not prompt wording alone.
