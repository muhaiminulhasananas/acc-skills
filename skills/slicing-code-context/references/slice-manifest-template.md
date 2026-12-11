# Slice manifest — <task, one line>

- Tier: quick | standard | deep
- Budget tokens: <number>
- Estimated tokens: <number, recomputed by scripts/slice_check.py as bytes/4>
- Status: VERIFIED | UNVERIFIED — <reason if unverified>
- Date: <YYYY-MM-DD>

## Included

- `path/to/file.py:12-48` symbols: Foo, bar — reason: <why it is in, hop N or anchor>
- `path/to/other.py:3-20` symbols: Baz — reason: <why it is in>

## Dropped (considered and cut)

- `path/to/unrelated.py` — <one-line reason>
- symbol `Qux` in `path/to/file.py` — <one-line reason>

## What was not checked

- <item, e.g. generated files, a module outside the hop cap>

## Verification

```text
<paste verbatim output of: python3 ~/.claude/skills/slicing-code-context/scripts/slice_check.py <this file>>
```
