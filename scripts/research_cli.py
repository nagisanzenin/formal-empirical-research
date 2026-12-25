#!/usr/bin/env python3
"""Stdlib-only CLI for the formal-empirical-research Agent Skill.

Subcommands:
  init-lab       Scaffold a formal-empirical research repository
  new-exp        Register an experiment with multi-channel metrics & kill gate
  verify-lean    Verify Lean 4 proof pillars (0 sorry, core axioms only)
  power-floor    Compute exact Cantelli finite-N benchmark saturation floor
  audit-release  Pre-publication secret, proof, receipt, and LaTeX audit

All subcommands write structured JSON output to --output and keep stdout concise.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

CORE_LEAN_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_LEAN_RE = re.compile(r"^\s*(sorry|admit|axiom)\b", re.MULTILINE)
AXIOM_LINE_RE = re.compile(r"depends on axioms:\s*\[([^\]]*)\]")
EXP_ID_RE = re.compile(r"^[A-Za-z0-9_-]{2,24}$")
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("github_pat", re.compile(r"\b(?:ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("huggingface_token", re.compile(r"\bhf_[A-Za-z0-9]{20,}\b")),
    ("openai_or_api_sk", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
TEXT_SUFFIXES = {
    ".md", ".txt", ".py", ".lean", ".sh", ".json", ".yaml", ".yml",
    ".toml", ".tex", ".bib", ".csv", ".tsv", ".env", ".cfg", ".ini",
}


def write_json_output(data: dict[str, Any], output_path: str) -> None:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=False)
        fh.write("\n")
    print(f"OK: wrote {out}")


def _write_if_missing(path: Path, content: str, created: list[str], skipped: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        skipped.append(str(path))
    else:
        path.write_text(content, encoding="utf-8")
        created.append(str(path))


def cmd_init_lab(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    name = args.project_name.strip()
    domain = args.domain.strip()
    if not name or not domain:
        print("Error: --project-name and --domain must be non-empty.", file=sys.stderr)
        return 1

    created: list[str] = []
    skipped: list[str] = []

    for rel in ["theory", "formal/receipts", "experiments", "paper", "tests", "src"]:
        (root / rel).mkdir(parents=True, exist_ok=True)

    today = dt.date.today().isoformat()

    _write_if_missing(
        root / "theory/00_UNIFIED_THEORY.md",
        f"# Unified Theory — {name}\n\n"
        f"- **Domain:** `{domain}`\n"
        f"- **Initialized:** {today}\n\n"
        "## Master Problem Formulation\n\n"
        "Define the hard operational constraints, multi-channel objective, and invariants here.\n\n"
        "## Formal Pillar Registry\n\n"
        "| Pillar | Lean 4 Module | Theorems | `sorry` | Custom Axioms | Core Content |\n"
        "|---|---|---:|---:|---:|---|\n",
        created,
        skipped,
    )
    _write_if_missing(
        root / "theory/01_EMPIRICAL_SYNTHESIS.md",
        f"# Empirical Synthesis & Boundary Laws — {name}\n\n"
        "## Empirical Boundary Laws (Negative & Positive)\n\n"
        "_Promote every verified fail-fast failure into a numbered Boundary Law with receipt ID and root cause._\n",
        created,
        skipped,
    )
    _write_if_missing(
        root / "theory/02_ROADMAP.md",
        f"# Falsifiable Research Roadmap — {name}\n\n"
        "Rank next experiments by expected information gain per dollar and wall-clock hour.\n",
        created,
        skipped,
    )
    _write_if_missing(
        root / "theory/03_OPEN_PROBLEMS.md",
        f"# Open Mathematical & Empirical Problems — {name}\n\n"
        "## Resolved Problems\n\n"
        "## Active Open Problems\n",
        created,
        skipped,
    )
    _write_if_missing(
        root / "experiments/INDEX.md",
        f"# Experiment Ledger — {name}\n\n"
        "| ID | Budget ($) | Channels | Kill Gate | Hypothesis | Receipt |\n"
        "|---|---:|---|---|---|---|\n",
        created,
        skipped,
    )

    verify_sh = root / "formal/verify_all.sh"
    _write_if_missing(
        verify_sh,
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        'ROOT="$(cd "$(dirname "$0")/.." && pwd)"\n'
        'LEAN_BIN="${LEAN_BIN:-lean}"\n'
        'mkdir -p "$ROOT/formal/receipts"\n'
        'shopt -s nullglob\n'
        'FILES=("$ROOT"/formal/Pillar*.lean)\n'
        'if [ ${#FILES[@]} -eq 0 ]; then\n'
        '  echo "No Pillar*.lean files found in $ROOT/formal" >&2\n'
        "  exit 1\n"
        "fi\n"
        'for fpath in "${FILES[@]}"; do\n'
        '  base="$(basename "$fpath" .lean)"\n'
        '  rpath="$ROOT/formal/receipts/${base}_receipt.txt"\n'
        "  if grep -En '^\\s*(sorry|admit|axiom)\\b' \"$fpath\"; then\n"
        '    echo "FAIL: forbidden sorry/admit/axiom in $fpath" >&2\n'
        "    exit 1\n"
        "  fi\n"
        "  {\n"
        '    echo "=== LEAN VERSION ==="\n'
        '    "$LEAN_BIN" --version\n'
        '    echo "=== TARGET FILE ==="\n'
        '    echo "formal/${base}.lean"\n'
        '    echo "=== COMPILE & AXIOM AUDIT ==="\n'
        '    "$LEAN_BIN" "$fpath" 2>&1\n'
        '    echo "=== EXIT CODE: 0 ==="\n'
        '  } > "$rpath"\n'
        "  if grep -qiE 'sorryAx|error:' \"$rpath\"; then\n"
        '    echo "FAIL: error or sorryAx in $rpath" >&2\n'
        '    cat "$rpath" >&2\n'
        "    exit 1\n"
        "  fi\n"
        '  echo "PASS: formal/${base}.lean -> formal/receipts/${base}_receipt.txt"\n'
        "done\n"
        'echo "ALL PILLARS VERIFIED CLEANLY (0 sorry, 0 custom axioms)."\n',
        created,
        skipped,
    )
    verify_sh.chmod(0o755)

    manifest = {
        "command": "init-lab",
        "project_name": name,
        "domain": domain,
        "root_dir": str(root),
        "created_files": created,
        "skipped_existing_files": skipped,
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    write_json_output(manifest, args.output)
    return 0


def cmd_new_exp(args: argparse.Namespace) -> int:
    lab_dir = Path(args.lab_dir).resolve()
    exp_id = args.id.strip()
    if not EXP_ID_RE.match(exp_id):
        print(
            f"Error: invalid experiment id '{exp_id}'. Must match ^[A-Za-z0-9_-]{{2,24}}$.",
            file=sys.stderr,
        )
        return 1

    channels = [c.strip() for c in args.channels.split(",") if c.strip()]
    if len(channels) < 3:
        print(
            "Error: Multi-Channel Anti-Proxy Gate requires at least 3 distinct channels "
            "(e.g., in_dist, ood, control/edge). "
            f"Received {len(channels)}: {channels}",
            file=sys.stderr,
        )
        return 1
    if len(set(channels)) != len(channels):
        print(f"Error: duplicate channels in --channels: {channels}", file=sys.stderr)
        return 1

    if args.budget_usd < 0:
        print("Error: --budget-usd must be >= 0.", file=sys.stderr)
        return 1
    if not args.kill_gate.strip():
        print("Error: --kill-gate cannot be empty.", file=sys.stderr)
        return 1
    if not args.hypothesis.strip():
        print("Error: --hypothesis cannot be empty.", file=sys.stderr)
        return 1

    out_path = Path(args.output).resolve()
    if out_path.exists() and not args.force:
        print(
            f"Error: receipt {out_path} already exists (immutable ledger). "
            "Use a new experiment ID or pass --force explicitly.",
            file=sys.stderr,
        )
        return 1

    exp_record: dict[str, Any] = {
        "command": "new-exp",
        "id": exp_id,
        "status": "PLANNED",
        "hypothesis": args.hypothesis.strip(),
        "channels": channels,
        "kill_gate": args.kill_gate.strip(),
        "budget_usd_cap": round(float(args.budget_usd), 4),
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "results": None,
        "boundary_law_promoted": False,
    }
    write_json_output(exp_record, str(out_path))

    index_path = lab_dir / "experiments/INDEX.md"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    if not index_path.exists():
        index_path.write_text(
            "# Experiment Ledger\n\n"
            "| ID | Budget ($) | Channels | Kill Gate | Hypothesis | Receipt |\n"
            "|---|---:|---|---|---|---|\n",
            encoding="utf-8",
        )
    existing = index_path.read_text(encoding="utf-8")
    marker = f"| `{exp_id}` |"
    if marker not in existing:
        try:
            rel_receipt = str(out_path.relative_to(lab_dir))
        except ValueError:
            rel_receipt = str(out_path)
        def _esc(val: str) -> str:
            return val.replace("|", "/").replace("\n", " ")
        row = (
            f"| `{exp_id}` | {args.budget_usd:.2f} | {_esc(', '.join(channels))} "
            f"| {_esc(args.kill_gate.strip())} | {_esc(args.hypothesis.strip())} "
            f"| `{rel_receipt}` |\n"
        )
        with index_path.open("a", encoding="utf-8") as fh:
            fh.write(row)
    return 0


def _natural_key(path: Path) -> list[Any]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", path.name)]


def cmd_verify_lean(args: argparse.Namespace) -> int:
    formal_dir = Path(args.formal_dir).resolve()
    if not formal_dir.is_dir():
        print(f"Error: formal directory does not exist: {formal_dir}", file=sys.stderr)
        return 1

    lean_files = sorted(formal_dir.glob("*.lean"), key=_natural_key)
    if not lean_files:
        print(f"Error: no .lean files found in {formal_dir}", file=sys.stderr)
        return 1

    lean_bin = shutil.which(args.lean_bin) or (args.lean_bin if Path(args.lean_bin).is_file() else None)
    if not lean_bin:
        print(
            f"Error: Lean executable not found: '{args.lean_bin}'. "
            "Install Lean 4 or pass --lean-bin /path/to/lean.",
            file=sys.stderr,
        )
        return 1

    ver_proc = subprocess.run([lean_bin, "--version"], capture_output=True, text=True, check=False)
    lean_version = (ver_proc.stdout or ver_proc.stderr).strip()

    receipts_dir = formal_dir / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    all_passed = True

    for fpath in lean_files:
        src = fpath.read_text(encoding="utf-8")
        forbidden_hits = [m.group(0).strip() for m in FORBIDDEN_LEAN_RE.finditer(src)]
        entry: dict[str, Any] = {
            "file": fpath.name,
            "passed": False,
            "forbidden_keywords": forbidden_hits,
            "custom_axioms": [],
            "printed_theorems": 0,
            "exit_code": None,
            "receipt": None,
            "error": None,
        }
        if forbidden_hits:
            entry["error"] = f"Forbidden declaration(s) found: {forbidden_hits}"
            all_passed = False
            results.append(entry)
            continue

        proc = subprocess.run([lean_bin, str(fpath)], capture_output=True, text=True, check=False)
        combined = (proc.stdout + "\n" + proc.stderr).strip()
        entry["exit_code"] = proc.returncode

        custom_axioms: set[str] = set()
        printed = 0
        for line in combined.splitlines():
            if "does not depend on any axioms" in line:
                printed += 1
            m = AXIOM_LINE_RE.search(line)
            if m:
                printed += 1
                axioms = {a.strip() for a in m.group(1).split(",") if a.strip()}
                for ax in axioms:
                    if ax not in CORE_LEAN_AXIOMS:
                        custom_axioms.add(ax)

        entry["printed_theorems"] = printed
        entry["custom_axioms"] = sorted(custom_axioms)

        receipt_path = receipts_dir / f"{fpath.stem}_receipt.txt"
        receipt_body = (
            f"=== LEAN VERSION ===\n{lean_version}\n"
            f"=== TARGET FILE ===\nformal/{fpath.name}\n"
            f"=== COMPILE & AXIOM AUDIT ===\n{combined}\n"
            f"=== EXIT CODE: {proc.returncode} ===\n"
        )
        receipt_path.write_text(receipt_body, encoding="utf-8")
        entry["receipt"] = str(receipt_path)

        has_sorry_ax = "sorryAx" in combined
        if proc.returncode != 0 or has_sorry_ax or custom_axioms:
            entry["error"] = (
                f"Lean verification failed (rc={proc.returncode}, "
                f"sorryAx={has_sorry_ax}, custom_axioms={sorted(custom_axioms)})"
            )
            all_passed = False
        else:
            entry["passed"] = True

        results.append(entry)

    summary = {
        "command": "verify-lean",
        "formal_dir": str(formal_dir),
        "lean_version": lean_version,
        "all_passed": all_passed,
        "pillars_checked": len(results),
        "pillars_passed": sum(1 for r in results if r["passed"]),
        "total_printed_theorems": sum(r["printed_theorems"] for r in results),
        "results": results,
    }
    write_json_output(summary, args.output)
    return 0 if all_passed else 1


def cmd_power_floor(args: argparse.Namespace) -> int:
    delta = float(args.delta)
    variance = float(args.variance)
    n = int(args.sample_size)
    conf = float(args.confidence)

    if delta <= 0:
        print("Error: --delta must be > 0.", file=sys.stderr)
        return 1
    if variance <= 0:
        print("Error: --variance must be > 0.", file=sys.stderr)
        return 1
    if n <= 0:
        print("Error: --sample-size must be > 0.", file=sys.stderr)
        return 1
    if not (0.0 < conf < 1.0):
        print("Error: --confidence must be strictly between 0 and 1.", file=sys.stderr)
        return 1

    odds_r = (1.0 - conf) / conf
    var_mean = variance / n
    cantelli_fail_upper = var_mean / (var_mean + delta * delta)
    cantelli_win_lower = 1.0 - cantelli_fail_upper
    delta_min = math.sqrt(variance / (n * odds_r))
    n_min = math.ceil(variance / (delta * delta * odds_r))
    paired_se = math.sqrt(var_mean)
    snr_z = delta / paired_se
    in_saturation = (delta * delta * n * odds_r) < variance

    report = {
        "command": "power-floor",
        "inputs": {
            "delta": delta,
            "variance": variance,
            "sample_size": n,
            "target_confidence": conf,
            "confidence_odds_r": round(odds_r, 6),
        },
        "metrics": {
            "paired_se": round(paired_se, 6),
            "snr_delta_over_se": round(snr_z, 4),
            "delta_sq_times_n_times_r": round(delta * delta * n * odds_r, 6),
            "cantelli_fail_upper_bound": round(cantelli_fail_upper, 6),
            "cantelli_win_lower_bound": round(cantelli_win_lower, 6),
            "saturation_delta_min": round(delta_min, 6),
            "min_sample_size_n_required": n_min,
        },
        "status": "SATURATION_FLOOR" if in_saturation else "RESOLVABLE",
        "interpretation": (
            f"Delta={delta:.4f} is BELOW the finite-N Cantelli floor (Delta_min={delta_min:.4f} at N={n}, "
            f"target_conf={conf:.2f}). Need N>={n_min} to resolve statistically."
            if in_saturation
            else f"Delta={delta:.4f} CLEARS the finite-N Cantelli floor (Delta_min={delta_min:.4f} at N={n}, "
            f"cantelli_win>={cantelli_win_lower:.4f})."
        ),
    }
    write_json_output(report, args.output)
    return 0


def cmd_audit_release(args: argparse.Namespace) -> int:
    lab_dir = Path(args.lab_dir).resolve()
    if not lab_dir.is_dir():
        print(f"Error: lab directory does not exist: {lab_dir}", file=sys.stderr)
        return 1

    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    files_scanned = 0

    # Gate 1: Secret / token / key scan
    for dirpath, dirnames, filenames in os.walk(lab_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() not in TEXT_SUFFIXES and fname not in {"Dockerfile", "Makefile"}:
                continue
            try:
                if fpath.stat().st_size > 2_000_000:
                    continue
                text = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            files_scanned += 1
            rel = str(fpath.relative_to(lab_dir))
            for pat_name, pat in SECRET_PATTERNS:
                if pat.search(text):
                    blockers.append({
                        "gate": "secret_scan",
                        "file": rel,
                        "detail": f"Matched high-confidence secret pattern '{pat_name}'",
                    })

    # Gate 2: Lean 4 formal integrity
    formal_dir = lab_dir / "formal"
    lean_checked = 0
    if formal_dir.is_dir():
        for lf in sorted(formal_dir.glob("*.lean"), key=_natural_key):
            lean_checked += 1
            src = lf.read_text(encoding="utf-8", errors="ignore")
            hits = [m.group(0).strip() for m in FORBIDDEN_LEAN_RE.finditer(src)]
            if hits:
                blockers.append({
                    "gate": "lean_integrity",
                    "file": str(lf.relative_to(lab_dir)),
                    "detail": f"Forbidden Lean declaration(s): {hits}",
                })
            # Check matching receipt if receipts/ exists (supports both <stem>_receipt.txt and <prefix>_receipt.txt e.g. Pillar12_receipt.txt)
            receipt_candidates = [formal_dir / "receipts" / f"{lf.stem}_receipt.txt"]
            if "_" in lf.stem:
                receipt_candidates.append(formal_dir / "receipts" / f"{lf.stem.split('_', 1)[0]}_receipt.txt")
            receipt = next((p for p in receipt_candidates if p.exists()), None)
            if receipt is not None:
                rtxt = receipt.read_text(encoding="utf-8", errors="ignore")
                if "sorryAx" in rtxt or "error:" in rtxt.lower():
                    blockers.append({
                        "gate": "lean_receipt",
                        "file": str(receipt.relative_to(lab_dir)),
                        "detail": "Receipt contains sorryAx or error:",
                    })
            else:
                warnings.append({
                    "gate": "lean_receipt",
                    "file": str(lf.relative_to(lab_dir)),
                    "detail": "Missing matching receipt in formal/receipts/ (run verify-lean)",
                })

    # Gate 3: Experiment ledger receipt existence
    exp_dir = lab_dir / "experiments"
    index_file = exp_dir / "INDEX.md"
    indexed_exps: list[str] = []
    if index_file.is_file():
        idx_text = index_file.read_text(encoding="utf-8", errors="ignore")
        indexed_exps = re.findall(r"^\|\s*`([A-Za-z0-9_-]+)`\s*\|", idx_text, re.MULTILINE)
        json_files = [p.name for p in exp_dir.glob("*.json")]
        for eid in indexed_exps:
            if not any(jf.startswith(eid) for jf in json_files):
                blockers.append({
                    "gate": "experiment_receipt",
                    "file": "experiments/INDEX.md",
                    "detail": f"Experiment '{eid}' listed in INDEX.md has no matching experiments/{eid}*.json receipt",
                })

    # Gate 4: LaTeX log overfull / error hygiene
    paper_dir = lab_dir / "paper"
    latex_logs_checked = 0
    if paper_dir.is_dir():
        for logf in sorted(paper_dir.glob("*.log")):
            latex_logs_checked += 1
            ltxt = logf.read_text(encoding="utf-8", errors="ignore")
            overfull = re.findall(r"Overfull \\hbox.*", ltxt)
            if overfull:
                warnings.append({
                    "gate": "latex_hygiene",
                    "file": str(logf.relative_to(lab_dir)),
                    "detail": f"{len(overfull)} Overfull \\hbox warning(s) detected",
                })
            if "! LaTeX Error:" in ltxt:
                blockers.append({
                    "gate": "latex_hygiene",
                    "file": str(logf.relative_to(lab_dir)),
                    "detail": "LaTeX compilation error present in log",
                })

    passed = len(blockers) == 0
    report = {
        "command": "audit-release",
        "lab_dir": str(lab_dir),
        "passed": passed,
        "summary": {
            "files_scanned": files_scanned,
            "lean_files_checked": lean_checked,
            "indexed_experiments": len(indexed_exps),
            "latex_logs_checked": latex_logs_checked,
            "blocker_count": len(blockers),
            "warning_count": len(warnings),
        },
        "blockers": blockers,
        "warnings": warnings,
    }
    write_json_output(report, args.output)
    return 0 if passed else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="research_cli.py",
        description="Stdlib CLI for the formal-empirical-research Agent Skill.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-lab", help="Scaffold a research lab directory")
    p_init.add_argument("--dir", required=True, help="Target lab root directory")
    p_init.add_argument("--project-name", required=True, help="Human-readable project name")
    p_init.add_argument("--domain", required=True, help="Domain tag (e.g., ml-systems, biology, algorithms)")
    p_init.add_argument("--output", required=True, help="Output manifest JSON file path")

    p_exp = sub.add_parser("new-exp", help="Register a falsifiable experiment with multi-channel contract")
    p_exp.add_argument("--lab-dir", required=True, help="Lab root directory")
    p_exp.add_argument("--id", required=True, help="Experiment ID (e.g., E01)")
    p_exp.add_argument("--hypothesis", required=True, help="Falsifiable primary hypothesis")
    p_exp.add_argument("--channels", required=True, help="Comma-separated evaluation channels (min 3)")
    p_exp.add_argument("--kill-gate", required=True, help="Pre-committed fail-fast stop condition")
    p_exp.add_argument("--budget-usd", type=float, required=True, help="Maximum spend cap in USD (>= 0)")
    p_exp.add_argument("--force", action="store_true", help="Allow overwriting an existing receipt file")
    p_exp.add_argument("--output", required=True, help="Output experiment receipt JSON path")

    p_lean = sub.add_parser("verify-lean", help="Verify all Lean 4 files (0 sorry, core axioms only)")
    p_lean.add_argument("--formal-dir", required=True, help="Directory containing *.lean files")
    p_lean.add_argument("--lean-bin", required=True, help="Lean 4 executable name or absolute path")
    p_lean.add_argument("--output", required=True, help="Output verification summary JSON path")

    p_pow = sub.add_parser("power-floor", help="Compute finite-N Cantelli benchmark saturation floor")
    p_pow.add_argument("--delta", type=float, required=True, help="Expected true accuracy/metric advantage (> 0)")
    p_pow.add_argument("--variance", type=float, required=True, help="Per-item paired variance sigma^2 (> 0)")
    p_pow.add_argument("--sample-size", type=int, required=True, help="Number of paired samples N (> 0)")
    p_pow.add_argument("--confidence", type=float, required=True, help="Target Cantelli win certainty in (0, 1)")
    p_pow.add_argument("--output", required=True, help="Output power-floor JSON path")

    p_aud = sub.add_parser("audit-release", help="Run pre-publication secret, proof, receipt, and LaTeX audit")
    p_aud.add_argument("--lab-dir", required=True, help="Lab root directory to audit")
    p_aud.add_argument("--output", required=True, help="Output audit report JSON path")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    dispatch = {
        "init-lab": cmd_init_lab,
        "new-exp": cmd_new_exp,
        "verify-lean": cmd_verify_lean,
        "power-floor": cmd_power_floor,
        "audit-release": cmd_audit_release,
    }
    return dispatch[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
