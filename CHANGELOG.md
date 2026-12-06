# Changelog

All notable changes to this skill.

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
