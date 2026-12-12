# PyTorch patterns — deep reference

Companion to SKILL.md: device/reproducibility/shape discipline, module
structure, initialization, training/validation loops, data pipeline,
checkpointing, performance levers, idiom table, anti-patterns, debugging.

## Ground rules

**Device-agnostic.** `device = torch.device("cuda" if torch.cuda.is_available() else "cpu")`
(consider `mps` on Apple silicon); move model once before the loop, batches
with `.to(device, non_blocking=True)`. Hardcoded `.cuda()` breaks CPU CI,
debugging, and other people's machines. Never move data to GPU repeatedly
inside the loop beyond the batch transfer.

**Reproducibility.** Seed everything: `random`, `np.random`,
`torch.manual_seed`, `torch.cuda.manual_seed_all`; DataLoader workers via
`worker_init_fn` + generator. Deterministic algorithms
(`torch.use_deterministic_algorithms(True)`, `cudnn.deterministic=True`,
`cudnn.benchmark=False`) when exact repeatability matters — accept the speed
cost consciously; benchmark mode is fine for production training where
bitwise repeatability is not required. Record seed, versions, git SHA, and
config with every run/checkpoint.

**Explicit shapes.** Annotate tensor shapes at module boundaries
(`# x: (B, C, H, W)`), assert where cheap in development, and prefer
`einops`-style named rearrangement or comments over silent `view` magic.
Most PyTorch bugs are shape/broadcast bugs; a shape comment per transform
finds them at reading time.

## Model structure

Clean `nn.Module`: layers declared in `__init__`, computation in `forward`,
no layer creation inside `forward` (parameters would not register/train).
Group with `nn.Sequential` for straight-line stacks; named submodules for
branches. Buffers (`register_buffer`) for non-parameter state that must move
with `.to()` and save in `state_dict` (running stats, masks). Keep data
preprocessing that must ship with the model inside the module or a paired
transform — train/serve skew is a silent accuracy bug.

```python
class ImageClassifier(nn.Module):
    def __init__(self, num_classes: int, dropout: float = 0.3):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=3, padding=1), nn.BatchNorm2d(64),
            nn.ReLU(inplace=True), nn.MaxPool2d(2))          # (B,64,H/2,W/2)
        self.head = nn.Sequential(nn.Dropout(dropout),
                                  nn.Linear(64 * 16 * 16, num_classes))
    def forward(self, x):  # x: (B,3,32,32) -> (B,num_classes)
        return self.head(torch.flatten(self.features(x), 1))
```

**Initialization.** Explicit where defaults are wrong for the activation:
Kaiming/He for ReLU-family conv/linear (`nn.init.kaiming_normal_`),
Xavier/Glorot for tanh/sigmoid, zeros for biases, ones/zeros for BatchNorm
weight/bias. Apply via `model.apply(_init_weights)` checking module type.
Bad init shows as dead ReLUs or exploding early loss — check activation
statistics on one batch before a long run.

## Training loop

```python
model.train()
for epoch in range(epochs):
    for x, y in train_loader:
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
        optimizer.zero_grad(set_to_none=True)
        with torch.amp.autocast("cuda", enabled=scaler is not None):
            loss = criterion(model(x), y)
        scaler.scale(loss).backward()
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        scaler.step(optimizer); scaler.update()
        running += loss.item() * x.size(0)   # .item() only for logging
    scheduler.step()
```

Details that matter: `set_to_none=True` is faster and avoids stale-grad
accumulation; gradient clipping after `unscale_` (clip true norms, not
scaled); loss accumulation weighted by batch size (last batch is smaller);
`.item()` syncs GPU→CPU — log periodically, not every step, if profiling
shows stalls. Gradient accumulation for large effective batches: divide loss
by accumulation steps, step optimizer only on boundaries, mind BatchNorm
statistics under accumulation. LR schedule + warmup recorded in config;
optimizer param groups for weight-decay exclusions (biases/norm params
usually no decay).

**Validation:** `model.eval()` + `torch.no_grad()` (or `inference_mode()`),
aggregate metrics over the whole set (not mean of batch means unless batches
are equal), restore `model.train()` after. Forgetting `eval()` leaves
dropout/BatchNorm in train behaviour — validation numbers lie. Early stopping
on a validation metric with patience, restoring best weights, beats fixed
epochs when overfitting is the risk. Keep a held-out test set touched once.

## Data pipeline

Custom `Dataset` with type hints: `__len__`, `__getitem__` returning tensors
(or arrays converted in collate), paths/labels indexed once in `__init__`
(e.g. `list(Path(dir).glob(...))` + label mapping), expensive decode in
workers. Splits stratified and seeded; augmentation train-only; normalization
statistics computed on train split only (leakage otherwise).

DataLoader tuning: `batch_size` to GPU memory, `shuffle=True` train only,
`num_workers` ≈ CPU cores available (start 4, measure), `pin_memory=True`
for CUDA (faster host→device), `persistent_workers=True` for many epochs,
`drop_last` decision made deliberately (BatchNorm with final batch of 1).
Slow defaults (`num_workers=0`) starve the GPU — profile before buying a
bigger GPU.

Variable-length data: custom `collate_fn` pads to batch max
(`nn.utils.rnn.pad_sequence`), returns lengths/masks; sort/bucket by length
to reduce padding waste. Class imbalance: weighted sampler or loss weights,
chosen once and documented — not both blindly.

## Checkpointing

Save training state, not just weights, if resuming must be exact:
```python
torch.save({"epoch": epoch, "model": model.state_dict(),
            "optimizer": optimizer.state_dict(),
            "scheduler": scheduler.state_dict(),
            "scaler": scaler.state_dict(), "best_metric": best,
            "config": config}, path)
```
Load with `weights_only=True` where possible (secure loading; arbitrary
pickle in checkpoints is code execution — never load untrusted `.pt` files
without it). Save `state_dict`, not the whole model object (path/class
coupling). Keep best + last checkpoints, rotate old ones, write atomically
(temp file + rename) so a crash mid-save cannot corrupt the only copy.
Resume test: kill after epoch N, resume, confirm epoch/LR/metric continuity.

## Performance, in order

1. Data pipeline first (workers, pin memory, prefetch) — GPU idle is the
   commonest waste.
2. Mixed precision: `torch.amp.autocast` + `GradScaler("cuda")` for fp16;
   bf16 usually needs no scaler and is more stable where supported.
   ~2× speed/memory on tensor-core GPUs.
3. `torch.compile(model, mode=...)`: `default` safe, `reduce-overhead`
   faster (CUDA graphs; watch dynamic shapes), `max-autotune` fastest,
   slowest compile. Measure end-to-end; compile time must amortize.
4. Gradient checkpointing (`torch.utils.checkpoint`) for large models:
   recompute activations in backward, trade ~30% compute for large memory
   savings, enabling bigger batches/models.
5. Batch size / accumulation / channels-last / fused optimizers, each
   measured. Profile with `torch.profiler`; check memory with
   `torch.cuda.memory_summary()` / `max_memory_allocated()`. OOM playbook:
   reduce batch, enable checkpointing, AMP, gradient accumulation, check for
   retained graphs (storing loss tensors instead of `.item()` floats leaks
   memory every step).

Distributed (when single GPU is truly saturated): DDP over DataParallel;
sampler sharding, gradient sync, and checkpointing only from rank 0.

## Idiom table

| Idiom | Why |
|---|---|
| `model.train()` / `model.eval()` | dropout/BatchNorm behaviour |
| `torch.no_grad()` / `inference_mode()` | no graph for inference |
| `zero_grad(set_to_none=True)` | faster, cleaner grads |
| `.to(device)` once for model | device-agnostic |
| `torch.amp.autocast` | mixed precision speed/memory |
| `pin_memory=True` | faster CPU→GPU transfer |
| `torch.compile` (2.0+) | JIT speed, measured |
| `weights_only=True` | safe checkpoint loading |
| `torch.manual_seed` (+ friends) | reproducibility |
| gradient checkpointing | memory ↔ compute trade |

## Anti-patterns

- Validation without `eval()`/`no_grad()` (wrong metrics, wasted memory).
- In-place ops on tensors needed for backward (`x += 1` on a leaf/view) —
  autograd errors or silent wrong grads; use out-of-place.
- Moving model/data inside the loop repeatedly; `.item()` before backward.
- Saving whole model / only weights when resume is required; loading
  untrusted pickles.
- Accumulating loss tensors (graph retention → OOM); mean-of-batch-means
  metrics; augmentation/normalization leakage from validation data.
- Debugging by full training run: overfit one batch first (loss → ~0 proves
  capacity + pipeline), then scale. NaN loss: check LR, unscaled fp16
  overflow, log(0), bad labels, exploding grads (clip + inspect norms).

## Verification gate

- One-batch overfit passes; short run beats chance; eval metrics computed
  in eval mode.
- Same seed → same first-epoch loss (within deterministic settings).
- Checkpoint save → fresh process load → identical predictions; resume
  continues epoch/LR.
- CPU run of a smoke test passes (device-agnostic proof).
- Profiler snapshot shows GPU busy, data loading not the bottleneck (or
  known and accepted); peak memory recorded.
