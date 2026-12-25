# ML / GPU Systems Research Preset

Load this preset alongside [`protocol-gates.md`](protocol-gates.md) when working on LLM training, post-training quantization, inference engines, pruning, speculative decoding, or GPU kernel optimization.

---

## 1. Mandatory 5-Channel Evaluation Matrix

Never evaluate a model modification on plain-text perplexity (`WikiText` / `FineWeb`) alone. Lock all five channels from Experiment `E01`:

1. **Reasoning / Math** (multi-step chains sensitive to compounding per-token flips).
2. **Code / Formal Syntax** (exact execution tests like HumanEval / unit tests).
3. **General / STEM Knowledge** (broad OOD discrimination like MMLU-Pro).
4. **Native Chat & Control-Token Channel** (special control delimiters like `<|im_start|>`, `<|end|>`, `</think>`, tool-call JSON under the real serving template such as `--jinja`).
5. **Plain-Text / Calibration-Retention Channel** (detects narrow support overfitting and Errors-in-Variables logit attenuation).

## 2. Hard Telemetry to Record on Every Run

Alongside accuracy and held-out KL/loss, log these four silent failure detectors on every paired arm:
- **Mean & p90 output token length** (detects Forward-KL logit-scale shrinkage $\beta^\star < 1$ inflating thinking length).
- **Truncation rate** (`finish_reason == "length"` — never let container timeouts or mismatched `max_tokens` corrupt paired comparisons).
- **Loop / degeneration rate** (n-gram repetition collapse).
- **Wall-clock latency / throughput** (tokens/s and end-to-end seconds on the exact serving engine).

## 3. Cloud GPU Hygiene & Budget Discipline

- **Server-side bounds:** Always set hard container timeouts with generous headroom above expected completion so jobs never truncate mid-benchmark, and run long jobs detached so network drops cannot orphan billing.
- **Bit-exact local parity first:** Before burning GPU dollars on a 30B+ run, verify numerical/format parity (`0.0` diff vs. reference codec, exact top-1 logit match on synthetic/small models) locally on CPU/small GPU.
- **Fail-fast canary:** Run a cheap 5–15% paired canary (`64`–`128` prompts) + multi-channel KL check before launching a full `1,000+`-prompt suite.
- **Sharded parallel eval:** Fan out independent evaluation shards across parallel workers to cut wall-clock time without increasing GPU-seconds.

## 4. Classic Traps to Guard Against

- **Nullspace Explosion:** Calibrating second-order statistics (`H = X^T X`) without native chat/control tokens leaves control subspaces unmeasured (`0` Hessian energy), causing multi-fold KL spikes during serving.
- **Forward-KL Shrinkage ($\beta^\star = v / (v + s) < 1$):** Unconstrained Forward-KL distillation lowers aggregate KL by flattening logit scale, inflating CoT length and truncations. Guard logit norm / Top-2 margin or consider mode-seeking objectives.
- **Errors-in-Variables (EIV) Attenuation:** Regressing weights on noisy upstream quantized activations contracts slope on OOD inputs; consider regularized EIV debiasing ($\alpha^\star \in (0,1)$) or zero-byte FP32 norm variance matching.
- **Donor Asymmetry:** Upgrading saturated low-parameter tensors paid by downgrading massive mid-layer FFN/MLP tensors causes asymmetric OOD regression.
