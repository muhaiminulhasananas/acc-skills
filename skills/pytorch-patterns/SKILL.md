---
name: pytorch-patterns
description: PyTorch training and model patterns — device-agnostic code, reproducibility, explicit tensor shapes, clean nn.Module structure, correct train/eval loops, efficient DataLoaders, resumable checkpoints, mixed precision, and compile/checkpointing trade-offs. Use when writing or reviewing PyTorch models, training loops, or data pipelines, or when a run won't reproduce.
---

# PyTorch Patterns

Most PyTorch bugs are silent: wrong mode, leaked gradients, shape
broadcasting you didn't intend, a checkpoint that can't resume. The
patterns below make those failures loud.

## Ground rules

- **Device-agnostic**: pick `device` once, move model and batches to it,
  never hardcode `.cuda()`. Code must run on CPU for tests/debugging.
- **Reproducibility**: seed Python/NumPy/PyTorch (and CUDA), note that
  some ops remain nondeterministic unless deterministic algorithms are
  forced (at a speed cost) — record which choice a run made, plus data
  version and config, alongside results.
- **Shapes in the open**: annotate forward inputs/outputs with shapes
  (`# (B, T, C)`), assert at module boundaries during development, and be
  suspicious of broadcasting — it rarely errors, it just computes the
  wrong thing.

## Model structure

Build layers in `__init__`, compose in `forward`; no layer creation inside
`forward` (parameters won't register). Initialize deliberately where the
default is wrong for the architecture. Keep data preprocessing out of the
model unless it must ship with it — and then version it with the model.

## Training loop essentials

```python
model.train()
for x, y in loader:
    x, y = x.to(device), y.to(device)
    optimizer.zero_grad(set_to_none=True)
    loss = criterion(model(x), y)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step()
    scheduler.step()  # if per-step schedule
```

- `zero_grad` every iteration; forgetting it accumulates silently.
- Validation under `model.eval()` + `torch.no_grad()` (or `inference_mode`
  for pure inference). Forgetting `eval()` leaves dropout/batchnorm in
  train behaviour — a classic "val loss looks haunted" bug. Restore
  `train()` afterwards.
- `.item()` only for logging, after `backward()`; calling it in the graph
  path detaches what you meant to differentiate. Avoid in-place ops on
  tensors autograd needs.
- Log loss components, learning rate, and gradient norms — a single scalar
  loss hides which term exploded. Check for NaN early and stop with
  context rather than training on garbage.

## Data pipeline

- Dataset returns tensors (or a `collate_fn` pads variable lengths and
  returns masks); transforms that differ train vs eval are explicit.
- DataLoader: `num_workers > 0` and `pin_memory` on CUDA, `persistent_workers`
  for long runs, shuffle train only. Worker seeding matters for
  augmentation reproducibility. If GPU utilization sawtooths, the loader
  is the bottleneck — profile before enlarging the model.
- Split data before augmentation to prevent leakage; keep a truly held-out
  test set untouched during tuning.

## Checkpointing

Save `state_dict`s (model, optimizer, scheduler, scaler), epoch/step, and
config — weights alone can't resume training. Load with `map_location` for
device portability, and treat checkpoint files as untrusted input
(prefer `weights_only=True` loading where supported).

## Performance, in order

Mixed precision (`autocast` + `GradScaler` on CUDA) → larger batches with
LR adjustment → `torch.compile` (measure; compile time and graph breaks
can eat the win) → gradient checkpointing when memory-bound (trades
compute for memory) → distributed training. Change one thing at a time
and re-measure throughput and loss curve; speed that changes the math is
a different experiment.

## Pitfalls

- Evaluating in train mode; training in eval mode.
- Moving the model to device inside the batch loop.
- Learning-rate schedule stepped per epoch when configured per step.
- Overfitting a smoke test: first overfit one batch to prove the loop can
  learn at all.

## Verification gate

- [ ] One-batch overfit test passes; shapes asserted at boundaries.
- [ ] Train/eval modes and no-grad contexts correct; seeds/config logged.
- [ ] Checkpoint resumes mid-run and reproduces the next steps.
- [ ] Throughput/loss measured before and after any performance change.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
