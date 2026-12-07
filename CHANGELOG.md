# Changelog

All notable changes to this skill.

## [0.1.2] - 2026-12-07

### Changed
- `check` is now **Level 1 only**: it returns PASS / WARN / FAIL per item (page, words, structure, keywords, numbers, task coverage, forbidden elements, COMAP header, page setup, font) and no longer prints a 0–100 total by default. A single number made a form-compliant but shallow abstract look "excellent".
- New `--review PATH` writes the **Level 2 worksheet**: six dimensions (research logic, model justification, result interpretation, evidence consistency, contribution, scientific expression), 1–5 each, every score requiring a quoted sentence.
- New docx structure checks: COMAP three-column header table, Letter page size, 1-inch margins, 12 pt Times New Roman.
- The old heuristic total is still available behind `--score`, explicitly labelled form-only.
- `SKILL.md`: added §0.5 two-level model; Steps 8/9 split into form check and quality review.
- `README.md`: two-level model section, directory-structure section, install rewritten around the git-free one-liner.
- `scripts/preview_page.py` now accepts a generated `.docx` as well as the draft JSON (the README already documented the docx form).\n- `references/checklist.md`: final routine now ends with the Level 2 worksheet.

### Removed
- "85 分通过 / 总分 100" wording across all docs.

## [0.1.1] - 2026-12-06

### Changed
- `install.ps1` / `install.sh`: git is now optional — when git is missing the installer downloads the GitHub archive instead (PowerShell `Invoke-WebRequest` + `Expand-Archive`, or `curl` + `unzip` / `python3 -m zipfile`).
- Installers auto-detect the skills directory (`$CLAUDE_CONFIG_DIR`, `~/.claude`, `~/.agents`, `~/.dsh`, `~/.cursor`, `~/.codex`), falling back to `~/.agents/skills/mcm-summary-sheet`.
- Re-running the one-liner overwrites the previous install, so it doubles as an updater.
- `README.md`: rewritten in a neutral tone, agent-agnostic install paths, FAQ removed; the one-liner is now the primary install method.

## [0.1.0] - 2026-12-06

### Added
- `SKILL.md`: five-block framework (background 10% / framework 10% / models & results 60% / validation 15% / conclusion 5%), per-block acceptance criteria, COMAP layout rules, 7-step workflow, 11-question pre-submit check, 8 common failure modes.
- `references/framework.md`: rationale, good-vs-bad abstract comparison, writing timeline, reusable AI prompt.
- `references/phrasebank.md`: 17 sentence patterns, placeholder template, 5 before/after rewrites, English micro-rules, full worked example.
- `references/checklist.md`: 11 questions, layout hard limits, result-consistency table template, final 30-minute routine.
- `scripts/make_summary.py`: `new` / `build` / `check` — COMAP-compliant docx builder (letter, 1in margins, 12pt Times New Roman, three-column header) and a 100-point linter (structure, quantitative density, model linkage, validation, language, compliance).
- `scripts/preview_page.py`: 96 dpi single-page simulation with `fill_ratio` and overflow measurement, for environments without Word or LibreOffice.
- `assets/example.json`: three-task worked example, scores 98/100.
- Installers for Windows (`install.ps1`) and macOS/Linux (`install.sh`).

### Notes
- Page-capacity calibration: a five-block abstract with 6pt paragraph spacing fits roughly 350–450 words on one page; the linter targets 350–480 words and flags an estimated overflow above 1.10 pages.
- All example figures are illustrative, not real competition results.
