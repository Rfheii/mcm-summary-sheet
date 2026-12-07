#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MCM/ICM Summary Sheet builder & checker.

Usage:
    python make_summary.py build draft.json -o Summary_Sheet.docx
    python make_summary.py check Summary_Sheet.docx
    python make_summary.py check Summary_Sheet.docx --review review.md
    python make_summary.py check Summary_Sheet.docx --strict --json report.json
    python make_summary.py new -o draft.json

`check` is Level 1 only (form compliance: page, words, structure, header,
numbers, forbidden elements). It cannot judge research quality; `--review`
writes the Level 2 worksheet that a human or the agent must fill in.

JSON schema:
{
  "year": "2027",
  "contest": "MCM/ICM",
  "problem": "B",
  "control_number": "1234567",
  "title": "Paper title",
  "summary": ["paragraph 1", "paragraph 2", ...],   # or "paragraphs"
  "keywords": ["kw1", "kw2", "kw3"]
}
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

FONT = "Times New Roman"
EA_FONT = "宋体"
BODY_PT = 12


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _set_run(run, *, size=BODY_PT, bold=False, italic=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), FONT)
    rfonts.set(qn("w:hAnsi"), FONT)
    rfonts.set(qn("w:eastAsia"), EA_FONT)
    rfonts.set(qn("w:cs"), FONT)


def _set_cell_border(cell, **kwargs):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "bottom", "left", "right"):
        if edge in kwargs:
            spec = kwargs[edge]
            el = borders.find(qn(f"w:{edge}"))
            if el is None:
                el = OxmlElement(f"w:{edge}")
                borders.append(el)
            for key in ("sz", "val", "color", "space"):
                if key in spec:
                    el.set(qn(f"w:{key}"), str(spec[key]))


def _table_borders(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    for edge in ("left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def _fixed_layout(table, widths_in):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for row in table.rows:
        for idx, width in enumerate(widths_in):
            row.cells[idx].width = Inches(width)


def _cell_text(cell, label, value, label_pt=9, value_pt=14):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2)
    _set_run(p1.add_run(label), size=label_pt, bold=True)

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    _set_run(p2.add_run(value), size=value_pt, bold=True)


def normalize_payload(payload: dict) -> dict:
    year = str(payload.get("year") or datetime.now().year)
    contest = str(payload.get("contest") or "MCM/ICM")
    problem = str(payload.get("problem") or "A").strip().upper()[:1]
    control = str(payload.get("control_number") or "1111111")
    title = str(payload.get("title") or "").strip()

    summary = payload.get("summary", payload.get("paragraphs", ""))
    if isinstance(summary, str):
        paras = [p.strip() for p in re.split(r"\n\s*\n", summary) if p.strip()]
    else:
        paras = [str(p).strip() for p in summary if str(p).strip()]

    kws = payload.get("keywords") or []
    if isinstance(kws, str):
        kws = [k.strip() for k in re.split(r"[;,]", kws) if k.strip()]
    return {
        "year": year,
        "contest": contest,
        "problem": problem,
        "control_number": control,
        "title": title,
        "summary": paras,
        "keywords": [str(k) for k in kws],
    }


# --------------------------------------------------------------------------- #
# build
# --------------------------------------------------------------------------- #
def build_docx(payload: dict, out_path: Path) -> Path:
    data = normalize_payload(payload)
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_PT)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), EA_FONT)
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE

    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(1)
    sec.right_margin = Inches(1)
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    sec.header_distance = Inches(0.5)
    sec.footer_distance = Inches(0.5)

    # --- COMAP header table ---
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _table_borders(table)
    _fixed_layout(table, (2.15, 2.2, 2.15))

    left, mid, right = table.rows[0].cells
    _cell_text(left, "Problem Chosen", data["problem"])
    _cell_text(mid, data["year"], data["contest"] + "\n", label_pt=9, value_pt=10)
    # middle cell: year / contest / Summary Sheet stacked
    mid.paragraphs[1]._element.getparent().remove(mid.paragraphs[1]._element)
    p = mid.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    _set_run(p.add_run(data["contest"]), size=10, bold=True)
    p2 = mid.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    _set_run(p2.add_run("Summary Sheet"), size=BODY_PT, bold=True)
    _cell_text(right, "Team Control Number", data["control_number"])

    # --- title ---
    if data["title"]:
        tp = doc.add_paragraph()
        tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        tp.paragraph_format.space_before = Pt(14)
        tp.paragraph_format.space_after = Pt(4)
        _set_run(tp.add_run(data["title"]), size=13, bold=True)

    # --- summary label ---
    sp = doc.add_paragraph()
    sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sp.paragraph_format.space_before = Pt(6)
    sp.paragraph_format.space_after = Pt(6)
    _set_run(sp.add_run("Summary"), size=BODY_PT, bold=True)

    # --- body ---
    for para in data["summary"]:
        bp = doc.add_paragraph()
        bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        bp.paragraph_format.first_line_indent = Inches(0)
        bp.paragraph_format.space_before = Pt(0)
        bp.paragraph_format.space_after = Pt(6)
        bp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        _set_run(bp.add_run(para), size=BODY_PT)

    # --- keywords ---
    if data["keywords"]:
        kp = doc.add_paragraph()
        kp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        kp.paragraph_format.space_before = Pt(4)
        kp.paragraph_format.space_after = Pt(0)
        _set_run(kp.add_run("Keywords: "), size=BODY_PT, bold=True)
        _set_run(kp.add_run("; ".join(data["keywords"]) + "."), size=BODY_PT)

    doc.core_properties.title = data["title"]
    doc.core_properties.author = "MCM/ICM Team"
    # NOTE: core properties are capped at 255 chars, so no JSON metadata is stored.
    # `check` reconstructs body paragraphs by skipping everything before the "Summary" label.

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    return out_path


# --------------------------------------------------------------------------- #
# analysis
# --------------------------------------------------------------------------- #
VAGUE = [
    "high accuracy", "high precision", "high performance", "good performance",
    "excellent", "perfect", "obviously", "clearly", "very important", "quite ",
    "remarkable", "significantly better", "all situations", "always works",
    "best model", "satisfactory results", "good effect", "ideal result",
    "certain reference value", "relatively good",
]
LINKERS = [
    "building upon", "based on the results", "using the predicted",
    "as input", "further analysis", "incorporating", "combining",
    "then we", "in turn", "which are then", "subsequent", "this provides",
    "these estimates", "the resulting",
]
VALIDATION = [
    "sensitivity", "validat", "robust", "cross-validation", "uncertainty",
    "confidence interval", "scenario", "out-of-sample", "hold-out", "held-out",
]
CONCLUSION = ["recommend", "suggest", "implication", "policy", "decision", "should", "prioritiz"]
FORBIDDEN = [
    (r"\$", "LaTeX/equation symbol $"),
    (r"\\frac|\\sum|\\int", "LaTeX equation command"),
    (r"\bFigure\s*\d", "figure reference"),
    (r"\bTable\s*\d", "table reference"),
    (r"\[\d+\]", "citation number"),
    (r"\\cite", "citation command"),
]


def _sentences(text: str):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


LABEL_NUM = re.compile(
    r"(?i)\b(task|figure|fig\.|table|eq\.?|equation|problem|scenario|step|section|appendix)\s*\(?\d+\)?"
)


def _numbers(text: str):
    """Numeric evidence, ignoring labels such as Task 1 / Figure 3 / Eq. (2)."""
    cleaned = LABEL_NUM.sub(" ", text)
    return re.findall(r"(?<![\w.])\d+(?:[.,]\d+)?\s*%?", cleaned)


def analyze(texts, keywords=None, meta=None) -> dict:
    paras = [t for t in texts if t.strip()]
    body = "\n\n".join(paras)
    words = len(body.split())
    nums = _numbers(body)

    task_idx = [i for i, p in enumerate(paras) if re.search(r"\b(for task|task\s*\d|problem\s*\d)", p, re.I)]
    task_paras = [paras[i] for i in task_idx]
    task_with_num = [p for p in task_paras if _numbers(p)]

    low = body.lower()
    first = (paras[0].lower() if paras else "")
    has_bg = bool(
        re.search(r"with the|as .{0,40}(grows|increases|expands)|rapid|growing|increasing|rising", first)
        and re.search(r"challeng|problem|issue|risk|threat|burden|pressure|imbalance", first)
    )
    has_fw = bool(re.search(r"framework|integrated|pipeline|combine|combin", low))
    has_val = any(k in low for k in VALIDATION)
    has_con = any(k in low for k in CONCLUSION)
    linkers = [k for k in LINKERS if k in low]
    vague = []
    for v in VAGUE:
        pat = r"\b" + r"\s+".join(re.escape(w) for w in v.split()) + r"\b"
        if re.search(pat, low):
            vague.append(v.strip())

    sents = _sentences(body)
    lens = [len(s.split()) for s in sents]
    avg_len = round(sum(lens) / len(lens), 1) if lens else 0
    long_sents = sum(1 for n in lens if n > 40)

    forbidden = []
    for pat, label in FORBIDDEN:
        if re.search(pat, body):
            forbidden.append(label)

    # page estimate: ~95 chars per line, 38 usable lines (after header table, title, label)
    chars = len(body)
    lines = 0.0
    for p in paras:
        lines += max(1, math.ceil(len(p) / 95))
    lines += 0.4 * max(0, len(paras) - 1)
    if keywords:
        lines += 1.2
    page_estimate = round(lines / 38, 2)

    # scoring
    s_struct = 0
    s_struct += 5 if has_bg else 0
    s_struct += 5 if has_fw else 0
    if task_paras:
        cover = len(task_with_num) / len(task_paras)
        s_struct += round(12 * (min(len(task_paras), 3) / 3) * (0.5 + 0.5 * cover), 1)
    s_struct += 5 if has_val else 0
    s_struct += 3 if has_con else 0
    s_struct = min(30.0, round(s_struct, 1))

    quant = min(25.0, len(nums) * 3.2)
    if task_paras and len(task_with_num) < len(task_paras):
        quant = max(0.0, quant - 4 * (len(task_paras) - len(task_with_num)))
    quant = round(quant, 1)

    linkage = min(10.0, 2.0 * len(linkers))

    val_score = 0.0
    if has_val:
        val_score = 10.0 if _numbers(" ".join(p for p in paras if any(k in p.lower() for k in VALIDATION))) else 6.0
    val_score = round(val_score, 1)

    lang = 15.0 - min(8.0, 2.0 * len(vague)) - min(4.0, 0.5 * long_sents)
    lang = max(0.0, round(lang, 1))

    comp = 10.0
    comp -= 3.0 * len(forbidden)
    if words < 300 or words > 550:
        comp -= 3.0
    if page_estimate > 1.10:
        comp -= 4.0
    comp = max(0.0, round(comp, 1))

    score = round(s_struct + quant + linkage + val_score + lang + comp, 1)

    critical = []
    if forbidden:
        critical.append("contains figures/tables/equations/citations")
    if page_estimate > 1.10:
        critical.append("likely exceeds one page (verify in Word)")
    if len(nums) == 0:
        critical.append("no quantitative results")
    if task_paras and not task_with_num:
        critical.append("task paragraphs contain no numbers")

    return {
        "word_count": words,
        "paragraph_count": len(paras),
        "numeric_tokens": len(nums),
        "numbers": nums[:40],
        "tasks_detected": len(task_paras),
        "tasks_with_numbers": len(task_with_num),
        "avg_sentence_words": avg_len,
        "long_sentences": long_sents,
        "vague_phrases": vague,
        "linkers": linkers,
        "forbidden": forbidden,
        "page_estimate": page_estimate,
        "score": score,
        "breakdown": {
            "structure_30": s_struct,
            "quantitative_25": quant,
            "linkage_10": linkage,
            "validation_10": val_score,
            "language_15": lang,
            "compliance_10": comp,
        },
        "critical": critical,
        "flags": {
            "background": has_bg,
            "framework": has_fw,
            "validation": has_val,
            "conclusion": has_con,
        },
    }


def read_docx(path: Path):
    doc = Document(str(path))
    meta = None
    raw = doc.core_properties.comments or ""
    if raw.strip().startswith("{"):
        try:
            meta = json.loads(raw)
        except Exception:
            meta = None

    texts = []
    started = False
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if not started:
            if t == "Summary":
                started = True
            continue
        texts.append(t)
    if not started:
        texts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

    keywords = []
    kws_idx = next((i for i, t in enumerate(texts) if t.lower().startswith("keywords:")), None)
    if kws_idx is not None:
        kws_line = texts.pop(kws_idx)
        keywords = [k.strip(" .") for k in kws_line.split(":", 1)[1].split(";") if k.strip(" .")]
    return texts, keywords, meta


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def cmd_build(args):
    src = Path(args.input)
    payload = json.loads(src.read_text(encoding="utf-8-sig"))
    out = build_docx(payload, Path(args.output))
    data = normalize_payload(payload)
    print(f"built: {out}")
    print(f"  title      : {data['title'] or '(none)'}")
    print(f"  header     : {data['problem']} | {data['year']} {data['contest']} | {data['control_number']}")
    print(f"  paragraphs : {len(data['summary'])}")
    print(f"  words      : {len(' '.join(data['summary']).split())}")
    print("  next       : python make_summary.py check " + str(out))
    return 0


REVIEW_TEMPLATE = """# Level 2 - Academic Quality Review

> Level 1 (`make_summary.py check`) only verifies form: page count, word count,
> paragraph layout, numbers, forbidden elements. It cannot judge whether the
> research is any good. Fill this sheet yourself (or have the agent fill it with
> evidence quoted from the summary), then decide whether the draft is ready.
>
> Rule: every score must cite the exact sentence it is based on. If you cannot
> quote evidence, score it 1 and say why.

Draft: {draft}
Words: {words} | Paragraphs: {paras} | Numbers: {nums}

| # | Dimension | Question | Score (1-5) | Evidence (quote the sentence) |
|---|---|---|---|---|
| 1 | Research logic | Does every task follow goal -> method -> result, and do the parts connect (output of one feeds the next)? |  |  |
| 2 | Model justification | Is it clear *why* this model, not just *which* model? Any model name without a stated purpose is a defect. |  |  |
| 3 | Result interpretation | Are the numbers explained (what they mean, compared with what), rather than dumped? |  |  |
| 4 | Evidence-claim consistency | Does every claim follow from a number or comparison actually shown? Any `outperform/superior` without a baseline is a defect. |  |  |
| 5 | Contribution / insight | Is there at least one non-obvious finding, or is it a pipeline of standard models? |  |  |
| 6 | Scientific expression | Hedged where uncertain (under tested scenarios), no absolute claims, no vague praise, no filler. |  |  |

## Verdict

- [ ] Ready to submit
- [ ] Needs revision (list items above with score <= 2)

## Notes on scoring

- 5 = a reviewer could describe your contribution without reading the paper.
- 3 = correct but generic; reads like any team's abstract.
- 1 = the sentence could be deleted without losing information.
- A draft can pass Level 1 with six 1s here. Level 1 PASS is not "excellent".
"""


def docx_checks(path: Path) -> dict:
    """Structural checks that only apply to a .docx (format, not content)."""
    doc = Document(str(path))
    out = {}

    header_txt = ""
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                header_txt += c.text
    out["comap_header"] = all(
        k in header_txt for k in ("Problem Chosen", "Team Control Number")
    )

    sec = doc.sections[0]
    out["margins_1in"] = all(
        abs((v.inches if v else 0) - 1.0) < 0.02
        for v in (sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin)
    )
    out["letter"] = abs(sec.page_width.inches - 8.5) < 0.05 and abs(sec.page_height.inches - 11) < 0.05

    sizes, fonts = set(), set()
    for p in doc.paragraphs:
        for r in p.runs:
            if r.text.strip():
                if r.font.size:
                    sizes.add(round(r.font.size.pt, 1))
                if r.font.name:
                    fonts.add(r.font.name)
    out["sizes"] = sorted(sizes)
    out["fonts"] = sorted(fonts)
    out["body_12pt"] = sizes == {12.0} or 12.0 in sizes
    out["times_new_roman"] = fonts == {"Times New Roman"}
    return out


def level1_rows(rep: dict, keywords, docx_info=None):
    rows = []

    def add(name, status, detail):
        rows.append((name, status, detail))

    pg = rep["page_estimate"]
    if pg <= 1.0:
        add("one page", "PASS", f"estimated {pg} page")
    elif pg <= 1.10:
        add("one page", "WARN", f"estimated {pg} page - confirm in Word")
    else:
        add("one page", "FAIL", f"estimated {pg} pages - must cut content")

    w = rep["word_count"]
    if 350 <= w <= 500:
        add("word count", "PASS", f"{w} words")
    elif 250 <= w < 350 or 500 < w <= 600:
        add("word count", "WARN", f"{w} words (target 350-500)")
    else:
        add("word count", "FAIL", f"{w} words (target 350-500)")

    p = rep["paragraph_count"]
    add("structure", "PASS" if 4 <= p <= 8 else "WARN", f"{p} paragraphs (expect 5-7)")

    k = len(keywords or [])
    add("keywords", "PASS" if 3 <= k <= 8 else "FAIL", f"{k} keywords (expect 4-6)")

    n = rep["numeric_tokens"]
    add("numbers", "PASS" if n >= 6 else ("WARN" if n >= 3 else "FAIL"), f"{n} numeric tokens")

    td, tn = rep["tasks_detected"], rep["tasks_with_numbers"]
    if td == 0:
        add("task coverage", "WARN", "no 'For Task k' marker found")
    else:
        add("task coverage", "PASS" if tn == td else "FAIL", f"{tn}/{td} task paragraphs contain a number")

    add("no figures/equations", "FAIL" if rep["forbidden"] else "PASS",
        ", ".join(rep["forbidden"]) if rep["forbidden"] else "none")

    v = rep["vague_phrases"]
    add("vague claims", "PASS" if len(v) <= 2 else "WARN",
        ", ".join(v) if v else "none")

    ls = rep["long_sentences"]
    add("long sentences", "PASS" if ls <= 2 else "WARN", f"{ls} sentences over 35 words")

    if docx_info:
        add("COMAP header", "PASS" if docx_info["comap_header"] else "FAIL", "three-column header table")
        add("page setup", "PASS" if (docx_info["letter"] and docx_info["margins_1in"]) else "FAIL",
            f"letter={docx_info['letter']}, margins 1in={docx_info['margins_1in']}")
        add("font", "PASS" if (docx_info["body_12pt"] and docx_info["times_new_roman"]) else "WARN",
            f"sizes={docx_info['sizes']}, fonts={docx_info['fonts']}")

    return rows


def cmd_check(args):
    path = Path(args.input)
    docx_info = None
    meta = None
    if path.suffix.lower() == ".docx":
        texts, keywords, meta = read_docx(path)
        try:
            docx_info = docx_checks(path)
        except Exception as exc:      # pragma: no cover - defensive
            print(f"  ! docx structure check skipped: {exc}")
    else:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        data = normalize_payload(payload)
        texts, keywords = data["summary"], data["keywords"]

    rep = analyze(texts, keywords, meta)
    rows = level1_rows(rep, keywords, docx_info)

    print(f"\nSummary Sheet - Level 1 (form compliance) - {path.name}")
    print("=" * 78)
    print(f"  {'check':<26} {'result':<6} detail")
    print("-" * 78)
    for name, status, detail in rows:
        print(f"  {name:<26} {status:<6} {detail}")
    print("-" * 78)

    fails = [r for r in rows if r[1] == "FAIL"]
    warns = [r for r in rows if r[1] == "WARN"]
    verdict = "PASS" if not fails else "FAIL"
    print(f"  Level 1: {verdict}   ({len(fails)} fail, {len(warns)} warn)")
    print(f"  words {rep['word_count']} | paragraphs {rep['paragraph_count']} | numbers {rep['numeric_tokens']}"
          f" | page {rep['page_estimate']}")
    if rep["linkers"]:
        print(f"  cross-model linkers: {', '.join(rep['linkers'][:6])}")

    print()
    print("  Level 1 checks form only. It cannot tell you whether the research is good:")
    print("  no critical thinking, no model justification, no insight. That is Level 2.")
    print("  Run with --review review.md to get the Level 2 worksheet, then fill it yourself.")

    if args.score:
        b = rep["breakdown"]
        print(f"\n  [form-only heuristic, NOT a quality score] {rep['score']}/100"
              f"  (structure {b['structure_30']}, quantitative {b['quantitative_25']},"
              f" linkage {b['linkage_10']}, validation {b['validation_10']},"
              f" language {b['language_15']}, compliance {b['compliance_10']})")

    if args.review:
        text = REVIEW_TEMPLATE.format(
            draft=path.name, words=rep["word_count"],
            paras=rep["paragraph_count"], nums=rep["numeric_tokens"],
        )
        Path(args.review).write_text(text, encoding="utf-8")
        print(f"  level 2 worksheet: {args.review}")

    if args.json:
        rep["level1"] = [{"check": n, "result": s, "detail": d} for n, s, d in rows]
        rep["level1_verdict"] = verdict
        Path(args.json).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  json report: {args.json}")

    if args.strict and fails:
        return 1
    return 0



SKELETON = {
    "year": "2027",
    "contest": "MCM/ICM",
    "problem": "A",
    "control_number": "1111111",
    "title": "[Research Paper Title]",
    "summary": [
        "With the increasing [trend] of [object], [core real-world problem] has become a significant challenge for [stakeholder]. This study aims to [goal].",
        "To address this issue, we develop an integrated modeling framework combining [method A], [method B], and [method C].",
        "For Task 1, we construct a [model] to [purpose]. The model achieves [metric + value] on the held-out test set, compared with [baseline value] for [baseline]. [Key finding].",
        "For Task 2, using the predicted [input] as input, we formulate a [model] to [purpose]. The optimized solution reduces [metric] by [value] while increasing [cost] by only [value].",
        "Sensitivity analysis reveals that the proposed strategy remains effective when [parameter] varies within [range], although its applicability depends on [assumption/limitation].",
        "Based on these findings, we recommend [decision]. The proposed framework provides a quantitative basis for [application].",
    ],
    "keywords": ["[keyword 1]", "[keyword 2]", "[keyword 3]", "[keyword 4]"],
}


def cmd_new(args):
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(SKELETON, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"template written: {out}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build and check MCM/ICM Summary Sheet docx.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="build a one-page summary docx from JSON")
    b.add_argument("input")
    b.add_argument("-o", "--output", required=True)
    b.set_defaults(func=cmd_build)

    c = sub.add_parser("check", help="Level 1 form compliance check")
    c.add_argument("input")
    c.add_argument("--json", help="write machine-readable report here")
    c.add_argument("--review", metavar="PATH", help="write the Level 2 review worksheet here")
    c.add_argument("--score", action="store_true", help="also print the form-only heuristic score")
    c.add_argument("--strict", action="store_true", help="exit 1 if any Level 1 check fails")
    c.set_defaults(func=cmd_check)

    n = sub.add_parser("new", help="write a JSON skeleton")
    n.add_argument("-o", "--output", default="draft.json")
    n.set_defaults(func=cmd_new)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
