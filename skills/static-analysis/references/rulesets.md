# Ruleset Catalog

Rulesets the gate phase may select from. Only rulesets for languages actually
detected in the target are offered, and only the user-approved list runs.
Third-party rule repos are cloned once into `$OUTPUT_DIR/repos/` and deleted
after the merge.

## Default (always, every scan)

| Ruleset | Covers | Notes |
|---|---|---|
| `p/security-audit` | Cross-language security audit rules | Runs once, unscoped |
| `p/secrets` | Hardcoded secrets, keys, tokens, passwords | Runs once, unscoped; a hit here is treated as `error` until triage says otherwise |
| `p/owasp-top-ten` | OWASP Top 10 patterns | Runs once, unscoped |

## Per language (Semgrep, `--include` scoped)

| Language | Ruleset | Include |
|---|---|---|
| Python | `p/python`, `p/django`, `p/flask` | `*.py` |
| JavaScript/TypeScript | `p/javascript`, `p/typescript`, `p/react` | `*.js`, `*.ts`, `*.jsx`, `*.tsx` |
| Java/Kotlin | `p/java`, `p/kotlin` | `*.java`, `*.kt` |
| Go | `p/golang` | `*.go` |
| Ruby | `p/ruby`, `p/rails` | `*.rb` |
| C/C++ | `p/c`, `p/cpp` | `*.c`, `*.h`, `*.cpp`, `*.hpp` |
| C# | `p/csharp` | `*.cs` |

## Third-party rulesets (required, not optional, when the language matches)

These catch vulnerabilities the official registry misses. Clone with
`git clone --depth 1` into `$OUTPUT_DIR/repos/`; delete after the merge.

| Source | Repo | Languages |
|---|---|---|
| Trail of Bits | `github.com/trailofbits/semgrep-rules` | Python, JavaScript, Go, Solidity |
| 0xdea | `github.com/0xdea/semgrep-rules` | C/C++, Python |
| Decurity | `github.com/Decurity/semgrep-rules` | Solidity, JavaScript |

## CodeQL query packs

| Pack | Covers |
|---|---|
| `codeql/<lang>-queries`, `security-extended` | Baseline security queries — the floor, not the ceiling |
| `codeql/<lang>-queries`, `security-and-quality` + `security-experimental` | `run-all` mode (security-and-quality alone excludes every `experimental/` path) |
| Trail of Bits CodeQL packs | Extra categories `security-extended` misses, when available for the language |
| Community packs | Same — include when approved and available for the language |

Never pass a pack name to `codeql database analyze` — generate an explicit
`.qls` suite file from the approved packs first; each pack's `defaultSuiteFile`
applies hidden filters that can silently produce zero results.

## ExampleApp defaults (Kotlin/Java Android)

Semgrep: `p/kotlin`, `p/java`, `p/security-audit`, `p/secrets`, `p/owasp-top-ten`.
CodeQL: `codeql/java-queries` with `security-extended` + Trail of Bits /
Community packs when available; build with the project's real Gradle command
(`./gradlew assembleDebug`), never `--build-mode=none` unless every other
method failed and the report says the results are incomplete.
