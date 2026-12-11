# ASVS 5.0, LLM Top 10 (2026), Agentic Top 10 (2026)

## ASVS 5.0 — read this first

The Application Security Verification Standard (ASVS) 5.0.0 was released in
May 2025. **5.0 renumbered everything.** Chapters were reordered, split, and
renamed, so **4.0 requirement IDs do not carry over**. In 4.0, `V2` was
Authentication and `V2.1.1` was the password-length rule; in 5.0, `V2` is
Validation and Business Logic and authentication lives in `V6`. Any
reference still citing `V2.1.1` for passwords is describing 4.0. Cite 5.0
IDs only.

### Verification levels

5.0 defines levels by the share of requirements they cover, not by fixed
application categories:

| Level | Share of requirements | Intent |
|---|---|---|
| L1 | ~20% | Minimum bar; deliberately kept small to lower the barrier to entry |
| L2 | ~50% (≈70% cumulative) | What most applications should target |
| L3 | remaining ~30% | Highest assurance |

### ASVS 5.0 chapters

| # | Chapter | # | Chapter |
|---|---------|---|---------|
| V1 | Encoding and Sanitization | V10 | OAuth and OIDC |
| V2 | Validation and Business Logic | V11 | Cryptography |
| V3 | Web Frontend Security | V12 | Secure Communication |
| V4 | API and Web Service | V13 | Configuration |
| V5 | File Handling | V14 | Data Protection |
| V6 | Authentication | V15 | Secure Coding and Architecture |
| V7 | Session Management | V16 | Security Logging and Error Handling |
| V8 | Authorization | V17 | WebRTC |
| V9 | Self-contained Tokens | | |

### Key requirements (abridged; bracketed number is the ASVS level)

**Encoding and Sanitization (V1):**
- 1.2.1 [L1]: Output encoding for HTTP/HTML/XML responses is right for the context
- 1.2.4 [L1]: Data selection and queries (SQL, HQL, NoSQL, Cypher) use parameterized queries, ORMs, or entity frameworks
- 1.2.5 [L1]: OS calls use parameterized OS queries or contextual command-line encoding
- 1.3.2 [L1]: The application avoids `eval()` and other dynamic code execution
- 1.5.1 [L1]: XML parsers use a restrictive configuration; external entity resolution is disabled

**Validation and Business Logic (V2):**
- 2.2.1 [L1]: Input is validated against business expectations, preferring positive/allowlist validation
- 2.2.2 [L1]: Input validation is enforced at a trusted service layer — client-side validation is usability, not security
- 2.3.1 [L1]: Business logic flows execute in the expected sequential order without skipped steps

**Authentication (V6):**
- 6.2.1 [L1]: Passwords are at least 8 characters, with a minimum of 15 strongly recommended
- 6.2.4 [L1]: Passwords are checked against at least the top 3000 most common passwords
- 6.2.5 [L1]: Any composition is permitted — no rules mandating character classes
- 6.2.7 [L1]: Paste, browser password helpers, and external password managers are permitted
- 6.2.8 [L1]: The password is verified exactly as received — no truncation or case transformation
- 6.3.1 [L1]: Controls prevent credential stuffing and brute force
- 6.3.2 [L1]: Default accounts (`root`, `admin`, `sa`) are absent or disabled
- 6.2.10 [L2]: Passwords stay valid until compromised or user-rotated — no forced periodic rotation
- 6.2.12 [L2]: Passwords are checked against a set of breached passwords
- 6.3.3 [L2]: MFA, or a documented combination of single factors. At L3, one factor must be hardware-based and phishing-resistant (for example a FIDO key requiring a user-initiated action)

**Session Management (V7):**
- 7.2.1 [L1]: Session token verification happens in a trusted backend service
- 7.2.3 [L1]: Reference tokens are unique, CSPRNG-generated, with at least 128 bits of entropy
- 7.2.4 [L1]: A new session token is generated on authentication and re-authentication
- 7.4.1 [L1]: After logout or expiry, the session cannot be used again
- 7.4.2 [L1]: All active sessions terminate when an account is disabled or deleted

**Authorization (V8):**
- 8.2.1 [L1]: Function-level access is restricted to consumers with explicit permissions
- 8.2.2 [L1]: Data-specific access is restricted per data item (mitigates IDOR/BOLA)
- 8.3.1 [L1]: Authorization is enforced at a trusted service layer an untrusted consumer cannot manipulate

**Cryptography (V11):**
- 11.3.1 [L1]: Insecure block modes (ECB) and weak padding (PKCS#1 v1.5) are not used
- 11.3.2 [L1]: Only approved ciphers and modes, such as AES-GCM
- 11.4.1 [L1]: Only approved hash functions for signatures, HMAC, KDF, and random bit generation

**Secure Communication (V12):**
- 12.1.1 [L1]: Only current TLS versions enabled (TLS 1.2, TLS 1.3)
- 12.2.1 [L1]: TLS on all client-to-service connectivity, with no insecure fallback
- 12.2.2 [L1]: External-facing services use publicly trusted certificates

**Data Protection (V14):**
- 14.2.1 [L1]: Sensitive data travels in the body or headers — never the URL or query string
- 14.3.1 [L1]: Authenticated data is cleared from client storage on session termination

**Security Logging and Error Handling (V16):**
ASVS 5.0 has no Level 1 logging requirements. The entire V16 chapter
begins at L2, so an L1-only application is not required to log security
events at all.
- 16.2.1 [L2]: Each entry carries when/where/who/what metadata
- 16.2.2 [L2]: Logging components use synchronized time sources
- 16.2.5 [L2]: Sensitive data in logs is handled according to its protection level
- 16.3.1 [L2]: All authentication operations logged, successful and failed
- 16.3.2 [L2]: Failed authorization logged. At L3, all authorization decisions are logged
- 16.3.4 [L2]: Unexpected errors and security control failures logged
- 16.4.1 [L2]: Logging components encode data to prevent log injection
- 16.4.2 [L2]: Logs are protected from unauthorized access and modification
- 16.4.3 [L2]: Logs are transmitted to a logically separate system for analysis and alerting
- 16.5.1 [L2]: A generic message is returned to the consumer on unexpected errors

For an actual L3 assessment, work from the standard itself — the 92 L3
requirements are not enumerated here.

---

## OWASP Top 10 for LLM Applications 2026

Applies to any application that calls a model — chatbots, RAG pipelines,
copilots, summarizers, and function-calling tools. If a system has autonomy,
tools, or memory, review it against this list **and** the Agentic list below.

### 2025 → 2026 ID translation

The 2026 edition reordered the list. Much material still cites 2025 IDs;
translate them, and cite 2026 IDs only. LLM01 and LLM02 are unchanged.

| 2025 ID | Risk | 2026 ID |
|---|---|---|
| LLM03 | Supply Chain | LLM04 |
| LLM04 | Data and Model Poisoning | LLM05 |
| LLM05 | Improper Output Handling | LLM10 |
| LLM06 | Excessive Agency | LLM03 |
| LLM07 | System Prompt Leakage, now Hidden Context Exposure | LLM08 |
| LLM08 | Vector and Embedding Weaknesses | LLM09 |
| LLM09 | Misinformation | LLM07 |
| LLM10 | Unbounded Consumption | LLM06 |

### Summary

| # | Risk | Core failure |
|---|---|---|
| LLM01 | Prompt Injection | Instructions and data share one untrusted channel, including images, audio, and tool output |
| LLM02 | Sensitive Information Disclosure | Model reveals data it should never have been able to reach |
| LLM03 | Excessive Agency | Model can do more than the task requires |
| LLM04 | Supply Chain | Model, adapter, or dataset provenance unverified |
| LLM05 | Data and Model Poisoning | Training or fine-tuning corpus manipulated |
| LLM06 | Unbounded Consumption | No ceiling on tokens, calls, or cost |
| LLM07 | Misinformation | Ungrounded output consumed as fact |
| LLM08 | Hidden Context Exposure | Secrets or security logic placed in the system prompt or other hidden context |
| LLM09 | Vector and Embedding Weaknesses | Retrieval crosses tenant or trust boundaries |
| LLM10 | Improper Output Handling | Model output, including generated code, trusted by a downstream sink |

### Mitigations per risk

- **LLM01 Prompt Injection:** no complete fix exists. Fence untrusted
  content with a random per-request tag, state its trust level, keep
  privileges out of the model's reach, filter outputs. Indirect injection —
  a payload arriving via a retrieved document, web page, email, or API
  response the model reads — is the more dangerous variant, because the
  attacker never touches the chat box.
- **LLM02 Sensitive Information Disclosure:** enforce access control at
  retrieval time; scrub PII and secrets before indexing, prompting, and
  logging; never rely on instructions alone to keep the model from
  disclosing what it can read.
- **LLM03 Excessive Agency:** minimise tools and permissions, require
  human approval for destructive actions, scope credentials per task.
- **LLM04 Supply Chain:** verify model provenance and signatures, vet
  third-party model hubs, lock model + adapter versions.
- **LLM05 Data and Model Poisoning:** validate training/fine-tuning
  sources, anomaly-detect on data ingestion, hold-out integrity tests.
- **LLM06 Unbounded Consumption:** rate-limit per user/key, cap tokens and
  tool calls per request, monitor cost, set hard timeouts. Reserve budget
  atomically before the call — a read-then-write check lets concurrent
  requests all pass with one request's worth of budget left.
- **LLM07 Misinformation:** cite sources, surface confidence, require
  grounding for high-stakes answers, disclose AI provenance. Verify that
  generated dependency names exist and belong to the intended publisher
  before install — hallucinated names enable slopsquatting.
- **LLM08 Hidden Context Exposure:** assume the system prompt, tool
  schemas, and other hidden context are extractable: no secrets there, and
  no authorization or policy that relies on them staying hidden. Severity
  tracks what is in the hidden context: informational when nothing there
  matters; high for embedded credentials; critical when disclosure chains
  into code execution or privilege escalation.
- **LLM09 Vector and Embedding Weaknesses:** tenant-isolate vector stores,
  access-control on retrieval, sign or hash chunks against indirect prompt
  injection, track chunk provenance.
- **LLM10 Improper Output Handling:** treat all LLM output, including
  generated code, as untrusted input: validate, escape, or sandbox before
  any sink (SQL, shell, HTML, code, tool calls). Prefer structured output
  plus a builder over free-form text at any sink.

---

## OWASP Top 10 for Agentic Applications 2026

Published by the OWASP GenAI Security Project for AI agent systems that
plan, call tools, or keep memory. It extends the LLM Top 10 above rather
than replacing it.

| ID | Risk | Core failure | Key mitigation |
|----|------|--------------|----------------|
| ASI01 | Agent Goal Hijack | Prompt injection alters agent objectives | Treat tool and retrieved content as data; goal boundaries in code, not prompt wording; behavioural monitoring |
| ASI02 | Tool Misuse & Exploitation | Tools used in unintended ways | Least privilege, fine-grained permissions, validate tool I/O |
| ASI03 | Identity & Privilege Abuse | Delegated trust, inherited credentials, role chain exploits | Short-lived scoped tokens, identity verification |
| ASI04 | Agentic Supply Chain Vulnerabilities | Compromised plugins/MCP servers | Verify signatures, sandbox, allowlist plugins |
| ASI05 | Unexpected Code Execution | Unsafe code generation/execution | Sandbox execution, static analysis, human approval |
| ASI06 | Memory & Context Poisoning | Corrupted RAG/context data | Validate stored content, segment by trust level |
| ASI07 | Insecure Inter-Agent Communication | Spoofing/intercepting agent-to-agent messages | Authenticate, encrypt, verify message integrity |
| ASI08 | Cascading Failures | Errors propagate across systems | Circuit breakers, graceful degradation, isolation |
| ASI09 | Human-Agent Trust Exploitation | Over-trust in agents leveraged to manipulate users | Label AI content, user education, verification steps |
| ASI10 | Rogue Agents | Compromised agents acting maliciously | Behavior monitoring, kill switches, anomaly detection |

### Sources

- OWASP Top 10:2025 — https://owasp.org/Top10/2025/
- OWASP ASVS 5.0 — https://github.com/OWASP/ASVS/tree/master/5.0/en
- OWASP Top 10 for LLM Applications 2026 — https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/
- OWASP GenAI Security Project — https://genai.owasp.org/
- OWASP Cheat Sheet Series — https://cheatsheetseries.owasp.org/
