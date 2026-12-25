# Phase 5 Playbook: Open Archival Release & Ecosystem Impact (Optional)

Load this reference **only** when the user explicitly decides to publish a completed study.

---

## 1. Pre-Publication Audit Gate (`audit-release`)

Before flipping a repository public or pushing to a public remote:
1. Run `uv run scripts/research_cli.py audit-release --lab-dir <dir> --output /tmp/audit.json` and fix every `FAIL`.
2. Inspect `git log -p` (or scrub history if the repo previously contained API keys, internal hostnames, private file paths, or unapproved drafts).
3. Verify all unit tests and `formal/verify_all.sh` pass on a clean checkout.
4. Keep claims 100% faithful to saved receipts—never omit negative trade-offs or finite-$N$ uncertainty.

---

## 2. Archival DOI & Google Scholar Indexing (Zenodo)

- **Critical Google Scholar nuance:** Zenodo releases auto-mirrored from GitHub only archive a `.zip` source tarball; Google Scholar indexes **standalone PDF files**, not PDFs buried inside `.zip` archives.
- **Best Practice:**
  1. Connect GitHub release `v1.0.0` to Zenodo to mint the evergreen **Concept DOI**.
  2. Upload the compiled standalone PDF as `v1.0.1` (New Version on the same Zenodo record) so the **Concept DOI always resolves to the standalone PDF** with proper author/title/publication-date metadata for Google Scholar crawlers.
  3. **Immutability rule:** Never assume files can be edited after clicking Publish on Zenodo; double-check PDF visually before publishing, and keep the repo's matching `v1.0.1` PDF byte-identical.

---

## 3. arXiv Submission & Targeted Endorsement Outreach

1. **Tarball hygiene:** Bundle `main.tex` + referenced figures at tarball root, add `\pdfoutput=1` in the first 5 lines of `main.tex`, compile cleanly in an isolated temp dir with zero missing files or errors.
2. **Endorsement ethics & yield:**
   - **Never mass-email.** Cap outreach strictly at **$\le 6$ carefully selected, non-overlapping researchers**.
   - **Verify eligibility on arXiv API** (`export.arxiv.org/api/query`): confirm the candidate has multiple papers in the exact target category (e.g., `cs.LG`) submitted within the 3-month to 5-year endorsement window.
   - **Verify live current email** from a recent (last 12 months) paper HTML/PDF to prevent bounces from outdated affiliations.
   - **Account for regional calendars:** Mix geographic regions / active PhD & postdoc first-authors (who read email more reliably than overloaded senior faculty and avoid simultaneous regional holiday blackouts).
   - **Personalize every note (<150 words):** Cite the exact paper/arXiv ID where your work connects, include the direct endorsement link, Zenodo DOI PDF, and open code repo.
   - **Confirm recipient, subject, and body with the user before sending via `gmail`.** Check `from:mailer-daemon` immediately after sending to catch bounces early.

---

## 4. Upstream Open-Source Contributions (PR / Discussion Hygiene)

When contributing findings back to upstream repositories (e.g., `llama.cpp`, PyTorch, transformers):
1. Read upstream `CONTRIBUTING.md`, `AGENTS.md`, and `.github/pull_request_template.md` **verbatim** before opening anything.
2. Keep upstream documentation/code strictly neutral and technical—**zero personal promotion or paper links inside upstream docs** (place technical motivation/DOI references only in the PR description's background section).
3. Respect ASCII-only rules, commit trailers (e.g., `Assisted-by:`), and truthful AI-usage disclosure if required by the project.
4. Ask explicit user confirmation before committing, pushing, or opening any upstream PR/comment, and never spam maintainers after submission.
