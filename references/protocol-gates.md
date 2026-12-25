# Operational Protocol & Gate Checklists (Phases 0–4)

Load this reference whenever designing a new research campaign, registering experiments, formalizing a mechanism, or auditing claims before writing a paper.

---

## Phase 0 — Ground-Truth Framing & Anti-Proxy Audit

Before running Experiment `E01`, lock these four items in writing:

1. **Exact Operational Target (No Moving Goalposts):**
   - What physical/deployment constraint governs feasibility? (e.g., byte ceiling, memory cap, latency budget, unmodified runtime format, thermodynamic or chemical constraint).
   - What is the **strongest credible baseline** evaluated under **identical** harness settings?
2. **Multi-Channel Evaluation Matrix (Anti-Simpson & Anti-Nullspace):**
   - Never rely on a single aggregate scalar. Define at least 3 orthogonal channels:
     - **In-distribution primary channel** (the main target task).
     - **Out-of-distribution / general-retention channel** (detects overfitting to calibration/training support).
     - **Edge / control / structural-invariant channel** (e.g., special control tokens, boundary conditions, conservation laws, schema validity, loop/crash rate).
3. **Prior-Art Grounding:**
   - Query `literature-search-openalex` and `literature-search-arxiv` for recent work (especially last 12–24 months) to avoid rediscovering solved problems and to identify sharp theoretical anchors to test or extend.
4. **Compute & Time Budget:**
   - Lock an explicit dollar cap and wall-clock limit before launching any paid run.

---

## Phase 1 — Falsifiable Experiment Ledger (`E01..En`)

Every experiment must be registered with `research_cli.py new-exp` before spending compute (`> $0`):

- **One primary hypothesis per run** (avoid bundling 5 confounded changes so failures remain diagnosable).
- **Pre-committed fail-fast kill gate:** Define the exact stopping threshold *before* viewing results (e.g., canary subset degradation, severe OOD regression, latency blowup, constraint violation).
- **Immutable JSON receipts:** Save raw per-item or per-channel metrics under `experiments/E<NN>_*.json`. Never overwrite prior receipts; append new versions (`E04b`, `E05`).
- **Negative-Result Promotion Rule:**
  - When a kill gate triggers, **halt compute immediately**.
  - Diagnose the root cause (data bug vs. harness mismatch vs. structural mathematical failure).
  - If structural, promote the discovery to a numbered **Empirical Boundary Law** in `theory/01_EMPIRICAL_SYNTHESIS.md` with exact numbers and failure conditions.

---

## Phase 2 — Math-First Gate & Anti-Theater Formalization

### When to Formalize in Lean 4
Activate Lean 4 formalization whenever:
- An experiment produces a counter-intuitive failure (e.g., lower proxy loss yet worse downstream performance).
- Two candidate mechanisms compete before an expensive compute run.
- You need an exact closed-form optimal hyperparameter, safety band, or dominance condition.

### Anti-Theater Quality Guard (Mandatory)
Every formal pillar MUST satisfy all 4 rules:
1. **Actionable link:** Each theorem directly drives an algorithmic change, sets a safety bound, or eliminates a dead-end branch.
2. **Zero-dependency core:** Use [`lean4-ordered-field.lean`](lean4-ordered-field.lean) so proofs compile in `< 5s` with zero external libraries, `0 sorry`, `0` custom axioms, and core axioms only (`propext`, `Classical.choice`, `Quot.sound`, or empty).
3. **Non-vacuity certification:** Prove an explicit computable rational instance (`QField`) with `0 != 1` so abstract `OrderedField` axioms cannot be vacuously inconsistent.
4. **Concrete empirical witnesses (`by decide`):** Include a zero-axiom integer/rational witness theorem instantiating your actual measured experimental constants.

### Purely Empirical Fallback
If a research step is genuinely non-algebraic (e.g., wet-lab measurements, black-box empirical protocol without clean algebraic abstraction), explicitly record `"Lean 4 skipped: purely empirical mechanism"` in `theory/00_UNIFIED_THEORY.md` and replace the formal gate with deterministic numerical/property unit tests (`tests/`).

---

## Phase 3 — Dual-Oracle Gate & Cantelli Power Check

Never declare a result solely on a fast surrogate or solely on an underpowered benchmark:

1. **Oracle 1 (High-SNR Internal/Distributional Signal):**
   - Continuous metric measured over a large held-out sample (e.g., multi-channel KL divergence, residual energy, conservation error, exact likelihood).
   - Require **channel-wise non-regression** (Pareto dominance across guarded channels) and verify no hidden scale/variance distortion.
2. **Oracle 2 (True End-to-End Execution):**
   - Paired comparison on the real target engine/harness under identical resource limits.
3. **Finite-$N$ Saturation Audit (`research_cli.py power-floor`):**
   - Compute Cantelli's failure upper bound $\mathrm{Fail}(\Delta, N) = \frac{\sigma^2 / N}{\sigma^2 / N + \Delta^2}$ and threshold $\Delta_{\min} = \sqrt{\sigma^2 / (N r)}$.
   - If `status == "SATURATION_FLOOR"`, **report the delta honestly as statistically unresolved noise**, explain the variance floor, and rely on Oracle 1 + secondary operational metrics (speed, failure/loop rate) rather than spinning noisy small-$N$ swings as breakthroughs.

---

## Phase 4 — Living Scientific Body & Monograph Discipline

Maintain four synchronized markdown documents under `theory/`:
- `00_UNIFIED_THEORY.md`: Formal theorems, pillar registry, and master problem formulation.
- `01_EMPIRICAL_SYNTHESIS.md`: Complete positive + negative ledger (`E01..En`) and numbered Empirical Boundary Laws.
- `02_ROADMAP.md`: Next highest-leverage falsifiable experiments ranked by expected gain per dollar/hour.
- `03_OPEN_PROBLEMS.md`: Explicit list of unresolved trade-offs (`P1..Pk`)—move items to *Resolved* only with verified proofs/receipts.

When rendering the LaTeX monograph (`paper/`):
- Compile twice with `pdflatex -interaction=nonstopmode -halt-on-error`.
- Enforce **0 overfull hboxes** and **0 hyperref warnings**.
- Rasterize every page (`pdftoppm -png -r 140`) and visually inspect every page for figure label overlaps, clipped margins, or stray markup.
- Run `citation-checker` to verify every citation's metadata and claim support.
