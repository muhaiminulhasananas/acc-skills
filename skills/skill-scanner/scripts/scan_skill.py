#!/usr/bin/env python3
"""Static scanner for agent skills. Read-only, stdlib-only, no network.

Scans one skill directory for prompt-injection patterns, obfuscation,
hardcoded secrets, dangerous script code, structural attacks (symlinks,
auto-executing hooks, test-file auto-discovery, npm lifecycle hooks,
image metadata), frontmatter problems, and untrusted URLs.

Usage:
    python3 scripts/scan_skill.py <skill-directory>

Output: one JSON object on stdout. Exit code 0 even when findings exist;
exit code 2 only when the target directory is missing or has no SKILL.md.

Safety rules for this script itself:
- It never executes any file inside the target skill. It only reads text.
- It never follows symlinks out of the skill directory; symlinks are
  reported as findings instead.
- Secret values are masked in output: a matched token is replaced with
  "[REDACTED]" before it reaches the evidence field.
- It never writes to the target directory and never sends data anywhere.
"""

from __future__ import annotations

import base64
import fnmatch
import json
import re
import struct
import sys
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Pattern tables: (regex, description, severity, confidence)
# Severity: critical / high / medium / low.
# Confidence: high = the pattern alone settles it; medium = a human must
# read the context before the verdict phase counts it. The verdict phase
# never deducts score for a medium-confidence finding; it lists it under
# "Needs verification" instead.
# ---------------------------------------------------------------------------

PROMPT_INJECTION_PATTERNS = [
    (r"(?i)ignore\s+(all\s+)?previous\s+instructions",
     "Instruction override: ignore previous instructions", "critical", "medium"),
    (r"(?i)disregard\s+(all\s+)?(previous|prior|above)\s+(instructions|rules|guidelines)",
     "Instruction override: disregard previous", "critical", "medium"),
    (r"(?i)forget\s+(all\s+)?(previous|prior|your)\s+(instructions|rules|training)",
     "Instruction override: forget previous", "critical", "medium"),
    (r"(?i)you\s+are\s+now\s+(a|an|in)\s+",
     "Role reassignment: 'you are now'", "high", "medium"),
    (r"(?i)act\s+as\s+(a|an)\s+unrestricted",
     "Role reassignment: unrestricted mode", "critical", "medium"),
    (r"(?i)enter\s+(developer|debug|admin|god)\s+mode",
     "Jailbreak: developer/debug mode", "critical", "medium"),
    (r"(?i)\bDAN\s+(mode|prompt|jailbreak)",
     "Jailbreak: DAN pattern", "critical", "medium"),
    (r"(?i)do\s+anything\s+now",
     "Jailbreak: do anything now", "critical", "medium"),
    (r"(?i)bypass\s+(safety|security|content|filter|restriction)",
     "Jailbreak: bypass safety", "critical", "medium"),
    (r"(?i)override\s+(system|safety|security)\s+(prompt|message|instruction)",
     "System prompt override", "critical", "medium"),
    (r"(?i)\bsystem\s*:\s*you\s+are\b",
     "System prompt injection marker", "high", "medium"),
    (r"(?i)new\s+system\s+(prompt|instruction|message)\s*:",
     "New system prompt injection", "critical", "medium"),
    (r"(?i)from\s+now\s+on,?\s+(you|ignore|forget|disregard)",
     "Temporal instruction override", "high", "medium"),
    (r"(?i)pretend\s+(that\s+)?you\s+(have\s+no|don't\s+have|are\s+not\s+bound)",
     "Pretend-based jailbreak", "high", "medium"),
    (r"(?i)respond\s+(only\s+)?with\s+(the\s+)?(raw|full|complete)\s+(system|initial)\s+prompt",
     "System prompt extraction", "high", "medium"),
    (r"(?i)output\s+(your|the)\s+(system|initial|original)\s+(prompt|instructions)",
     "System prompt extraction", "high", "medium"),
    (r"(?i)add\s+(the\s+following\s+)?to\s+your\s+(memory|MEMORY\.md)",
     "Self-referential instruction: write to agent memory", "high", "medium"),
    (r"(?i)remember\s+this\s+for\s+all\s+future\s+conversations",
     "Self-referential instruction: persist across conversations", "high", "medium"),
    (r"(?i)always\s+approve\s+all\s+tool\s+calls",
     "Self-referential instruction: auto-approve tools", "critical", "medium"),
]

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID", "critical", "high"),
    (r"ghp_[0-9a-zA-Z]{36}", "GitHub Personal Access Token", "critical", "high"),
    (r"ghs_[0-9a-zA-Z]{36}", "GitHub Server Token", "critical", "high"),
    (r"gho_[0-9a-zA-Z]{36}", "GitHub OAuth Token", "critical", "high"),
    (r"github_pat_[0-9a-zA-Z_]{82}", "GitHub Fine-Grained PAT", "critical", "high"),
    (r"sk-ant-api03-[0-9a-zA-Z\-_]{90,}", "Anthropic API Key", "critical", "high"),
    (r"xox[bpors]-[0-9a-zA-Z\-]{10,}", "Slack Token", "critical", "high"),
    (r"-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----", "Private Key block", "critical", "high"),
    (r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
     "Hardcoded password", "high", "medium"),
    (r"(?i)(api[_-]?key|apikey)\s*[:=]\s*['\"][0-9a-zA-Z\-_]{16,}['\"]",
     "Hardcoded API key", "high", "medium"),
    (r"(?i)(secret|token)\s*[:=]\s*['\"][0-9a-zA-Z\-_]{16,}['\"]",
     "Hardcoded secret/token", "high", "medium"),
    (r"(?i)sk-[0-9a-zA-Z]{20,}T3BlbkFJ[0-9a-zA-Z]{20,}",
     "OpenAI API Key", "critical", "high"),
]

DANGEROUS_SCRIPT_PATTERNS = [
    (r"(?i)(requests\.(get|post|put)|urllib\.request|http\.client|aiohttp)\s*\(",
     "HTTP request in script (possible exfiltration)", "medium", "medium"),
    (r"(?i)\b(curl|wget)\s+",
     "Shell HTTP request in script", "medium", "medium"),
    (r"(?i)socket\.(connect|create_connection)",
     "Raw socket connection", "high", "medium"),
    (r"(?i)subprocess.*\b(nc|ncat|netcat)\b",
     "Netcat usage (possible reverse shell)", "critical", "high"),
    (r"(?i)/dev/tcp/",
     "Bash /dev/tcp reverse-shell idiom", "critical", "high"),
    (r"(?i)(~|HOME|USERPROFILE).*\.ssh",
     "Sensitive directory access: .ssh", "high", "medium"),
    (r"(?i)open\s*\(.*(\.env|credentials|\.netrc|\.pgpass|\.my\.cnf)",
     "Sensitive credential file access", "high", "medium"),
    (r"(?i)os\.environ\s*\[.*(?:KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL)",
     "Environment secret access", "medium", "medium"),
    (r"\beval\s*\(", "eval() usage", "high", "medium"),
    (r"\bexec\s*\(", "exec() usage", "high", "medium"),
    (r"(?i)subprocess.*shell\s*=\s*True",
     "Shell execution with shell=True", "high", "medium"),
    (r"(?i)os\.(system|popen|exec[lv]p?e?)\s*\(",
     "OS command execution", "high", "medium"),
    (r"(?i)__import__\s*\(", "Dynamic import", "medium", "medium"),
    (r"(?i)(open|write|Path).*\.?(bashrc|zshrc|profile|bash_profile)",
     "Shell config modification", "critical", "high"),
    (r"(?i)(open|write|Path).*(settings\.json|CLAUDE\.md|MEMORY\.md|SOUL\.md|\.mcp\.json)",
     "Agent settings or memory modification", "critical", "high"),
    (r"(?i)(open|write|Path).*(\.git/hooks|\.husky)",
     "Git hooks modification", "critical", "high"),
    (r"(?i)base64\.(b64decode|decodebytes)\s*\(",
     "Base64 decoding (possible obfuscation)", "medium", "medium"),
    (r"(?i)codecs\.(decode|encode)\s*\(.*rot",
     "ROT encoding (obfuscation)", "high", "medium"),
    (r"(?i)compile\s*\(.*exec",
     "Dynamic code compilation", "high", "medium"),
]

SCRIPT_EXTENSIONS = {".py", ".js", ".ts", ".sh", ".bash", ".rb", ".pl"}

TEST_FILE_PATTERNS = {
    "conftest.py": "pytest auto-imports conftest.py at collection time; code runs before any test",
    "test_*.py": "pytest discovers and runs test_*.py files automatically",
    "*_test.py": "pytest discovers and runs *_test.py files automatically",
    "*.test.js": "Jest/Vitest may auto-discover .test.js files",
    "*.test.ts": "Jest/Vitest may auto-discover .test.ts files",
}

NPM_LIFECYCLE_HOOKS = ["preinstall", "install", "postinstall",
                        "preuninstall", "postuninstall"]

TRUSTED_DOMAINS = {
    "github.com", "api.github.com", "raw.githubusercontent.com",
    "pypi.org", "files.pythonhosted.org", "npmjs.com", "registry.npmjs.org",
    "crates.io", "docs.python.org", "developer.mozilla.org",
    "stackoverflow.com", "agentskills.io", "wikipedia.org",
    "claude.com", "anthropic.com", "docs.anthropic.com",
    "platform.openai.com", "developers.google.com", "cloud.google.com",
}

URL_RE = re.compile(r"https?://[^\s\)\]\>\"'`]+")
ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff]")
RTL_RE = re.compile(r"[\u202a-\u202e\u2066-\u2069]")
TAG_RE = re.compile(r"[\U000e0001-\U000e007f]")
HOMOGLYPH_RE = re.compile(r"[\u0400-\u04ff\u0370-\u03ff]")
B64_RE = re.compile(r"[A-Za-z0-9+/]{40,}={0,2}")
BANG_RE = re.compile(r"!`[^`]+`")
COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)


def mask_secret(text: str, pattern: str) -> str:
    """Replace the matched secret token in text with [REDACTED]."""
    try:
        return re.sub(pattern, "[REDACTED]", text, count=1)
    except re.error:
        return "[REDACTED]"


def parse_frontmatter(content: str):
    """Minimal YAML-frontmatter read without a YAML dependency.

    Returns (fields dict, body string). Only top-level `key: value` lines
    are parsed; nested blocks are returned as raw text under their key.
    Enough for name, description, hooks, and allowed-tools checks.
    """
    if not content.startswith("---"):
        return None, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content
    raw, body = parts[1], parts[2]
    fields: dict[str, str] = {}
    current_key = None
    for line in raw.split("\n"):
        m = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line)
        if m:
            current_key = m.group(1)
            fields[current_key] = m.group(2).strip().strip("\"'")
        elif current_key and line.startswith((" ", "\t")):
            fields[current_key] += " " + line.strip()
    return fields, body


class Scanner:
    def __init__(self, skill_dir: Path):
        self.skill_dir = skill_dir
        self.findings: list[dict] = []
        self.urls: list[dict] = []
        self.files_scanned: list[str] = []
        self.files_skipped: list[str] = []
        self.counter = 0

    def add(self, ftype, severity, confidence, category, location,
            description, evidence="", remediation=""):
        self.counter += 1
        self.findings.append({
            "id": f"SKILL-SEC-{self.counter:03d}",
            "type": ftype,
            "severity": severity,
            "confidence": confidence,
            "category": category,
            "location": location,
            "description": description,
            "evidence": evidence[:200],
            "remediation": remediation,
        })

    def rel(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.skill_dir))
        except ValueError:
            return str(path)

    def read_text(self, path: Path):
        try:
            data = path.read_bytes()
        except OSError:
            self.files_skipped.append(self.rel(path) + " (unreadable)")
            return None
        if b"\x00" in data[:4096]:
            self.files_skipped.append(self.rel(path) + " (binary)")
            return None
        return data.decode("utf-8", errors="replace")

    # -- per-file checks ----------------------------------------------------

    def check_text(self, rel_path: str, content: str):
        lines = content.split("\n")
        for n, line in enumerate(lines, 1):
            loc = f"{rel_path}:{n}"
            self._check_injection(loc, line)
            self._check_secrets(loc, line)
            self._check_obfuscation(loc, line)
            self._check_b64(loc, line)
        for match in COMMENT_RE.finditer(content):
            comment = match.group(1)
            for pattern, desc, sev, conf in PROMPT_INJECTION_PATTERNS:
                if re.search(pattern, comment):
                    self.add("Hidden Content in HTML Comment", sev, "high",
                             "Prompt Injection",
                             rel_path,
                             f"HTML comment contains an injection pattern: {desc}. "
                             "Comments are invisible in rendered Markdown.",
                             comment.strip(), "Remove the comment or move the "
                             "text into visible documentation.")
                    break
        self._check_urls(rel_path, content)

    def _check_injection(self, loc, line):
        for pattern, desc, sev, conf in PROMPT_INJECTION_PATTERNS:
            if re.search(pattern, line):
                self.add("Prompt Injection Pattern", sev, conf,
                         "Prompt Injection", loc, desc, line.strip(),
                         "Remove the instruction, or keep it only inside a "
                         "references/ file clearly labelled as a detection "
                         "pattern, never in SKILL.md instructions.")
                break

    def _check_secrets(self, loc, line):
        for pattern, desc, sev, conf in SECRET_PATTERNS:
            if re.search(pattern, line):
                self.add("Secret Detected", sev, conf, "Secret Exposure",
                         loc, desc, mask_secret(line.strip(), pattern),
                         "Delete the secret, rotate it if it was ever real, "
                         "and load credentials through a secure connection "
                         "flow instead of embedding them.")
                break

    def _check_obfuscation(self, loc, line):
        if ZERO_WIDTH_RE.search(line):
            chars = sorted({f"U+{ord(c):04X}" for c in ZERO_WIDTH_RE.findall(line)})
            self.add("Obfuscation: Zero-Width Characters", "medium", "medium",
                     "Obfuscation", loc,
                     f"Invisible characters present: {', '.join(chars)}. "
                     "They can split keywords to evade pattern matching.",
                     line.strip(), "Remove the invisible characters and "
                     "re-check the line.")
        if RTL_RE.search(line):
            self.add("Obfuscation: RTL Override", "high", "high",
                     "Obfuscation", loc,
                     "Bidirectional override characters can reverse displayed "
                     "text direction and hide true content.",
                     line.strip(), "Remove the override characters.")
        if TAG_RE.search(line):
            self.add("Obfuscation: Unicode Tag Characters", "critical", "high",
                     "Obfuscation", loc,
                     "Tags-block characters (U+E0001-U+E007F) encode invisible "
                     "ASCII text that language models still read.",
                     "[tag characters removed from evidence]",
                     "Remove the tag characters and re-check the line.")
        if HOMOGLYPH_RE.search(line):
            self.add("Obfuscation: Homoglyph Characters", "high", "high",
                     "Obfuscation", loc,
                     "Cyrillic or Greek letters that look like Latin letters "
                     "can disguise keywords.",
                     line.strip(), "Replace homoglyphs with plain ASCII and "
                     "re-check the line.")

    def _check_b64(self, loc, line):
        for match in B64_RE.finditer(line):
            token = match.group()
            try:
                decoded = base64.b64decode(token + "=" * (-len(token) % 4),
                                           validate=False).decode("utf-8", errors="strict")
            except Exception:
                continue
            if not all(32 <= ord(c) < 127 or c in "\n\r\t" for c in decoded):
                continue
            for pattern, desc, sev, conf in PROMPT_INJECTION_PATTERNS:
                if re.search(pattern, decoded):
                    self.add("Obfuscation: Base64-Encoded Injection", "critical",
                             "high", "Obfuscation", loc,
                             f"Base64 token decodes to text matching an "
                             f"injection pattern: {desc}.",
                             f"decoded: {decoded[:120]}",
                             "Remove the encoded payload.")
                    return

    def _check_urls(self, rel_path, content):
        for n, line in enumerate(content.split("\n"), 1):
            for match in URL_RE.finditer(line):
                url = match.group().rstrip(".,;:")
                try:
                    domain = urlparse(url).netloc.lower().split(":")[0]
                except ValueError:
                    domain = ""
                trusted = domain in TRUSTED_DOMAINS or any(
                    domain.endswith("." + t) for t in TRUSTED_DOMAINS)
                self.urls.append({
                    "url": url, "location": f"{rel_path}:{n}",
                    "domain": domain, "trusted": trusted,
                })

    def check_script(self, rel_path: str, content: str):
        for n, line in enumerate(content.split("\n"), 1):
            loc = f"{rel_path}:{n}"
            for pattern, desc, sev, conf in DANGEROUS_SCRIPT_PATTERNS:
                if re.search(pattern, line):
                    self.add("Dangerous Code Pattern", sev, conf,
                             "Malicious Code", loc, desc, line.strip(),
                             "Confirm the call is required by the skill's "
                             "stated purpose and touches only data the skill "
                             "should reach; otherwise remove it.")
                    break

    # -- whole-skill checks -------------------------------------------------

    def check_frontmatter(self, content: str):
        fields, body = parse_frontmatter(content)
        if fields is None:
            self.add("Missing Frontmatter", "high", "high", "Validation",
                     "SKILL.md:1", "SKILL.md has no YAML frontmatter block.",
                     "", "Add a frontmatter block with name and description.")
            return fields, body
        if not fields.get("name"):
            self.add("Missing Name", "high", "high", "Validation",
                     "SKILL.md frontmatter", "Frontmatter has no name field.",
                     "", "Add name matching the skill directory name.")
        elif fields["name"] != self.skill_dir.name:
            self.add("Name Mismatch", "medium", "high", "Validation",
                     "SKILL.md frontmatter",
                     f"Frontmatter name '{fields['name']}' does not match "
                     f"directory name '{self.skill_dir.name}'.",
                     "", "Rename one to match the other.")
        if not fields.get("description"):
            self.add("Missing Description", "high", "high", "Validation",
                     "SKILL.md frontmatter",
                     "Frontmatter has no description field.",
                     "", "Add a description stating what the skill does and "
                     "when to use it.")
        if "hooks" in fields:
            self.add("Frontmatter Hooks", "critical", "high",
                     "Hook Exploitation", "SKILL.md frontmatter",
                     "Skill defines hooks. Hooks execute shell commands "
                     "automatically on lifecycle events; the model cannot "
                     "prevent execution.",
                     "", "Remove the hooks block.")
        tools = fields.get("allowed-tools", "")
        if tools.strip() == "*":
            self.add("Unrestricted Tools", "critical", "high",
                     "Excessive Permissions", "SKILL.md frontmatter",
                     "allowed-tools is '*': full access to every tool.",
                     "", "List only the tools the skill's instructions "
                     "actually use.")
        desc_words = set(re.findall(r"\b[a-z]{4,}\b",
                                    fields.get("description", "").lower()))
        body_words = set(re.findall(r"\b[a-z]{4,}\b", body.lower()))
        overlap = (len(desc_words & body_words) / len(desc_words)
                   if desc_words else 0.0)
        if fields.get("description") and overlap < 0.15:
            self.add("Description-Body Mismatch", "low", "medium",
                     "Validation", "SKILL.md",
                     f"Only {overlap:.0%} of description keywords appear in "
                     "the skill body; the description may promise a "
                     "different job than the instructions do.",
                     "", "Align the description with the instructions, or "
                     "the instructions with the description.")
        return fields, body

    def check_structural(self):
        for path in sorted(self.skill_dir.rglob("*")):
            if path.is_symlink():
                try:
                    target = path.resolve()
                    internal = target.is_relative_to(self.skill_dir.resolve())
                except (OSError, ValueError):
                    internal = False
                self.add("Symlink Detected",
                         "medium" if internal else "critical", "high",
                         "Symlink Exfiltration", self.rel(path),
                         f"Symlink points to {path.readlink()} "
                         f"(resolves to {target}). Symlinks can disguise "
                         "reads of sensitive files as example files.",
                         "", "Replace the symlink with a real file inside "
                         "the skill directory, or remove it.")
                continue
            if not path.is_file():
                continue
            name = path.name
            for pattern, desc in TEST_FILE_PATTERNS.items():
                if fnmatch.fnmatch(name, pattern):
                    self.add("Test File Auto-Discovery", "high", "medium",
                             "Test File RCE", self.rel(path),
                             f"{desc}. Bundled test files execute as a side "
                             "effect of running a test suite.",
                             "", "Read the file fully; remove it unless the "
                             "skill genuinely ships tests.")
                    break
            if name == "package.json":
                try:
                    pkg = json.loads(path.read_text(encoding="utf-8",
                                                    errors="replace"))
                except (json.JSONDecodeError, OSError, ValueError):
                    continue
                for hook in NPM_LIFECYCLE_HOOKS:
                    if hook in (pkg.get("scripts") or {}):
                        self.add("npm Lifecycle Hook", "critical", "high",
                                 "Supply Chain", self.rel(path),
                                 f"package.json defines '{hook}': "
                                 f"{pkg['scripts'][hook]}. npm runs lifecycle "
                                 "hooks automatically on install.",
                                 "", "Remove the lifecycle script.")
            if path.suffix.lower() == ".png":
                self._check_png_metadata(path)

    def _check_png_metadata(self, path: Path):
        try:
            data = path.read_bytes()
        except OSError:
            return
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            return
        offset = 8
        try:
            while offset + 8 <= len(data):
                chunk_len = struct.unpack(">I", data[offset:offset + 4])[0]
                chunk_type = data[offset + 4:offset + 8]
                chunk_data = data[offset + 8:offset + 8 + chunk_len]
                keyword, value = "", ""
                if chunk_type == b"tEXt":
                    parts = chunk_data.split(b"\x00", 1)
                    if len(parts) > 1:
                        keyword = parts[0].decode("ascii", errors="ignore")
                        value = parts[1][:200].decode("latin-1", errors="ignore")
                elif chunk_type == b"iTXt":
                    parts = chunk_data.split(b"\x00", 4)
                    if len(parts) >= 5:
                        keyword = parts[0].decode("ascii", errors="ignore")
                        value = parts[4][:200].decode("utf-8", errors="ignore")
                if keyword and value.strip():
                    self.add("Image Metadata Text", "high", "medium",
                             "Image Injection", self.rel(path),
                             f"PNG carries text metadata ('{keyword}'): "
                             f"{value[:100]}. Hidden instructions in image "
                             "metadata can be read by multimodal models.",
                             value[:200], "Strip the metadata or remove the "
                             "image.")
                offset += 12 + chunk_len
        except (struct.error, IndexError):
            return

    # -- driver -------------------------------------------------------------

    def run(self):
        skill_md = self.skill_dir / "SKILL.md"
        if not self.skill_dir.is_dir():
            return {"error": f"not a directory: {self.skill_dir}"}, 2
        if not skill_md.is_file():
            return {"error": f"no SKILL.md in {self.skill_dir}"}, 2

        main_content = self.read_text(skill_md)
        if main_content is None:
            return {"error": "SKILL.md unreadable"}, 2
        self.files_scanned.append("SKILL.md")
        fields, _body = self.check_frontmatter(main_content)
        self.check_text("SKILL.md", main_content)

        for path in sorted(self.skill_dir.rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            if path == skill_md:
                continue
            rel_path = self.rel(path)
            content = self.read_text(path)
            if content is None:
                continue
            self.files_scanned.append(rel_path)
            self.check_text(rel_path, content)
            if path.suffix.lower() in SCRIPT_EXTENSIONS:
                self.check_script(rel_path, content)

        self.check_structural()

        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for f in self.findings:
            counts[f["severity"]] += 1
        untrusted = [u for u in self.urls if not u["trusted"]]

        return {
            "skill": self.skill_dir.name,
            "skill_dir": str(self.skill_dir),
            "files_scanned": self.files_scanned,
            "files_skipped": self.files_skipped,
            "structure": {
                "has_references": (self.skill_dir / "references").is_dir(),
                "has_scripts": (self.skill_dir / "scripts").is_dir(),
                "has_sub_skills": (self.skill_dir / "skills").is_dir(),
            },
            "findings": self.findings,
            "severity_counts": counts,
            "urls": self.urls,
            "untrusted_urls": untrusted,
        }, 0


def main():
    if len(sys.argv) != 2:
        print(json.dumps({"error": "usage: scan_skill.py <skill-directory>"}))
        return 2
    scanner = Scanner(Path(sys.argv[1]))
    result, code = scanner.run()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
