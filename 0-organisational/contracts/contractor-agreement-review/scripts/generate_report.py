"""Generate a 1-page Word review report for an Accelerate Tech contractor agreement.

Usage:
    python generate_report.py --input review.json --output review.docx

The input JSON must conform to the shape documented in SKILL.md ("Report data shape").
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

# Brand-ish colours that read well on white.
RED = RGBColor(0xC0, 0x39, 0x2B)
AMBER = RGBColor(0xB8, 0x86, 0x0B)
GREEN = RGBColor(0x1E, 0x8E, 0x3E)
GREY = RGBColor(0x55, 0x5B, 0x6E)
BODY = RGBColor(0x1A, 0x1F, 0x36)

FONT = "Calibri"


def _set_cell_shading(cell, hex_fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def _set_cell_margins(cell, top=40, bottom=40, left=80, right=80) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def _style_run(run, *, size=9, bold=False, color=BODY, font=FONT) -> None:
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def _add_para(doc, text="", *, size=9, bold=False, color=BODY, space_after=2, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.1
    if align is not None:
        p.alignment = align
    if text:
        run = p.add_run(text)
        _style_run(run, size=size, bold=bold, color=color)
    return p


def _setup_page(doc) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(1.0)
    section.bottom_margin = Cm(1.0)
    section.left_margin = Cm(1.4)
    section.right_margin = Cm(1.4)


def _section_header(doc, label: str, color: RGBColor) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(label)
    _style_run(run, size=10.5, bold=True, color=color)


def _add_table(doc, headers: list[str], widths_cm: list[float]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    table.allow_autofit = False

    # Set column widths.
    for col_idx, width in enumerate(widths_cm):
        for cell in table.columns[col_idx].cells:
            cell.width = Cm(width)

    # Header row.
    header_cells = table.rows[0].cells
    for col_idx, label in enumerate(headers):
        cell = header_cells[col_idx]
        cell.width = Cm(widths_cm[col_idx])
        _set_cell_shading(cell, "EEF1F6")
        _set_cell_margins(cell, top=30, bottom=30)
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        run = para.add_run(label)
        _style_run(run, size=8.5, bold=True, color=GREY)

    return table


def _add_row(table, values: list[str], widths_cm: list[float]) -> None:
    row = table.add_row()
    for col_idx, text in enumerate(values):
        cell = row.cells[col_idx]
        cell.width = Cm(widths_cm[col_idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        _set_cell_margins(cell, top=30, bottom=30)
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.line_spacing = 1.1
        run = para.add_run(text or "—")
        _style_run(run, size=8.5)


def _add_bullets(doc, items: list[str]) -> None:
    if not items:
        _add_para(doc, "None.", size=9, color=GREY)
        return
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.1
        run = p.add_run(item)
        _style_run(run, size=9)


def build_report(data: dict, output_path: Path) -> None:
    doc = Document()
    _setup_page(doc)

    # Title block.
    title = doc.add_paragraph()
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(0)
    run = title.add_run("Contractor Agreement Review")
    _style_run(run, size=15, bold=True, color=BODY)

    subtitle_bits = [
        data.get("principal_entity", ""),
        "↔",
        data.get("contractor_entity", ""),
    ]
    subtitle = " ".join(b for b in subtitle_bits if b).strip()
    _add_para(doc, subtitle, size=10, color=GREY, space_after=2)

    meta_bits = []
    if data.get("agreement_date"):
        meta_bits.append(f"Agreement dated {data['agreement_date']}")
    if data.get("review_date"):
        meta_bits.append(f"Reviewed {data['review_date']}")
    if data.get("reviewer"):
        meta_bits.append(f"by {data['reviewer']}")
    if meta_bits:
        _add_para(doc, " · ".join(meta_bits), size=8.5, color=GREY, space_after=6)

    # Verdict.
    verdict = data.get("verdict")
    if verdict:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        label = p.add_run("Verdict: ")
        _style_run(label, size=9.5, bold=True, color=BODY)
        body = p.add_run(verdict)
        _style_run(body, size=9.5, color=BODY)

    # Issues to fix.
    _section_header(doc, "Issues to fix before signing", RED)
    issues = data.get("issues_to_fix", [])
    if issues:
        widths = [0.9, 4.8, 12.0]
        table = _add_table(doc, ["#", "Location", "Issue"], widths)
        for idx, item in enumerate(issues, start=1):
            _add_row(table, [str(idx), item.get("location", ""), item.get("issue", "")], widths)
    else:
        _add_para(doc, "None.", size=9, color=GREY)

    # Items to verify.
    _section_header(doc, "Items to verify (instance-specific)", AMBER)
    verify = data.get("items_to_verify", [])
    if verify:
        widths = [0.9, 4.2, 5.0, 7.6]
        table = _add_table(doc, ["#", "Item", "Found", "Verify"], widths)
        for idx, item in enumerate(verify, start=1):
            _add_row(
                table,
                [str(idx), item.get("item", ""), item.get("found", ""), item.get("verify", "")],
                widths,
            )
    else:
        _add_para(doc, "None.", size=9, color=GREY)

    # Minor observations.
    _section_header(doc, "Minor / template observations", GREEN)
    _add_bullets(doc, data.get("minor_observations", []))

    # Footer note.
    _add_para(
        doc,
        "Generated by the contractor-agreement-review skill. Not legal advice — confirm material concerns with counsel where relevant.",
        size=7.5,
        color=GREY,
        space_after=0,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to review JSON")
    parser.add_argument("--output", required=True, help="Path to write the .docx")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    data = json.loads(input_path.read_text(encoding="utf-8"))
    build_report(data, output_path)
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
