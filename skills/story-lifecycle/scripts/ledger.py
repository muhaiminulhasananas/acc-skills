#!/usr/bin/env python3
"""Helper for the .stories/ planning ledger (own implementation).

Commands (run from the repo root, or pass --root):
  ledger.py init                     create .stories/{epics,sprints}
  ledger.py allocate --epic SLUG --count N
                                     reserve N story IDs, print JSON
  ledger.py apply --input FILE.json  one all-or-nothing batch:
                                     {"create": {path: content},
                                      "update": {path: content}}
  ledger.py status                   JSON: stories, drift, recoveryPending
  ledger.py reconcile                rewrite derived epic/sprint tables
  ledger.py recover                  roll back an interrupted batch

Contract enforced here:
- Story files are the single source of status; epic/sprint tables are
  derived and regenerated inside the same batch as any change.
- Identifiers validated before path use; resolved paths confined to
  .stories/; symlinked ledger dirs/files refused.
- Writes hold an exclusive lock (.lock, pid/host/time); a second
  writer waits, then exits 3 writing nothing. Stale locks (dead pid,
  same host) are broken only under a second exclusive lock.
- Story IDs are reserved with exclusive-create markers (in the git
  common dir when available, so worktrees share allocation); apply
  refuses unallocated story IDs and create-collisions (exit 4).
- Batches stage files plus a journal under .txn/ before publishing;
  an interrupted batch is rolled back by the next write or recover.
- New stories start at todo; status moves one step forward only;
  Sprint is unassigned or an existing sprint; Points in {1,2,3,5,8}.
- Storage must support hardlinks (probed before writes); status
  stays read-only even where writes are refused.
Exit codes: 2 validation/usage, 3 lock timeout, 4 create collision.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import time

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
STORY_RE = re.compile(r"^([a-z0-9]+(?:-[a-z0-9]+)*)-([1-9][0-9]*)\.md$")
EPIC_RE = re.compile(r"^epics/([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
SPRINT_RE = re.compile(r"^sprints/sprint-([1-9][0-9]*)\.md$")
BACKUP_RE = re.compile(r"^backup-[0-9]+$")
STATUSES = ("todo", "in-progress", "review", "done")
POINTS = ("1", "2", "3", "5", "8")
DERIVED_MARKER = "<!-- Derived from story files"


class LedgerError(Exception):
    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


def stories_dir(root):
    return pathlib.Path(root) / ".stories"


def valid_rel(rel):
    rel = str(rel).replace("\\", "/")
    return bool(EPIC_RE.match(rel) or SPRINT_RE.match(rel) or STORY_RE.match(rel))


def resolve_rel(base, rel):
    rel = str(rel).replace("\\", "/")
    if not valid_rel(rel):
        raise LedgerError(f"invalid ledger path: {rel!r}")
    target = (base / rel).resolve()
    if base.resolve() not in target.parents:
        raise LedgerError(f"path escapes .stories/: {rel!r}")
    return rel, base / rel


def assert_no_symlinks(base):
    for path in [base, base / "epics", base / "sprints",
                 base / ".txn", base / ".ids"]:
        if path.is_symlink():
            raise LedgerError(f"refusing symlinked ledger directory: {path}")


def read_regular(path):
    if path.is_symlink() or not path.is_file():
        raise LedgerError(f"not a regular file: {path}")
    return path.read_text(encoding="utf-8")


def probe_hardlinks(base):
    """Refuse writes where hardlinks are unsupported (FAT32/exFAT)."""
    anchor = base
    while not anchor.exists():
        if anchor.parent == anchor:
            raise LedgerError("no existing ancestor for .stories/")
        anchor = anchor.parent
    probe = anchor / f".ledger-probe-{os.getpid()}"
    link = anchor / f".ledger-probe-link-{os.getpid()}"
    try:
        probe.write_text("probe", encoding="utf-8")
        os.link(probe, link)
    except OSError as exc:
        raise LedgerError(
            f"storage does not support hardlinks ({exc}); writes refused, "
            "status remains available read-only")
    finally:
        for path in (link, probe):
            try:
                path.unlink()
            except OSError:
                pass


def pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def read_lock(base):
    try:
        return json.loads((base / ".lock").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def is_stale(holder):
    return bool(holder) and holder.get("host") == socket.gethostname() \
        and not pid_alive(int(holder.get("pid", -1)))


def acquire_lock(base, wait_ms=5000):
    lock = base / ".lock"
    deadline = time.time() + wait_ms / 1000.0
    while True:
        try:
            fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            holder = read_lock(base)
            if is_stale(holder):
                break_stale_lock(base)
                continue
            if time.time() >= deadline:
                extra = ("; .lock.break is held (delete it only if no ledger "
                         "command is running)") if (base / ".lock.break").exists() else ""
                raise LedgerError(f"ledger lock held by {holder}{extra}", code=3)
            time.sleep(0.05)
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"pid": os.getpid(), "host": socket.gethostname(),
                       "at": datetime.datetime.now(datetime.timezone.utc)
                       .strftime("%Y-%m-%dT%H:%M:%SZ")}, handle)
        return lock


def break_stale_lock(base):
    brk = base / ".lock.break"
    try:
        fd = os.open(brk, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        os.close(fd)
    except FileExistsError:
        return  # another process is breaking it; caller retries/waits
    try:
        holder = read_lock(base)  # re-read under the break lock
        if is_stale(holder):
            (base / ".lock").unlink(missing_ok=True)
    finally:
        brk.unlink(missing_ok=True)


class locked:
    def __init__(self, base, wait_ms=5000):
        self.base, self.wait_ms, self.lock = base, wait_ms, None

    def __enter__(self):
        assert_no_symlinks(self.base)
        probe_hardlinks(self.base)
        self.lock = acquire_lock(self.base, self.wait_ms)
        return self

    def __exit__(self, *exc):
        if self.lock is not None:
            holder = read_lock(self.base)
            if holder and holder.get("pid") == os.getpid():
                self.lock.unlink(missing_ok=True)
        return False


def registry_dir(root, base):
    """ID markers live in the git common dir so worktrees share them."""
    try:
        common = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-common-dir"],
            capture_output=True, text=True, timeout=10, check=True).stdout.strip()
        reg = (pathlib.Path(root) / common / "story-ledger-ids").resolve()
    except (OSError, subprocess.SubprocessError):
        reg = base / ".ids"
    reg.mkdir(parents=True, exist_ok=True)
    return reg


def field(text, name):
    match = re.search(rf"^\*\*{name}:\*\*[ \t]*(.+)$", text, re.M)
    return match.group(1).strip() if match else None


def parse_story(rel, text):
    epic, number = STORY_RE.match(rel).groups()
    title = re.search(r"^#\s+(?:Story:\s*)?(.+)$", text, re.M)
    return {
        "id": f"{epic}-{number}", "epic": epic,
        "title": title.group(1).strip() if title else f"{epic}-{number}",
        "sprint": field(text, "Sprint"), "status": field(text, "Status"),
        "points": field(text, "Points"), "path": rel,
    }


def list_rel(base, sub, pattern, pending):
    found = set()
    directory = base / sub if sub else base
    if directory.is_dir():
        for path in directory.iterdir():
            rel = f"{sub}/{path.name}" if sub else path.name
            if pattern.match(rel):
                found.add(rel)
    found.update(rel for rel in pending if pattern.match(rel))
    return sorted(found)


def replace_table(text, header, rows):
    index = text.find(DERIVED_MARKER)
    if index < 0:
        return text
    newline = text.find("\n", index)
    start = newline + 1 if newline >= 0 else len(text)
    lines = text[start:].splitlines(keepends=True)
    consumed = 0
    for line in lines:
        stripped = line.strip()
        if stripped == "" or stripped.startswith("|") or \
                stripped.startswith("## Total Points:"):
            consumed += len(line)
            if stripped.startswith("## Total Points:"):
                break
        else:
            break
    table = header + "\n" + "".join(row + "\n" for row in rows)
    return text[:start] + table + text[start + consumed:]


def project(base, pending=None):
    """Stories from files (pending overrides) + derived table rewrites."""
    pending = pending or {}

    def read(rel):
        if rel in pending:
            return pending[rel]
        return read_regular(base / rel)

    stories = [parse_story(rel, read(rel))
               for rel in list_rel(base, "", STORY_RE, pending)]
    derived = {}
    cell = lambda title: title.replace("\\", "\\\\").replace("|", "\\|")
    for rel in list_rel(base, "epics", EPIC_RE, pending):
        slug = EPIC_RE.match(rel).group(1)
        rows = [f"| {s['id']} | {cell(s['title'])} | {s['status']} |"
                for s in stories if s["epic"] == slug]
        new = replace_table(read(rel), "| ID | Title | Status |\n| --- | --- | --- |", rows)
        if new != read(rel):
            derived[rel] = new
    for rel in list_rel(base, "sprints", SPRINT_RE, pending):
        number = SPRINT_RE.match(rel).group(1)
        members = [s for s in stories if s["sprint"] == number]
        rows = [f"| {s['id']} | {cell(s['title'])} | {s['points']} | {s['status']} |"
                for s in members]
        total = sum(int(s["points"]) for s in members
                    if s["points"] in POINTS)
        new = replace_table(read(rel),
                            "| ID | Title | Points | Status |\n| --- | --- | --- | --- |",
                            rows)
        if DERIVED_MARKER in new:
            new = new.rstrip("\n") + f"\n\n## Total Points: {total}\n"
        if new != read(rel):
            derived[rel] = new
    return stories, derived


def recover_locked(base):
    txn = base / ".txn"
    journal = txn / "journal.json"
    if not journal.exists():
        return False
    entries = json.loads(read_regular(journal))["entries"]
    for entry in reversed(entries):
        _, target = resolve_rel(base, entry["path"])
        backup = txn / entry["backup"] if entry.get("backup") else None
        if backup is not None:
            if not BACKUP_RE.match(backup.name) or backup.is_symlink() \
                    or not backup.is_file():
                raise LedgerError(f"unsafe recovery backup: {backup}")
            os.replace(backup, target)
        else:
            target.unlink(missing_ok=True)
    for path in sorted(txn.iterdir(), reverse=True):
        path.unlink(missing_ok=True)
    txn.rmdir()
    return True


def publish(base, changes, create_keys):
    """Stage + journal + move into place; crash leaves a recoverable txn."""
    txn = base / ".txn"
    if txn.exists():
        recover_locked(base)
    txn.mkdir()
    entries = []
    for index, (rel, content) in enumerate(sorted(changes.items())):
        _, target = resolve_rel(base, rel)
        backup_name = None
        if target.exists():
            backup_name = f"backup-{index}"
            (txn / backup_name).write_text(read_regular(target), encoding="utf-8")
        staged = txn / f"new-{index}"
        staged.write_text(content, encoding="utf-8")
        entries.append({"path": rel, "backup": backup_name,
                        "staged": staged.name, "create": rel in create_keys})
    (txn / "journal.json").write_text(json.dumps({"entries": entries}),
                                      encoding="utf-8")
    crash_after = int(os.environ.get("STORY_LEDGER_CRASH_AFTER", "-1"))
    for index, entry in enumerate(entries):
        if index == crash_after:
            os._exit(70)  # test-only fault injection
        _, target = resolve_rel(base, entry["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(txn / entry["staged"], target)
    for path in sorted(txn.iterdir(), reverse=True):
        path.unlink(missing_ok=True)
    txn.rmdir()


def validate_story(base, rel, text, allocated, existing_status=None):
    story = parse_story(rel, text)
    if story["id"] not in allocated and existing_status is None:
        raise LedgerError(f"story ID was not allocated: {story['id']}")
    if story["status"] not in STATUSES:
        raise LedgerError(f"{rel}: invalid status {story['status']!r}")
    if existing_status is None and story["status"] != "todo":
        raise LedgerError(f"{rel}: new stories must start at todo")
    if existing_status is not None:
        step = STATUSES.index(story["status"]) - STATUSES.index(existing_status)
        if step not in (0, 1):
            raise LedgerError(
                f"{rel}: status must move one step forward "
                f"({existing_status} -> {story['status']})")
    if story["points"] not in POINTS:
        raise LedgerError(f"{rel}: Points must be one of {POINTS}")
    sprint = story["sprint"]
    if sprint != "unassigned" and not (
            sprint and sprint.isdigit()
            and (base / "sprints" / f"sprint-{sprint}.md").is_file()):
        raise LedgerError(f"{rel}: Sprint must be unassigned or an existing sprint")
    return story


def cmd_init(root, wait_ms):
    base = stories_dir(root)
    with locked(base, wait_ms) if base.exists() else _init_unlocked(base):
        pass
    print(json.dumps({"initialized": str(base)}))
    return 0


class _init_unlocked:
    def __init__(self, base):
        self.base = base

    def __enter__(self):
        probe_hardlinks(self.base)
        (self.base / "epics").mkdir(parents=True, exist_ok=True)
        (self.base / "sprints").mkdir(parents=True, exist_ok=True)
        (self.base / ".ids").mkdir(exist_ok=True)
        assert_no_symlinks(self.base)
        gitignore = self.base / ".gitignore"
        if not gitignore.exists():
            gitignore.write_text(".lock\n.lock.break\n.txn/\n.ids/\n",
                                 encoding="utf-8")
        return self

    def __exit__(self, *exc):
        return False


def require_base(root):
    base = stories_dir(root)
    if not base.is_dir():
        raise LedgerError("Run `story-lifecycle create-epic` first to "
                          "initialise the .stories/ layout.")
    return base


def cmd_allocate(root, epic, count, wait_ms):
    if not SLUG_RE.match(epic) or len(epic) > 64:
        raise LedgerError(f"invalid epic slug: {epic!r}")
    if count < 1 or count > 50:
        raise LedgerError("--count must be 1..50")
    base = require_base(root)
    with locked(base, wait_ms):
        recover_locked(base)
        reg = registry_dir(root, base)
        highest = 0
        for path in list(base.glob(f"{epic}-*.md")) + list(reg.glob(f"{epic}-*")):
            match = re.search(r"-(\d+)(\.md)?$", path.name)
            if match:
                highest = max(highest, int(match.group(1)))
        allocated, number = [], highest
        while len(allocated) < count:
            number += 1
            try:
                fd = os.open(reg / f"{epic}-{number}",
                             os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
                os.close(fd)
            except FileExistsError:
                continue
            allocated.append(f"{epic}-{number}")
    print(json.dumps({"ids": allocated}))
    return 0


def cmd_apply(root, input_path, wait_ms):
    base = require_base(root)
    payload = json.loads(pathlib.Path(input_path).read_text(encoding="utf-8"))
    create = {str(k).replace("\\", "/"): v
              for k, v in (payload.get("create") or {}).items()}
    update = {str(k).replace("\\", "/"): v
              for k, v in (payload.get("update") or {}).items()}
    if set(create) & set(update):
        raise LedgerError("a batch may not name the same file twice")
    with locked(base, wait_ms):
        recover_locked(base)
        reg = registry_dir(root, base)
        allocated = {p.name for p in reg.iterdir()}
        for rel, content in create.items():
            resolve_rel(base, rel)
            if (base / rel).exists() or (base / rel).is_symlink():
                raise LedgerError(f"refusing to create existing file: {rel}", code=4)
            if STORY_RE.match(rel):
                validate_story(base, rel, content, allocated)
        for rel, content in update.items():
            resolve_rel(base, rel)
            if STORY_RE.match(rel):
                current = parse_story(rel, read_regular(base / rel))
                validate_story(base, rel, content, allocated,
                               existing_status=current["status"])
        pending = {**create, **update}
        _, derived = project(base, pending)
        changes = {**pending, **derived}
        publish(base, changes, set(create))
    print(json.dumps({"applied": sorted(changes)}))
    return 0


def cmd_status(root):
    base = stories_dir(root)
    if not base.is_dir():
        print(json.dumps({"error": ".stories/ missing; run init first"}))
        return 2
    holder = read_lock(base)
    pending = (base / ".txn").exists() and (holder is None or is_stale(holder))
    if pending:
        print(json.dumps({"stories": [], "drift": [], "recoveryPending": True}))
        return 0
    stories, derived = project(base)
    problems = []
    for story in stories:
        if story["status"] not in STATUSES:
            problems.append(f"{story['path']}: invalid status {story['status']!r}")
        if story["points"] not in POINTS:
            problems.append(f"{story['path']}: invalid points {story['points']!r}")
    print(json.dumps({"stories": stories, "drift": sorted(derived),
                      "problems": problems, "recoveryPending": False}, indent=2))
    return 0


def cmd_reconcile(root, wait_ms):
    base = require_base(root)
    with locked(base, wait_ms):
        recover_locked(base)
        _, derived = project(base)
        if derived:
            publish(base, derived, set())
    print(json.dumps({"reconciled": sorted(derived)}))
    return 0


def cmd_recover(root, wait_ms):
    base = require_base(root)
    with locked(base, wait_ms):
        rolled_back = recover_locked(base)
    print(json.dumps({"recovered": rolled_back}))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--wait-ms", type=int, default=5000)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    alloc = sub.add_parser("allocate")
    alloc.add_argument("--epic", required=True)
    alloc.add_argument("--count", type=int, required=True)
    apply_cmd = sub.add_parser("apply")
    apply_cmd.add_argument("--input", required=True)
    sub.add_parser("status")
    sub.add_parser("reconcile")
    sub.add_parser("recover")
    args = parser.parse_args()
    try:
        if args.command == "init":
            return cmd_init(args.root, args.wait_ms)
        if args.command == "allocate":
            return cmd_allocate(args.root, args.epic, args.count, args.wait_ms)
        if args.command == "apply":
            return cmd_apply(args.root, args.input, args.wait_ms)
        if args.command == "status":
            return cmd_status(args.root)
        if args.command == "reconcile":
            return cmd_reconcile(args.root, args.wait_ms)
        return cmd_recover(args.root, args.wait_ms)
    except LedgerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.code


if __name__ == "__main__":
    raise SystemExit(main())
