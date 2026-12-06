#!/usr/bin/env python3
"""보고서 Markdown을 한글(HWPX)과 Word(DOCX) 파일로 내보낸다.

    python3 export.py report.md -o report.hwpx
    python3 export.py report.md -o report.docx
    python3 export.py report.md --both            # report.hwpx와 report.docx

필요한 패키지: pip install python-hwpx python-docx
입력 형식은 ../references/markdown-format.md를 따른다.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

LEVELS = {"□": 1, "■": 1, "○": 2, "◦": 2, "-": 3, "–": 3, "·": 4, "ㆍ": 4, "※": 0}
BULLET_RE = re.compile(r"^(\s*)([□■○◦\-–·ㆍ※])\s+(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
SEPARATOR_RE = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")

# 스타일 값(포인트, 밀리미터). 템플릿을 늘릴 때 이 값만 바꾸면 된다.
STYLE = {
    "title_size": 18,
    "meta_size": 10,
    "heading_size": 14,
    "subheading_size": 12,
    "body_size": 12,
    "indent_mm": {1: 0, 2: 5, 3: 10, 4: 15, 0: 5},
    "header_fill": "#E7E6E6",
    "font": "맑은 고딕",
}


@dataclass
class Block:
    kind: str  # title, meta, heading, subheading, bullet, note, para, table
    text: str = ""
    level: int = 0
    symbol: str = ""
    rows: list = field(default_factory=list)


def parse(markdown: str) -> list[Block]:
    """보고서 Markdown을 블록 목록으로 바꾼다."""
    lines = markdown.replace("\r\n", "\n").split("\n")
    meta: dict[str, str] = {}
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            for raw in lines[1:end]:
                if ":" in raw:
                    key, value = raw.split(":", 1)
                    meta[key.strip()] = value.strip()
            lines = lines[end + 1:]

    blocks: list[Block] = []
    if meta.get("title"):
        blocks.append(Block("title", meta["title"]))
    meta_line = " | ".join(v for v in (meta.get("date"), meta.get("department"), meta.get("author")) if v)
    if meta_line:
        blocks.append(Block("meta", meta_line))

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                row = lines[i].strip()
                if not SEPARATOR_RE.match(row):
                    cells = [c.strip() for c in row.strip("|").split("|")]
                    rows.append(cells)
                i += 1
            if rows:
                width = max(len(r) for r in rows)
                blocks.append(Block("table", rows=[r + [""] * (width - len(r)) for r in rows]))
            continue
        heading = HEADING_RE.match(line)
        if heading:
            depth, text = len(heading.group(1)), heading.group(2).strip()
            if depth == 1 and not any(b.kind == "title" for b in blocks):
                blocks.append(Block("title", text))
            elif depth <= 2:
                blocks.append(Block("heading", text))
            else:
                blocks.append(Block("subheading", text))
            i += 1
            continue
        bullet = BULLET_RE.match(line)
        if bullet:
            symbol = bullet.group(2)
            kind = "note" if symbol == "※" else "bullet"
            blocks.append(Block(kind, bullet.group(3).strip(), LEVELS[symbol], symbol))
            i += 1
            continue
        blocks.append(Block("para", line.strip()))
        i += 1
    return blocks


def _segments(text: str) -> list[tuple[str, bool]]:
    """'**굵게**'를 (글자, 굵게 여부) 조각으로 나눈다."""
    parts, pos = [], 0
    for match in BOLD_RE.finditer(text):
        if match.start() > pos:
            parts.append((text[pos:match.start()], False))
        parts.append((match.group(1), True))
        pos = match.end()
    if pos < len(text):
        parts.append((text[pos:], False))
    return parts or [("", False)]


def to_hwpx(blocks: list[Block], path: Path) -> None:
    from hwpx import HwpxDocument

    doc = HwpxDocument.new()
    first = True

    def paragraph():
        nonlocal first
        if first and doc.paragraphs and not doc.paragraphs[0].text:
            first = False
            return doc.paragraphs[0]
        first = False
        return doc.add_paragraph(include_run=False)

    for block in blocks:
        if block.kind == "table":
            rows, cols = len(block.rows), len(block.rows[0])
            table = doc.add_table(rows, cols)
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row):
                    table.set_cell_text(r, c, BOLD_RE.sub(r"\1", cell))
            table.set_borders()
            for c in range(cols):
                table.set_cell_shading(0, c, STYLE["header_fill"])
            continue
        p = paragraph()
        if block.kind == "title":
            p.add_run(block.text, bold=True, size=STYLE["title_size"], font=STYLE["font"])
            p.alignment = "CENTER"
            p.spacing_after_pt = 6
        elif block.kind == "meta":
            p.add_run(block.text, size=STYLE["meta_size"], font=STYLE["font"])
            p.alignment = "RIGHT"
            p.spacing_after_pt = 10
        elif block.kind in ("heading", "subheading"):
            size = STYLE["heading_size"] if block.kind == "heading" else STYLE["subheading_size"]
            p.add_run(block.text, bold=True, size=size, font=STYLE["font"])
            p.spacing_before_pt = 10 if block.kind == "heading" else 6
            p.spacing_after_pt = 4
        else:
            if block.kind in ("bullet", "note"):
                p.add_run(block.symbol + " ", bold=block.level == 1, size=STYLE["body_size"], font=STYLE["font"])
                p.indent_left_mm = STYLE["indent_mm"][block.level]
                p.spacing_before_pt = 4 if block.level == 1 else 2
            for text, bold in _segments(block.text):
                p.add_run(text, bold=bold or block.level == 1, size=STYLE["body_size"], font=STYLE["font"])
    issues = doc.validate().issues
    if issues:
        raise SystemExit(f"HWPX 검증 실패: {issues}")
    doc.save(path)


def to_docx(blocks: list[Block], path: Path) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm, Pt

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = STYLE["font"]
    normal.font.size = Pt(STYLE["body_size"])
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), STYLE["font"])

    def run(p, text, bold=False, size=None):
        r = p.add_run(text)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
        r.font.name = STYLE["font"]
        r._element.rPr.rFonts.set(qn("w:eastAsia"), STYLE["font"])
        return r

    for block in blocks:
        if block.kind == "table":
            rows, cols = len(block.rows), len(block.rows[0])
            table = doc.add_table(rows=rows, cols=cols)
            table.style = "Table Grid"
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row):
                    target = table.cell(r, c)
                    target.text = ""
                    run(target.paragraphs[0], BOLD_RE.sub(r"\1", cell), bold=r == 0)
                    if r == 0:
                        shading = OxmlElement("w:shd")
                        shading.set(qn("w:val"), "clear")
                        shading.set(qn("w:fill"), STYLE["header_fill"].lstrip("#"))
                        target._tc.get_or_add_tcPr().append(shading)
            continue
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        if block.kind == "title":
            run(p, block.text, bold=True, size=STYLE["title_size"])
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            fmt.space_after = Pt(6)
        elif block.kind == "meta":
            run(p, block.text, size=STYLE["meta_size"])
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            fmt.space_after = Pt(10)
        elif block.kind in ("heading", "subheading"):
            size = STYLE["heading_size"] if block.kind == "heading" else STYLE["subheading_size"]
            run(p, block.text, bold=True, size=size)
            fmt.space_before = Pt(10 if block.kind == "heading" else 6)
            fmt.space_after = Pt(4)
        else:
            if block.kind in ("bullet", "note"):
                run(p, block.symbol + " ", bold=block.level == 1)
                fmt.left_indent = Mm(STYLE["indent_mm"][block.level])
                fmt.space_before = Pt(4 if block.level == 1 else 2)
            for text, bold in _segments(block.text):
                run(p, text, bold=bold or block.level == 1)
            fmt.space_after = Pt(0)
    doc.save(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="보고서 Markdown → HWPX/DOCX")
    parser.add_argument("source", help="보고서 Markdown 파일")
    parser.add_argument("-o", "--output", help="출력 파일(.hwpx 또는 .docx)")
    parser.add_argument("--both", action="store_true", help="같은 이름으로 .hwpx와 .docx를 모두 만든다")
    args = parser.parse_args(argv)
    source = Path(args.source)
    blocks = parse(source.read_text(encoding="utf-8"))
    outputs = []
    if args.both or not args.output:
        outputs = [source.with_suffix(".hwpx"), source.with_suffix(".docx")]
    else:
        outputs = [Path(args.output)]
    for out in outputs:
        if out.suffix.lower() == ".hwpx":
            to_hwpx(blocks, out)
        elif out.suffix.lower() == ".docx":
            to_docx(blocks, out)
        else:
            print(f"지원하지 않는 확장자: {out.suffix} (.hwpx 또는 .docx)", file=sys.stderr)
            return 2
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
