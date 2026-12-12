---
name: ito-training
description: Check whether ML training (pre-training, fine-tuning, RL) is available on a completed Itô GPU booking and, if the canonical backend supports it, hand off an explicitly confirmed training manifest. Use after compute is booked and the user wants to train on that hardware.
---

# Itô Training

Entitlement (a completed booking) and backend support are separate facts.
**Current status: managed training is unavailable** — the bridge exposes only
`login`, `logout`, `auth`, `find`, `status`, and gated `evals`; there is no
`train` verb, and `train` is rejected before the credential-bearing client is
resolved. So today this skill stops before authentication or any command,
reports the missing capability, and hands back. Never substitute a local
trainer, SSH helper, browser workflow, or purchase endpoint. The workflow
below is the contract for when the canonical backend ships, plus the
feasibility scoping that is safe to do on paper now.

## Workflow
1. **Verify entitlement.** Booking id, GPU type/count, interconnect, region,
   remaining term. Training that outlives the booking needs a checkpoint and
   resume plan before it starts.
2. **Check backend availability** via the canonical tool/docs. If training is
   scaffolded/unavailable (the current state), stop: report what was checked
   and return control. Do not authenticate, invoke commands, or substitute
   another execution path under this skill.
3. **Scope the run.** Objective (pre-train / SFT / RL), base model and its
   license, dataset identity and rights to use it, sequence length, global
   batch, precision, parallelism strategy (data/tensor/pipeline), checkpoint
   interval and storage destination, expected duration and cost ceiling.
4. **Sanity-check feasibility.** Estimate step time and total tokens vs the
   booking window; GPU memory for model + optimizer states (Adam ≈ 16
   bytes/param in mixed precision) vs VRAM; data pipeline throughput so GPUs
   are not starved. Show estimates as estimates with assumptions.
5. **Confirm the manifest explicitly** — data location, who can access
   checkpoints, egress costs, stop conditions (loss divergence, budget cap,
   deadline). Training on personal or licensed data requires the user's
   confirmation they hold the rights.
6. **Launch and monitor (future, gated).** Only after fresh server-verified
   eligibility, immutable-manifest digest, single-use confirmation, atomic
   idempotency key, and server-side fabric/capacity/data/cost validation:
   submit via the canonical path; verify first steps, finite moving loss,
   checkpoints write and read back. Report from tool/log output, not optimism.
7. **Close out.** Final checkpoint location, eval results, total cost, and
   cleanup — which must not release/modify the booking unless that separate
   economic action was explicitly authorised.

## Example feasibility note
"8× H100, 7B full fine-tune: ~112 GB optimizer+weights state sharded across
8 GPUs fits; 2B tokens at ~40k tok/s aggregate ≈ 14 h, inside the 48 h
booking with checkpoint headroom."

## Pitfalls
- Starting a run with no checkpointing "because it's short".
- Dataset rights assumed; PII in training data unexamined.
- Silent divergence or NaN loss burning the whole booking.
- Checkpoints stored only on nodes that vanish at term end.

## Verification gate
Entitlement + backend evidenced; manifest confirmed verbatim including cost
ceiling and stop conditions; memory/time math shown; first checkpoint
verified readable; teardown path stated. Unavailable backend = fail-closed status report, no authentication, no
substitute execution path.

## Reference

Detailed patterns, worked examples, and edge cases: [references/contract-and-gates.md](references/contract-and-gates.md).
