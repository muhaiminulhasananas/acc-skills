#!/usr/bin/env python3
"""Dry-run / pre-deploy verification for deploy-to-vercel.

Proves everything about a deploy folder that can be proved without
deploying: entry point, HTML validity, relative link/asset resolution,
absence of secrets in the folder, vercel.json validity, and the env-var
names the source needs. It deploys nothing, contacts no service, and
never prints an env-var value (only names, from .env.example or source).

Usage:
    python3 dry_run_check.py <deploy-folder> [--entry index.html]

Exit code 0 = every check passed. Exit code 1 = at least one FAIL.
Output is one line per check plus a summary line, so the preflight
phase can quote it verbatim in its return.
"""

import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

ENV_RE = re.compile(r"process\.env\.([A-Za-z_][A-Za-z0-9_]*)")
ENV_NAME_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=")


class TagBalanceParser(HTMLParser):
    """Records unclosed tags and mismatched end tags."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_ELEMENTS:
            self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in VOID_ELEMENTS:
            return
        if not self.stack:
            self.errors.append(
                "line %d: closing </%s> with nothing open"
                % (self.getpos()[0], tag)
            )
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        open_tags = [t for t, _ in self.stack]
        if tag in open_tags:
            while self.stack and self.stack[-1][0] != tag:
                dropped, pos = self.stack.pop()
                self.errors.append(
                    "line %d: <%s> never closed before </%s>"
                    % (pos[0], dropped, tag)
                )
            self.stack.pop()
        else:
            self.errors.append(
                "line %d: closing </%s> with no matching open tag"
                % (self.getpos()[0], tag)
            )


class RefParser(HTMLParser):
    """Collects href/src references from one HTML file."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.refs.append((tag, name, value, self.getpos()[0]))


def check_html_file(path):
    """Return (errors, refs) for one HTML file."""
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        return (["cannot read file: %s" % exc], [])
    balance = TagBalanceParser()
    try:
        balance.feed(text)
    except Exception as exc:  # HTMLParser is forgiving; this is a safety net
        balance.errors.append("parse exception: %s" % exc)
    for tag, pos in balance.stack:
        balance.errors.append(
            "line %d: <%s> never closed at end of file" % (pos[0], tag)
        )
    refs = RefParser()
    refs.feed(text)
    return (balance.errors, refs.refs)


def is_external(ref):
    parsed = urlparse(ref)
    if parsed.scheme in ("http", "https", "mailto", "tel", "data", "file"):
        return True
    return ref.startswith("#") or ref.startswith("//")


def main(argv):
    if len(argv) < 2:
        print("usage: dry_run_check.py <deploy-folder> [--entry index.html]")
        return 2
    folder = argv[1]
    entry = "index.html"
    if "--entry" in argv:
        entry = argv[argv.index("--entry") + 1]

    results = []  # (name, "PASS"/"FAIL", detail)

    # 1. Folder exists and is not empty.
    if not os.path.isdir(folder):
        results.append(("folder-exists", "FAIL", "%s is not a directory" % folder))
        return finish(results)
    entries = sorted(os.listdir(folder))
    if not entries:
        results.append(("folder-not-empty", "FAIL", "folder is empty"))
        return finish(results)
    results.append(
        ("folder-not-empty", "PASS", "%d entries" % len(entries))
    )

    # 2. Entry point exists at the folder root.
    entry_path = os.path.join(folder, entry)
    html_files = sorted(
        f for f in entries if f.lower().endswith((".html", ".htm"))
    )
    if os.path.isfile(entry_path):
        results.append(
            ("entry-point", "PASS", "%s exists at folder root" % entry)
        )
    else:
        detail = "%s missing at folder root" % entry
        if html_files:
            detail += "; HTML files present: %s (deploy serves /%s, not /)" % (
                ", ".join(html_files),
                html_files[0],
            )
        results.append(("entry-point", "FAIL", detail))

    # 3. HTML validity + 4. relative reference resolution.
    all_errors = []
    broken_refs = []
    absolute_local = []
    for name in html_files:
        path = os.path.join(folder, name)
        errors, refs = check_html_file(path)
        for err in errors:
            all_errors.append("%s: %s" % (name, err))
        for tag, attr, ref, line in refs:
            if is_external(ref):
                continue
            if ref.startswith("/") and not ref.startswith("//"):
                target = os.path.join(folder, unquote(ref.lstrip("/")))
                if not os.path.exists(target):
                    broken_refs.append(
                        "%s line %d: %s=\"%s\" -> missing /%s"
                        % (name, line, attr, ref, unquote(ref.lstrip("/")))
                    )
                continue
            if re.match(r"^[A-Za-z]:[\\/]", ref) or ref.startswith("file:"):
                absolute_local.append(
                    "%s line %d: %s=\"%s\" (absolute local path)"
                    % (name, line, attr, ref)
                )
                continue
            target = os.path.normpath(
                os.path.join(folder, unquote(urlparse(ref).path))
            )
            if not os.path.exists(target):
                broken_refs.append(
                    "%s line %d: %s=\"%s\" -> missing %s"
                    % (name, line, attr, ref, os.path.relpath(target, folder))
                )
    if all_errors:
        results.append(
            ("html-valid", "FAIL", "; ".join(all_errors[:5]))
        )
    else:
        results.append(
            ("html-valid", "PASS",
             "%d HTML file(s), 0 parse errors, 0 unclosed tags"
             % len(html_files))
        )
    if broken_refs:
        results.append(
            ("links-resolve", "FAIL", "; ".join(broken_refs[:5]))
        )
    else:
        results.append(
            ("links-resolve", "PASS",
             "every relative href/src resolves inside the deploy folder")
        )
    if absolute_local:
        results.append(
            ("no-absolute-local-paths", "FAIL", "; ".join(absolute_local[:5]))
        )
    else:
        results.append(
            ("no-absolute-local-paths", "PASS",
             "no drive-letter or file:// references")
        )

    # 5. No secrets ship in the deploy folder: a real .env file must
    #    never be deployed. .env.example (names only) is fine.
    secret_files = [
        f for f in entries
        if f == ".env" or f.startswith(".env.") and f != ".env.example"
    ]
    if secret_files:
        results.append(
            ("no-secrets-in-folder", "FAIL",
             "secret-bearing file(s) in deploy folder: %s "
             "(values are never printed; remove before deploy)"
             % ", ".join(secret_files))
        )
    else:
        results.append(
            ("no-secrets-in-folder", "PASS", "no .env file in deploy folder")
        )

    # 6. vercel.json, when present, must be valid JSON.
    vercel_json = os.path.join(folder, "vercel.json")
    if os.path.isfile(vercel_json):
        try:
            with open(vercel_json, "r", encoding="utf-8") as fh:
                config = json.load(fh)
            keys = sorted(config.keys()) if isinstance(config, dict) else []
            results.append(
                ("vercel-json", "PASS", "valid JSON, keys: %s" % ", ".join(keys))
            )
        except (OSError, ValueError) as exc:
            results.append(("vercel-json", "FAIL", "invalid JSON: %s" % exc))
    else:
        results.append(
            ("vercel-json", "PASS", "absent (Vercel defaults apply)")
        )

    # 7. Env-var names the source needs (names only, never values).
    needed = set()
    for root, _dirs, files in os.walk(folder):
        for name in files:
            if name.lower().endswith(
                (".html", ".htm", ".js", ".ts", ".jsx", ".tsx", ".json")
            ):
                path = os.path.join(root, name)
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                        needed.update(ENV_RE.findall(fh.read()))
                except OSError:
                    pass
    example = os.path.join(folder, ".env.example")
    if os.path.isfile(example):
        try:
            with open(example, "r", encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    match = ENV_NAME_RE.match(line)
                    if match and not line.lstrip().startswith("#"):
                        needed.add(match.group(1))
        except OSError:
            pass
    if needed:
        results.append(
            ("env-var-names", "PASS",
             "required names (values never shown): %s"
             % ", ".join(sorted(needed)))
        )
    else:
        results.append(
            ("env-var-names", "PASS", "no env vars referenced by the source")
        )

    return finish(results)


def finish(results):
    failed = [r for r in results if r[1] == "FAIL"]
    for name, status, detail in results:
        print("[%s] %s: %s" % (status, name, detail))
    print(
        "SUMMARY: %d/%d checks passed; %s"
        % (
            len(results) - len(failed),
            len(results),
            "ALL CHECKS PASSED" if not failed else "DRY-RUN FAILED",
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
