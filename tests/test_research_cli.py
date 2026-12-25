#!/usr/bin/env python3
"""End-to-end automated validation suite for formal-empirical-research CLI & skill metadata."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = REPO_ROOT / "scripts/research_cli.py"
SKILL_MD = REPO_ROOT / "SKILL.md"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI_PATH), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestFormalEmpiricalResearchSkill(unittest.TestCase):
    def test_skill_frontmatter_and_structure(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        fm = text.split("---\n", 2)[1]
        self.assertIn("name: formal-empirical-research", fm)
        self.assertIn("description:", fm)
        self.assertLessEqual(len(fm), 1200)
        for heading in ["## Overview", "## Dependencies", "## Quick Start", "## Utility Scripts", "## Workflow", "## Rate Limiting", "## Common Mistakes"]:
            self.assertIn(heading, text)

    def test_power_floor_matches_e17_witnesses(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_math = Path(td) / "math500.json"
            p1 = run_cli(
                "power-floor",
                "--delta", "0.008",
                "--variance", "0.080",
                "--sample-size", "500",
                "--confidence", "0.50",
                "--output", str(out_math),
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)
            d1 = json.loads(out_math.read_text(encoding="utf-8"))
            self.assertEqual(d1["status"], "SATURATION_FLOOR")
            self.assertAlmostEqual(d1["metrics"]["delta_sq_times_n_times_r"], 0.032, places=6)
            self.assertEqual(d1["metrics"]["min_sample_size_n_required"], 1250)

            out_mmlu = Path(td) / "mmlu.json"
            p2 = run_cli(
                "power-floor",
                "--delta", "0.025",
                "--variance", "0.085",
                "--sample-size", "200",
                "--confidence", "0.50",
                "--output", str(out_mmlu),
            )
            self.assertEqual(p2.returncode, 0, p2.stderr)
            d2 = json.loads(out_mmlu.read_text(encoding="utf-8"))
            self.assertEqual(d2["status"], "RESOLVABLE")
            self.assertAlmostEqual(d2["metrics"]["delta_sq_times_n_times_r"], 0.125, places=6)

    def test_init_exp_verify_lean_and_audit_release_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "demo_lab"
            manifest = Path(td) / "manifest.json"
            p_init = run_cli(
                "init-lab",
                "--dir", str(root),
                "--project-name", "Demo Study",
                "--domain", "ml-systems",
                "--output", str(manifest),
            )
            self.assertEqual(p_init.returncode, 0, p_init.stderr)
            self.assertTrue((root / "theory/00_UNIFIED_THEORY.md").is_file())
            self.assertTrue((root / "formal/verify_all.sh").is_file())

            # Multi-channel gate blocks < 3 channels
            p_bad_exp = run_cli(
                "new-exp",
                "--lab-dir", str(root),
                "--id", "E01",
                "--hypothesis", "Single metric test",
                "--channels", "in_dist,ood",
                "--kill-gate", "Stop if regresses",
                "--budget-usd", "2.0",
                "--output", str(root / "experiments/E01_plan.json"),
            )
            self.assertEqual(p_bad_exp.returncode, 1)

            # Valid 4-channel experiment succeeds
            p_exp = run_cli(
                "new-exp",
                "--lab-dir", str(root),
                "--id", "E01",
                "--hypothesis", "Multi-channel test",
                "--channels", "math_kl,code_kl,control_kl,fineweb_kl",
                "--kill-gate", "Abort if any channel worsens >2%",
                "--budget-usd", "3.50",
                "--output", str(root / "experiments/E01_plan.json"),
            )
            self.assertEqual(p_exp.returncode, 0, p_exp.stderr)
            self.assertIn("`E01`", (root / "experiments/INDEX.md").read_text(encoding="utf-8"))

            # Mock lean binary to test verify-lean cleanly even without Lean installed on CI host
            mock_lean = Path(td) / "mock_lean.sh"
            mock_lean.write_text(
                "#!/usr/bin/env bash\n"
                'if [ "${1:-}" = "--version" ]; then echo "Lean (mock 4.37.1)"; exit 0; fi\n'
                "echo \"'Demo.thm1' depends on axioms: [propext]\"\n",
                encoding="utf-8",
            )
            mock_lean.chmod(mock_lean.stat().st_mode | stat.S_IEXEC)

            # Clean pillar passes verify-lean
            pillar = root / "formal/Pillar1_Demo.lean"
            pillar.write_text("theorem thm1 : True := trivial\n#print axioms thm1\n", encoding="utf-8")
            lean_out = Path(td) / "lean_summary.json"
            p_lean = run_cli(
                "verify-lean",
                "--formal-dir", str(root / "formal"),
                "--lean-bin", str(mock_lean),
                "--output", str(lean_out),
            )
            self.assertEqual(p_lean.returncode, 0, p_lean.stderr)
            ld = json.loads(lean_out.read_text(encoding="utf-8"))
            self.assertTrue(ld["all_passed"])
            self.assertEqual(ld["pillars_passed"], 1)

            # Clean lab passes audit-release
            audit_ok = Path(td) / "audit_ok.json"
            p_aud_ok = run_cli("audit-release", "--lab-dir", str(root), "--output", str(audit_ok))
            self.assertEqual(p_aud_ok.returncode, 0, p_aud_ok.stderr)
            self.assertTrue(json.loads(audit_ok.read_text(encoding="utf-8"))["passed"])

            # Inject sorry + synthetic fake token (constructed dynamically so static scanners don't flag test source) -> audit-release MUST fail with 2 blockers
            pillar.write_text("theorem bad : True := by\n  sorry\n", encoding="utf-8")
            synthetic_tok = "hf_" + ("x" * 30)
            (root / "src/leak.py").write_text(f'TOKEN = "{synthetic_tok}"\n', encoding="utf-8")
            audit_fail = Path(td) / "audit_fail.json"
            p_aud_fail = run_cli("audit-release", "--lab-dir", str(root), "--output", str(audit_fail))
            self.assertEqual(p_aud_fail.returncode, 1)
            af = json.loads(audit_fail.read_text(encoding="utf-8"))
            self.assertFalse(af["passed"])
            gates = {b["gate"] for b in af["blockers"]}
            self.assertIn("lean_integrity", gates)
            self.assertIn("secret_scan", gates)


if __name__ == "__main__":
    unittest.main(verbosity=2)
