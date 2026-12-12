# Cloud and Infrastructure (security-review reference)

Review points when a change touches cloud, network, CI/CD, or deployment.
Misconfiguration, not exotic exploits, causes most cloud breaches.

## IAM and access
- Least privilege: named actions on named resources. `s3:*` on `*` for an
  app role is a critical finding; `s3:GetObject` on one bucket prefix is a
  design. Review policies as code, in the diff.
- No root/owner account use in production; MFA on all privileged human
  accounts; service access via roles/short-lived credentials, not static
  access keys. Unused credentials rotated or deleted; access reviews cadenced.
- Break-glass access exists, is alarmed, and is tested.

## Secrets in cloud
- Managed secret store (cloud secrets manager / platform secrets) with audit
  logging on access; automatic rotation for database credentials (e.g.
  30-day), API keys rotated at least quarterly and on suspicion.
- Environment variables alone are acceptable for low-sensitivity config but
  lack rotation/audit; know which tier each secret is in and why.
- No secrets in IaC state files committed to git, build logs, or images.

## Network
- Databases never publicly accessible; admin ports (SSH/RDP) behind
  VPN/bastion/SSM-style access only; security groups minimal ingress,
  deliberate egress (HTTPS to known destinations beats `0.0.0.0/0` all ports).
- VPC flow logs on; private subnets for data tier; TLS everywhere including
  service-to-service where the platform supports it.
- Storage buckets private by default with account-level public-access block;
  public buckets require explicit justification and policy review.
- CDN/edge: WAF managed rules (OWASP core set), rate limiting, bot controls,
  strict TLS mode, security headers injected at edge when the origin cannot.

## Logging, monitoring, response
- Centralized, tamper-evident logs; auth failures and admin actions logged;
  retention meeting compliance needs (90+ days is a common floor); alerts on
  anomalies with a human on the other end; incident-response runbook exists
  and names who can revoke credentials and take the service offline.

## CI/CD and supply chain
- OIDC federation to cloud (short-lived, repo/branch-scoped) instead of
  long-lived deploy keys. Minimal workflow token permissions
  (`contents: read` unless more is justified).
- Secret scanning and dependency audit in pipeline; container image scanning
  where images ship; actions/plugins pinned by version or digest; branch
  protection with required review; signed commits where the org supports it.
- Build provenance: lockfile installs, reproducible builds where feasible,
  artifact signing for released binaries/images.

## Backup and disaster recovery
- Automated backups with retention matched to compliance; point-in-time
  recovery for databases; deletion protection on production data stores.
- **Restore tested quarterly** into an isolated environment; an untested
  backup is a rumor. RPO/RTO defined, measured in the test, and honest.
- Backups encrypted, access-controlled separately from production admin, and
  protected against ransomware-style deletion (versioning/object lock).

## Common misconfigurations to grep for
```text
publicly_accessible = true            (databases)
acl = "public-read"                   (object storage)
cidr_blocks = ["0.0.0.0/0"] with wide port ranges
Action: "*" / Resource: "*" in IAM policies
--allow-unauthenticated on services holding private data
plaintext passwords in IaC variables or CI YAML
```

## Pre-deployment cloud checklist
IAM least-privilege + MFA + no root use; secrets managed and rotating;
network private by default; logging/alerting live; CI OIDC + scanning +
branch protection; WAF/edge rules on; encryption at rest and in transit;
backups automated and restore-tested; compliance mapping (GDPR/HIPAA/etc.)
where applicable; runbooks written.

## Worked configuration shapes

### IAM policy shape
```yaml
# Secure: named actions, named resource
permissions: [s3:GetObject, s3:ListBucket]
resources: ["arn:aws:s3:::app-uploads/*"]
# Insecure: wildcard action and resource for an app role
permissions: ["s3:*"]
resources: ["*"]
```

### MFA and privileged access
Enable MFA for root/admin accounts via the provider console/API; root is
vaulted and unused day-to-day; humans assume roles with MFA; service
accounts use roles, not long-lived keys; access reviews remove stale grants.

### Secrets manager shape
```ts
const client = new SecretsManagerClient({ region });
const out = await client.send(new GetSecretValueCommand({ SecretId: "prod/api-key" }));
const apiKey = JSON.parse(out.SecretString).key;
// Rotation: scheduled (e.g. 30 days for DB credentials), audited access,
// application tolerates rotation without redeploy.
```

### Security group shape (Terraform-like)
```hcl
ingress { from_port = 443  to_port = 443  protocol = "tcp"
          cidr_blocks = ["10.0.0.0/16"] }        # internal only
egress  { from_port = 443  to_port = 443  protocol = "tcp"
          cidr_blocks = ["0.0.0.0/0"] }          # HTTPS out only
# Insecure: all ports from 0.0.0.0/0; database publicly_accessible = true
```

### CI workflow shape
```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v4            # pin versions/digests
  - name: Secret scan
    uses: trufflesecurity/trufflehog@main # verify publisher + pin
  - run: npm audit --audit-level=high
  - uses: aws-actions/configure-aws-credentials@v4
    with:
      role-to-assume: arn:aws:iam::<account>:role/ci-deploy  # OIDC, no static keys
      aws-region: <region>
```
Branch protection: required reviews, required status checks, no force-push
to main, signed commits where supported.

### Edge/CDN shape
WAF managed rules (OWASP core + provider ruleset), rate-limit rules, bot
protection, DDoS mitigation, strict TLS, security headers at edge
(`X-Frame-Options`, `X-Content-Type-Options: nosniff`, `Referrer-Policy:
strict-origin-when-cross-origin`, `Permissions-Policy` minimal).

### Backup shape
Automated daily backups, retention per compliance (e.g. 30 days),
point-in-time recovery, deletion protection, backup window separated from
maintenance window, quarterly restore test into isolation with RPO/RTO
measured and recorded.

### Logging shape
Security events (auth success/failure, admin actions, secret access) to a
central log group with retention, alerting on failure bursts and privilege
changes; log payloads contain IDs/outcomes/IPs, never secrets or PII beyond
need; logs tamper-evident (separate account/bucket with object lock).

### Compliance mapping
Where GDPR/HIPAA/PCI applies: data inventory, residency, encryption,
access logging, retention/deletion, subprocessor list, breach-notification
runbook. A checklist claim without evidence artifacts is not compliance.
