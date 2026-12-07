#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Render a 96-dpi mock of page 1 of an MCM/ICM summary sheet from draft JSON.

Purpose: eyeball whether the draft still fits ONE page when the machine has no
Word / LibreOffice to do a real pagination check. Word's own layout is the final
authority; this preview uses Times New Roman metrics and the same geometry
(Letter, 1-inch margins, 12 pt, single spacing), so overflow shows up here first.

Usage:
    python preview_page.py draft.json -o preview.png
    python preview_page.py Summary_Sheet.docx -o preview.png --dpi 120
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_FILES = {
    "regular": [r"C:\Windows\Fonts\times.ttf", "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf"],
    "bold": [r"C:\Windows\Fonts\timesbd.ttf", "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman_Bold.ttf"],
}
FALLBACKS = ["arial.ttf", "DejaVuSerif.ttf", "DejaVuSans.ttf"]


def load_font(kind: str, pt: float, dpi: int):
    px = max(6, round(pt * dpi / 72.0))
    for path in FONT_FILES[kind]:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, px)
            except OSError:
                pass
    for name in FALLBACKS:
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(payload: dict, out_path: Path, dpi: int = 96) -> dict:
    page_w = round(8.5 * dpi)
    page_h = round(11 * dpi)
    margin = round(1.0 * dpi)
    text_w = page_w - 2 * margin
    line_h = round(13.8 * dpi / 72.0)

    img = Image.new("RGB", (page_w, page_h), "white")
    d = ImageDraw.Draw(img)

    f9 = load_font("bold", 9, dpi)
    f10 = load_font("bold", 10, dpi)
    f12 = load_font("regular", 12, dpi)
    f12b = load_font("bold", 12, dpi)
    f13b = load_font("bold", 13, dpi)
    f14b = load_font("bold", 14, dpi)

    # header table -----------------------------------------------------------
    head_top = margin
    head_h = round(1.0 * dpi)
    head_bottom = head_top + head_h
    d.line([(margin, head_top), (margin + text_w, head_top)], fill="black", width=2)
    d.line([(margin, head_bottom), (margin + text_w, head_bottom)], fill="black", width=2)
    col = text_w / 3.0
    centers = [margin + col * 0.5, margin + col * 1.5, margin + col * 2.5]

    def ctext(text, font, cx, cy):
        tw = d.textlength(text, font=font)
        d.text((cx - tw / 2, cy), text, font=font, fill="black")

    y = head_top + round(0.12 * dpi)
    ctext("Problem Chosen", f9, centers[0], y)
    ctext(payload.get("problem", "A"), f14b, centers[0], y + round(0.19 * dpi))
    ctext(str(payload.get("year", "")), f10, centers[1], y)
    ctext(payload.get("contest", "MCM/ICM"), f10, centers[1], y + round(0.15 * dpi))
    ctext("Summary Sheet", f12b, centers[1], y + round(0.32 * dpi))
    ctext("Team Control Number", f9, centers[2], y)
    ctext(str(payload.get("control_number", "")), f14b, centers[2], y + round(0.19 * dpi))

    # title ------------------------------------------------------------------
    y = head_bottom + round(0.22 * dpi)
    title = (payload.get("title") or "").strip()
    if title:
        for ln in wrap(d, title, f13b, text_w):
            ctext(ln, f13b, page_w / 2, y)
            y += round(15.5 * dpi / 72.0)
        y += round(0.04 * dpi)

    # "Summary" label --------------------------------------------------------
    y += round(0.08 * dpi)
    ctext("Summary", f12b, page_w / 2, y)
    y += round(0.28 * dpi)

    # body -------------------------------------------------------------------
    paras = payload.get("summary") or payload.get("paragraphs") or []
    if isinstance(paras, str):
        paras = [p for p in paras.split("\n\n") if p.strip()]
    for para in paras:
        for ln in wrap(d, " ".join(str(para).split()), f12, text_w):
            d.text((margin, y), ln, font=f12, fill="black")
            y += line_h
        y += round(0.08 * dpi)  # 6 pt space after

    # keywords ---------------------------------------------------------------
    kws = payload.get("keywords") or []
    if isinstance(kws, str):
        kws = [k.strip() for k in kws.replace(";", ",").split(",") if k.strip()]
    if kws:
        label = "Keywords: "
        d.text((margin, y), label, font=f12b, fill="black")
        lw = d.textlength(label, font=f12b)
        rest = "; ".join(kws) + "."
        for ln in wrap(d, rest, f12, text_w - lw):
            d.text((margin + lw, y), ln, font=f12, fill="black")
            y += line_h
            lw = 0.0

    # margins / overflow markers --------------------------------------------
    bottom_limit = page_h - margin
    fill = (y - margin) / (bottom_limit - margin)
    if y > bottom_limit:
        d.line([(margin, bottom_limit), (margin + text_w, bottom_limit)], fill="red", width=3)
        d.text((margin, bottom_limit + 4), "OVERFLOW", font=f12b, fill="red")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return {
        "output": str(out_path),
        "page_height_px": page_h,
        "content_bottom_px": y,
        "bottom_margin_px": bottom_limit,
        "fill_ratio": round(fill, 3),
        "overflow": y > bottom_limit,
        "overflow_px": max(0, y - bottom_limit),
    }


def load_payload(path: Path) -> dict:
    """Accept either the draft JSON or a generated .docx."""
    if path.suffix.lower() != ".docx":
        return json.loads(path.read_text(encoding="utf-8-sig"))

    from docx import Document

    doc = Document(str(path))

    meta = None
    raw = (doc.core_properties.comments or "").strip()
    if raw.startswith("{"):
        try:
            meta = json.loads(raw)
        except Exception:
            meta = None
    if meta and meta.get("summary"):
        return meta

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

    keywords = []
    kws_idx = next((i for i, t in enumerate(texts) if t.lower().startswith("keywords:")), None)
    if kws_idx is not None:
        kws_line = texts.pop(kws_idx)
        keywords = [k.strip(" .") for k in kws_line.split(":", 1)[1].split(";") if k.strip(" .")]

    st = doc.sections[0]
    width_in = st.page_width.inches if st.page_width else 8.5
    height_in = st.page_height.inches if st.page_height else 11

    return {
        "title": doc.core_properties.title or "",
        "summary": texts,
        "keywords": keywords,
        "page_width_in": width_in,
        "page_height_in": height_in,
        "margins_in": st.left_margin.inches if st.left_margin else 1.0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mock-render page 1 of a summary sheet.")
    ap.add_argument("input", help="draft JSON or generated Summary_Sheet.docx")
    ap.add_argument("-o", "--output", default="preview.png")
    ap.add_argument("--dpi", type=int, default=96)
    args = ap.parse_args(argv)

    payload = load_payload(Path(args.input))
    info = render(payload, Path(args.output), args.dpi)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0 if not info["overflow"] else 2


if __name__ == "__main__":
    sys.exit(main())
