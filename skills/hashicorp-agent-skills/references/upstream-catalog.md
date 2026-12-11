# Upstream Catalog — hashicorp/agent-skills

Source: `hashicorp/agent-skills` (929 stars, 136 forks, MPL-2.0), read in
full 2026-11-16. All 20 skills are `active` per `SKILLS.md`. The repo
holds **Terraform (16) + Packer (4) only — no Vault, no Consul**. Vault /
Consul coverage in this skill is an extension, not upstream content.

## Terraform (16)

| Upstream skill | What it covers | Used in phase |
|---|---|---|
| `terraform-style-guide` | HCL style, file layout, naming, formatting, version pinning | Authoring |
| `terraform-test` | `.tftest.hcl`, run blocks, assertions, mocks, CI/CD | Testing |
| `terraform-policy` | Policy checks (Sentinel/OPA-style) | Plan-Review |
| `terraform-search-import` | Finding + importing existing resources into state | Scoping / Apply & Operate |
| `terraform-stacks` | Terraform Stacks, multi-environment composition | Scoping / Authoring |
| `refactor-module` | Module refactoring with `moved` blocks | Authoring |
| `provider-resources` | Writing provider resources | Authoring |
| `provider-configuration` | Provider configuration patterns | Authoring |
| `provider-docs` | Provider documentation generation | Authoring |
| `provider-actions` | Provider actions (plan/apply-time ops) | Authoring |
| `provider-ephemeral-resources` | Ephemeral resources (values that must not land in state) | Authoring |
| `provider-framework-migration` | Migrating providers to the plugin framework | Authoring |
| `provider-test-patterns` | Table-driven provider tests | Testing |
| `run-acceptance-tests` | Running provider acceptance tests | Testing |
| `new-terraform-provider` | Scaffolding a new provider | Scoping / Authoring |
| `azure-verified-modules` | Azure Verified Modules patterns | Authoring |

## Packer (4)

| Upstream skill | What it covers | Used in phase |
|---|---|---|
| `aws-ami-builder` | AMIs with the `amazon-ebs` builder | Authoring / Apply & Operate |
| `azure-image-builder` | Azure managed images | Authoring / Apply & Operate |
| `windows-builder` | Windows images | Authoring / Apply & Operate |
| `push-to-registry` | Publishing images to a registry | Apply & Operate |

## Vault / Consul — extension, not upstream

No Vault or Consul skill exists in the repo (verified against `SKILLS.md`
and the `plugins/` tree, 2026-11-16). The Apply & Operate phase covers
Vault secrets handling and Consul service discovery as documentation-grounded
patterns, labelled "extension" in every return. If HashiCorp adds upstream
skills for them later, this catalog is the place to map them in.

## Install paths in the original (do NOT use in Muse)

The original installs via `npx skills add hashicorp/agent-skills/...`,
`claude plugin install terraform@hashicorp` / `packer@hashicorp`, Codex
marketplace, or Kiro Powers. None of these exist in Muse — this skill
replaces them with Muse-native phase dispatch (`subagent.spawn` + the
sub-skill files in `skills/`).
