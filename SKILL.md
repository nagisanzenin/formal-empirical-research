---
name: formal-empirical-research
description: >-
  Closed-loop formal-empirical scientific research protocol distilled from
  controlled SOTA experiments and machine-checked Lean 4 proofs. Enforces
  multi-channel anti-proxy evaluation, pre-committed fail-fast kill gates,
  negative-result Boundary Laws, Math-First Lean 4 formalization (with
  non-vacuity witnesses and numeric/test fallback for purely empirical domains),
  Dual-Oracle + finite-N Cantelli statistical power gating, living LaTeX
  monographs, and optional open archival release (Zenodo DOI, arXiv, upstream
  PRs). Use when running hypothesis-driven research, beating baselines/SOTA,
  formalizing failure modes, auditing statistical power, or preparing
  reproducible research releases.
license: Apache-2.0
---

# Formal-Empirical Scientific Research Protocol

## Overview

A domain-general, closed-loop scientific methodology that pairs **controlled empirical falsification** with **machine-checked mathematical proof** so compute budgets are never wasted on algebraically doomed heuristics and failures become durable scientific assets (*Empirical Boundary Laws*).

**Gate Philosophy (Hard on Spend & Release, Flexible on Exploration):**
- **Exploration (Phase 0):** Flexible; brainstorm freely, map prior art, surface hidden proxy risks early.
- **Compute Spend & Experimentation (Phase 1):** **Hard Gate.** Never burn cloud spend (`> $0`) without a registered multi-channel contract, spend cap, and pre-committed fail-fast kill gate.
- **Formalization (Phase 2):** **Adaptive Hard Gate.** Prefer zero-dependency Lean 4 (`0 sorry`, `0` custom axioms, computable `QField` non-vacuity) whenever an algebraic/structural mechanism is at stake. For purely empirical or non-algebraic domains, fall back explicitly to deterministic numerical/property unit tests and record why Lean 4 was skipped.
- **Claims & Release (Phases 3–5):** **Hard Gate.** Never claim a win on a single proxy metric or inside the finite-$N$ Cantelli noise floor; never publish without passing `audit-release`.

## Dependencies

Reference these installed skills directly instead of reimplementing their capabilities:
- **Prior Art & Literature (Phase 0):** `literature-search-openalex`, `literature-search-arxiv`, `paper-finder`, `paper-processing`.
- **Bibliography & Claim Verification (Phase 4):** `citation-checker`, `citation-check-viewer`.
- **Outreach (Phase 5, optional):** `gmail` (always confirm recipient, subject, and body with the user before sending).
- **Domain Modules:** Delegate domain-specific lookups or simulations to installed domain skills (e.g., chemistry, genomics, structural-biology, cloudflare) when working in those fields.

## Quick Start

Run the bundled stdlib Python CLI using `uv run` (every command writes structured JSON to `--output` and prints only a short status line):

```bash
SKILL_DIR="<path-to-this-skill>"

# 1. Scaffold a new research lab repository
uv run "$SKILL_DIR/scripts/research_cli.py" init-lab \
  --dir ./my-research-lab --project-name "my-study" --domain "ml-systems" \
  --output /tmp/init_manifest.json

# 2. Register an experiment with multi-channel metrics & fail-fast kill gate
uv run "$SKILL_DIR/scripts/research_cli.py" new-exp \
  --lab-dir ./my-research-lab --id E01 \
  --hypothesis "Regularized EIV debiasing removes OOD KL drift" \
  --channels "in_dist_kl,ood_kl,control_kl,end_to_end_acc" \
  --kill-gate "Stop if any channel regresses >2% or execution latency increases >15%" \
  --budget-usd 4.00 --output ./my-research-lab/experiments/E01_plan.json

# 3. Check whether a benchmark has enough N to resolve an expected gain Delta
uv run "$SKILL_DIR/scripts/research_cli.py" power-floor \
  --delta 0.025 --variance 0.085 --sample-size 200 --confidence 0.50 \
  --output /tmp/power_check.json

# 4. Audit all Lean 4 proof pillars (0 sorry, core axioms only)
uv run "$SKILL_DIR/scripts/research_cli.py" verify-lean \
  --formal-dir ./my-research-lab/formal --lean-bin lean \
  --output ./my-research-lab/formal/receipts/summary.json

# 5. Run pre-release security, receipt, and LaTeX hygiene audit
uv run "$SKILL_DIR/scripts/research_cli.py" audit-release \
  --lab-dir ./my-research-lab --output /tmp/release_audit.json
```

## Utility Scripts

All programmatic checks live in [`scripts/research_cli.py`](scripts/research_cli.py) (stdlib-only Python, zero external dependencies, invoked via `uv run`):

- `init-lab`: Creates `theory/` (`00_UNIFIED_THEORY.md`, `01_EMPIRICAL_SYNTHESIS.md`, `02_ROADMAP.md`, `03_OPEN_PROBLEMS.md`), `formal/`, `experiments/`, `paper/`, `tests/`, and `formal/verify_all.sh`.
- `new-exp`: Appends a structured experiment plan `E<NN>` to `experiments/INDEX.md` and saves an immutable JSON receipt with required `--channels`, `--kill-gate`, and `--budget-usd`.
- `verify-lean`: Scans `.lean` files for forbidden `sorry`/`admit`/`axiom`, executes Lean, audits `#print axioms`, writes per-pillar receipts to `formal/receipts/`, and exits `1` on any failure.
- `power-floor`: Computes the exact Cantelli failure upper bound $\frac{\sigma^2/N}{\sigma^2/N+\Delta^2}$, saturation threshold $\Delta_{\min}=\sqrt{\sigma^2/(Nr)}$, minimum required $N_{\min}$, and paired McNemar SE. Classifies `RESOLVABLE` vs `SATURATION_FLOOR`.
- `audit-release`: Blocks publication (`exit 1`) on secret/token/PII leaks, `sorry`/custom axioms, missing experiment JSON receipts, or LaTeX overfull hboxes in build logs.

## Workflow (6-Phase Closed Loop)

Load reference modules progressively only when entering the corresponding phase:

### Phase 0 — Ground-Truth Framing & Anti-Proxy Audit
1. Survey prior art with `literature-search-openalex` / `literature-search-arxiv` before writing code.
2. Lock two sentences: the **Hard Operational Contract** (exact runtime, size/cost/latency budget, real serving environment) and the **Multi-Channel Evaluation Matrix** (at least 3 orthogonal channels spanning in-distribution, out-of-distribution, and edge/control behavior).
3. Read [`references/protocol-gates.md`](references/protocol-gates.md). For AI/GPU/quantization/inference work, also load [`references/ml-systems-preset.md`](references/ml-systems-preset.md).

### Phase 1 — Falsifiable Experiment Ledger (`E01..En`)
1. Run `new-exp` before spending compute (`> $0`). Specify explicit dollar/time caps and a pre-committed kill gate.
2. Execute paired baselines under identical harnesses (same hardware, seed, decoding/timeout settings). Save raw JSON outputs as immutable receipts.
3. **Fail-Fast Boundary-Law Promotion:** When a kill gate triggers, halt the branch immediately, log the exact negative result in `theory/01_EMPIRICAL_SYNTHESIS.md`, promote the root cause to an **Empirical Boundary Law**, and report to the user before spending more.

### Phase 2 — Math-First Gate & Anti-Theater Formalization
1. Before a major compute sprint—or right after an unexpected failure—isolate the minimal algebraic or statistical mechanism causing the behavior.
2. **Anti-Theater Rule:** Never formalize trivial inequalities for theorem-count padding. Every formal theorem must either (a) derive an actionable design parameter/algorithm or (b) prove why a candidate approach is algebraically doomed.
3. Formalize in pure Lean 4 using [`references/lean4-ordered-field.lean`](references/lean4-ordered-field.lean) (zero Mathlib dependencies, explicit `QField` rational non-vacuity proof, concrete `by decide` empirical witnesses, `#print axioms` audit via `verify-lean`). If the domain is purely empirical/non-algebraic, write deterministic property/numerical unit tests instead and log the rationale in `theory/00_UNIFIED_THEORY.md`.

### Phase 3 — Dual-Oracle Iteration & Finite-$N$ Power Gate
1. Never promote a candidate on a single cheap proxy metric (Simpson's Paradox / proxy-hacking trap). Require simultaneous pass on:
   - **Oracle 1 (High-SNR Internal/Distributional):** Multi-channel continuous signal without regressing guarded channels or distorting calibration scale/variance.
   - **Oracle 2 (True End-to-End Execution):** Paired downstream benchmark/task evaluation under real deployment constraints.
2. Run `power-floor` before interpreting small benchmark deltas. If `status == "SATURATION_FLOOR"`, explicitly report the result as statistically unresolved noise rather than claiming a win or loss.

### Phase 4 — Living Scientific Body & Rendered LaTeX Monograph
1. Keep `theory/00_UNIFIED_THEORY.md`, `theory/01_EMPIRICAL_SYNTHESIS.md`, `theory/02_ROADMAP.md`, and `theory/03_OPEN_PROBLEMS.md` synchronized with every verified receipt.
2. Draft the formal report using [`references/latex-monograph.tex`](references/latex-monograph.tex), compile with `pdflatex`, enforce `0` overfull hboxes, rasterize every page with `pdftoppm`, and visually inspect all pages for label overlaps or clipping.
3. Run `citation-checker` before claiming bibliography accuracy.

### Phase 5 — Open Archival Release & Ecosystem Impact *(Optional Module)*
Activate only when the user wants to publish publicly. Read [`references/publication-playbook.md`](references/publication-playbook.md) and run `audit-release` first:
- Clean public GitHub release (zero leaked secrets, unit tests + Lean receipts green).
- Evergreen Zenodo Concept DOI with a **standalone PDF** on the latest version for Google Scholar indexing (never mutate a published DOI version).
- arXiv source tarball (`\pdfoutput=1`) and strictly targeted (`<= 6` personalized, eligibility-verified) peer endorsement outreach via `gmail` after user confirmation.
- Strictly compliant upstream PRs/discussions (neutral technical docs, repo `AGENTS.md` compliance, zero self-promotion inside upstream docs).

## Rate Limiting

`scripts/research_cli.py` is 100% offline and makes zero network requests. All external API calls (OpenAlex, arXiv, CrossRef, Gmail) delegate to the referenced skills above. When checking external APIs manually during Phase 5, respect documented limits (arXiv API $\le 1$ req / 3s; endorsement outreach $\le 6$ personalized non-overlapping researchers).

## Common Mistakes

1. **Single-Metric / Aggregate Proxy Blindness:** Celebrating an aggregate loss/KL/accuracy improvement while an unmonitored control or OOD channel silently explodes. *Fix:* Always lock a multi-channel matrix in Phase 0 and guard every channel.
2. **Lean Theater (Decorative Proofs):** Proving trivial bounds disconnected from real code or measurements. *Fix:* Require every theorem to map to an experiment receipt, a concrete `by decide` witness, or an implemented algorithmic change.
3. **Mistaking Noise for Signal (or Vice Versa) in the Saturation Zone:** Declaring victory or defeat on small deltas inside finite-$N$ variance. *Fix:* Run `power-floor` before every claim and pair continuous high-SNR diagnostics with execution benchmarks.
4. **Discarding Failed Experiments:** Deleting logs of failed hypotheses forces future sessions to repeat the same mistakes. *Fix:* Promote every verified failure to a numbered Boundary Law with its receipt preserved.
