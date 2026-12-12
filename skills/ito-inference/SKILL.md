---
name: ito-inference
description: Check whether model serving is available on a completed Itô GPU booking and, if the canonical backend supports it, hand off an explicitly confirmed serving manifest for an OpenAI-compatible endpoint or self-hosted open-weights model. Use after compute is booked and the user asks about inference/serving.
---

# Itô Inference

Serving depends on two independent facts: a completed compute booking
(entitlement) and a backend that actually offers inference. Verify both;
never promise an endpoint from a booking alone, and never build a substitute
serving stack pretending to be the provider's.

## Workflow
1. **Verify entitlement.** Confirm the booking id, node/GPU type, region, and
   remaining term via the compute surface. Expired or pending bookings stop
   here with that stated plainly.
2. **Check backend availability.** Query the canonical tool/docs for serving
   support. If it is scaffolded/unavailable, report exactly that, what was
   checked, and the realistic alternatives (self-host on the booked nodes
   with the user's own stack, or a third-party hosted API) — labeled as
   alternatives, not as Itô inference.
3. **Draft the manifest** (only if supported): model id and license check for
   open weights, quantization, context length, max concurrent requests,
   autoscaling bounds, auth method, and who may call the endpoint. Estimate
   memory: weights + KV cache must fit GPU VRAM with headroom; show the math.
4. **Confirm explicitly.** Endpoint exposure is a security decision: private
   vs public, API-key issuance, rate limits, logging of prompts. Get explicit
   approval of the exact manifest before handoff.
5. **Hand off and verify.** Submit via the canonical path, then smoke-test:
   health check, one small completion, latency and error behavior, auth
   rejection without a key. Record endpoint URL and model name from tool
   output only.
6. **Lifecycle.** State how to scale down/stop, what happens at booking end,
   and that keys must be rotated if shared. Never print keys in chat or logs.

## Example sizing check
"7B model, FP16 ≈ 14 GB weights; 32k context KV cache ≈ X GB at batch 8;
H100 80 GB fits with headroom; 70B FP16 ≈ 140 GB does not — needs
quantization or multi-GPU tensor parallelism."

## Pitfalls
- Assuming "GPU booked" implies "endpoint available".
- Exposing an unauthenticated endpoint "temporarily".
- Ignoring model license terms for commercial serving.
- Quoting latency/throughput without measuring on the actual nodes.

## Verification gate
Booking and backend status both evidenced; manifest confirmed verbatim;
memory math shown; smoke test passed including auth failure case; teardown
path stated; no secrets in output. If backend is unavailable, the deliverable
is an honest status report, not a workaround dressed as the real thing.

## Reference

See [references/serving-boundary.md](references/serving-boundary.md) — current fail-closed boundary, entitlement, future serve manifest/confirmation contract, lifecycle requirements, backend stages. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
