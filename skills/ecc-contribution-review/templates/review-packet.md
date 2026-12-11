# Contribution Review Packet — <skill name>

- Repository / branch / base / head: <...>
- Canonical source: skills/<name>/SKILL.md
- Change intent (2–3 sentences): <...>

## Scope
Files touched and why each is needed:
- <path> — <reason>

## Surfaces checked
- [ ] Catalog/index updated, counts reconcile: <numbers>
- [ ] Install manifests/profiles cover it (or exclusion reason): <...>
- [ ] Per-harness copies consistent, zero drift: <evidence>

## Evidence (commands actually run, results, output location)
- <command> → <result> (<where to see it>)
- Not checked: <explicit list, or "none">

## Security review
- Scripts/hooks read: <list or "none">
- Network/credential/personal-data concerns: <findings or "none found">
- Prompt-injection surface in skill text: <assessment>

## Risks & open questions
- <...>

## Proposed commit
<type>(<scope>): <summary>

Status: ready for review (not approval)
