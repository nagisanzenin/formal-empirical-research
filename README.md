# `formal-empirical-research`

> **Closed-Loop Formal-Empirical Scientific Research Skill for AI Coding Agents**  
> Distilled from [`nagi-quant-theory`](https://github.com/nagisanzenin/nagi-quant-theory) (DOI: [`10.5281/zenodo.25604534`](https://doi.org/10.5281/zenodo.25604534) — 17 controlled experiments, 12 Empirical Boundary Laws, 12 pure Lean 4.37.1 proof pillars / 136 theorems / `0 sorry`).  
> **Author:** Duong Quan (`nagisanzenin`) · **License:** Apache-2.0

A reusable, progressive-disclosure Agent Skill + stdlib Python CLI + Lean 4 / LaTeX templates that turns any compatible AI agent (**Antigravity**, **Claude Code**, **Codex**, **Gemini CLI**, **OpenCode**) into a disciplined formal-empirical research collaborator.

---

## Why This Skill Exists

Most agent-driven research loops fail in three predictable ways:
1. **Proxy hacking & Simpson's Paradox:** Optimizing one aggregate metric while silently breaking out-of-distribution or edge/control behavior.
2. **Expensive heuristic churn:** Burning compute budgets on ideas whose failure modes are algebraically inevitable, then discarding negative results so the next run repeats them.
3. **Statistical self-deception:** Declaring victory or defeat on benchmark deltas that sit well inside finite-$N$ variance (or shipping decorative "Lean theater" proofs disconnected from real experiments).

`formal-empirical-research` enforces a tight 6-phase closed loop that is **hard on spend & release gates** and **flexible during exploration**:

```mermaid
flowchart LR
  P0["Phase 0\nGround-Truth &\nMulti-Channel Contract"] --> P1["Phase 1\nFalsifiable Ledger\n(Kill Gates + Budget)"]
  P1 -->|Kill gate triggers| BL["Promote to\nBoundary Law"]
  BL --> P2["Phase 2\nMath-First Gate\n(Lean 4 / Numeric Proofs)"]
  P1 -->|Candidate passes| P2
  P2 --> P3["Phase 3\nDual-Oracle &\nCantelli Power Floor"]
  P3 -->|Iterate| P1
  P3 -->|Certified| P4["Phase 4\nLiving Monograph &\nRendered LaTeX PDF"]
  P4 -.->|Optional| P5["Phase 5\nOpen Release\n(Zenodo, arXiv, PRs)"]
```

---

## Repository Contents

```text
formal-empirical-research/
├── SKILL.md                           # Core progressive-disclosure protocol
├── scripts/
│   └── research_cli.py                # Stdlib-only Python CLI (`uv run`, JSON file outputs)
├── references/
│   ├── protocol-gates.md              # Detailed Phase 0-4 operational gates & checklists
│   ├── lean4-ordered-field.lean       # Zero-dependency Lean 4 OrderedField + QField boilerplate
│   ├── ml-systems-preset.md           # Optional preset for ML/GPU/quantization/inference research
│   ├── latex-monograph.tex            # 2-column archival LaTeX + TikZ figure template
│   └── publication-playbook.md        # Optional Phase 5 release, Zenodo DOI, arXiv & upstream PR guide
└── tests/
    └── test_research_cli.py           # End-to-end automated CLI test suite
```

---

## Installation

Clone once and symlink into your agent CLI skill directory (single source of truth, zero drift):

```bash
git clone https://github.com/nagisanzenin/formal-empirical-research.git ~/.local/share/formal-empirical-research

# Antigravity / Codex
mkdir -p ~/.agents/skills && ln -sfn ~/.local/share/formal-empirical-research ~/.agents/skills/formal-empirical-research

# Claude Code
mkdir -p ~/.claude/skills && ln -sfn ~/.local/share/formal-empirical-research ~/.claude/skills/formal-empirical-research

# Antigravity 2.0 / Gemini CLI
mkdir -p ~/.gemini/config/skills && ln -sfn ~/.local/share/formal-empirical-research ~/.gemini/config/skills/formal-empirical-research
```

---

## CLI Quick Reference (`scripts/research_cli.py`)

Zero third-party dependencies — run directly via `uv run`:

| Subcommand | What It Does |
|---|---|
| `init-lab` | Scaffolds `theory/` (4 living docs), `formal/`, `experiments/`, `paper/`, `tests/`, and `formal/verify_all.sh`. |
| `new-exp` | Registers experiment `E<NN>` with mandatory multi-channel metrics, fail-fast kill gate, and dollar budget cap. |
| `verify-lean` | Audits `.lean` files for forbidden `sorry`/`admit`/`axiom`, compiles with Lean 4, verifies `#print axioms`, writes receipts. |
| `power-floor` | Computes exact Cantelli failure bound, finite-$N$ saturation floor $\Delta_{\min}=\sqrt{\sigma^2/(Nr)}$, $N_{\min}$, and paired McNemar SE. |
| `audit-release` | Pre-publication gate scanning for leaked secrets/PII, `sorry`/custom axioms, missing receipts, and LaTeX overfull hboxes. |

### Run the Test Suite

```bash
uv run tests/test_research_cli.py
```

---

## License

Released under the [Apache-2.0 License](LICENSE).
