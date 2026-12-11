---
name: hookify-rules
description: Write hookify guardrail rules — markdown files with YAML frontmatter that match bash, file, prompt, or stop events by regex/conditions and warn or block. Use when adding pattern guardrails such as blocking destructive commands, protecting .env files, or catching debug code.
---

# Hookify Rules

Hookify rules are small, declarative guardrails: when an agent action
matches a pattern, show a message (`warn`) or stop the action (`block`).
They are ideal for the mistakes you have already made once and never want
repeated — destructive shell commands, edits to secret files, leftover
debug statements.

## Anatomy of a rule

Rules live in `.claude/hookify.<name>.local.md` in the project root
(gitignore `.claude/*.local.md` — these are local guardrails, and
git-tracked rule files are disabled by default for safety; only enable
tracked rules you have reviewed).

```markdown
---
name: block-recursive-force-delete
enabled: true
event: bash
action: block
pattern: rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r
---

Recursive force-delete is blocked in this project. List the target first,
delete specific paths, or ask the user to run it manually.
```

Frontmatter fields: `name` (kebab-case, verb-first: `warn-*`, `block-*`,
`require-*`), `enabled`, `event` (`bash`, `file`, `prompt`, `stop`, or
`all`), `action` (`warn` default, or `block`), and `pattern` — or
`conditions` for multi-field matching. The markdown body is the message
shown when the rule fires; write it as an instruction for what to do
instead, not just a scolding.

## Conditions for precision

When one regex is not enough, combine field conditions (all must match):

```markdown
---
name: warn-secret-in-env
enabled: true
event: file
conditions:
  - field: file_path
    operator: regex_match
    pattern: \.env$
  - field: new_text
    operator: contains
    pattern: API_KEY
---

You are writing an API key into a .env file. Confirm it is gitignored and
that this is a placeholder, not a live credential.
```

Fields by event: bash → `command`; file → `file_path`, `new_text`,
`old_text`, `content`; prompt → `user_prompt`. Operators: `regex_match`,
`contains`, `equals`, `not_contains`, `starts_with`, `ends_with`.

## Choosing event and action

- **bash:** destructive commands (`rm -rf`, `dd if=`, `mkfs`), privilege
  escalation, `chmod 777`, force-pushes. Block the irreversible, warn on
  the merely risky.
- **file:** debug leftovers (`console.log(`, `debugger`), dangerous sinks
  (`eval(`, `innerHTML =`), sensitive paths (`.env`, `*.pem`,
  credentials). Warn for style, block for secrets.
- **prompt:** workflow nudges triggered by request wording.
- **stop:** completion checklists ("did you run the tests?") — pattern
  `.*` matches always, so keep stop rules few and valuable.

`warn` injects context and lets work continue; `block` denies the tool
call before execution (on prompt/stop events it returns a structured
block decision). Reserve `block` for actions that are wrong essentially
every time in this project — over-blocking trains everyone to disable
the rules.

## Writing patterns that behave

- Escape regex metacharacters: `\.env$`, `console\.log\(`. In YAML, leave
  patterns unquoted where possible; quoted strings need doubled
  backslashes.
- Too broad is the common failure: `log` matches "login" and "dialog".
  Anchor to the actual syntax: `console\.log\(`.
- Too narrow is the other: `rm -rf /tmp` misses `rm -fr build`. Match the
  dangerous shape, not one instance.
- Avoid nested quantifiers like `(a+)+` — catastrophic backtracking
  shapes are rejected, and evaluation runs under a tight timeout in the
  hook path. Invalid or oversized rules fail open with a diagnostic
  rather than breaking the session, which means a broken rule silently
  protects nothing: test every rule.
- Test patterns before trusting them:
  `python3 -c "import re; print(bool(re.search(r'PATTERN', 'sample')))"`
  with both a should-match and a should-not-match sample.

## Workflow

1. Name the incident or risk the rule prevents, in one sentence.
2. Pick the narrowest event and the weakest action that prevents it.
3. Write pattern/conditions; test against positive and negative samples.
4. Write the message as a redirect: what to do instead, or who can approve.
5. Trigger the rule deliberately once to confirm it fires, and confirm a
   benign similar action does not.
6. Review rules periodically; delete ones whose risk is gone or whose
   false positives outnumber saves.

Helper commands where available: `/hookify <description>` to draft a rule,
`/hookify-list` to audit, `/hookify-configure` to toggle, `/hookify-help`
for reference.

## Verification gate

- [ ] Rule file named/located correctly and gitignored (or reviewed if tracked)
- [ ] Pattern tested with matching and non-matching samples
- [ ] Action is the weakest effective one; block reserved for near-always-wrong
- [ ] Message tells the agent what to do instead
- [ ] Rule observed firing once on a deliberate trigger

## Pitfalls

- Guardrails so broad that normal work trips them daily — they get disabled.
- Regexes copied from shell habits without escaping, matching nothing.
- Blocking based on prompt wording alone for security-critical actions;
  match the action (bash/file), not the request.
- Forgetting rules are local: a teammate without the file has no guardrail.
  Team-wide policy belongs in shared hooks/CI, not `.local.md` files.
