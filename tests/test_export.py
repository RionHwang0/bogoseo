import zipfile

import pytest

from conftest import ROOT, load

export = load("export_under_test", "skills/hwpx-export/scripts/export.py")
read = load("read_under_test", "skills/hwp-read/scripts/read.py")

SAMPLE = """---
title: 시험 보고
date: 2026. 12. 6.
department: 시험팀
---

## 1. 보고 요지

□ 승인 요청
  ○ 예산 **1,800만 원**
    - 근거 자료
※ 참고

| 구분 | 값 |
|---|---|
| 가 | 1 |
"""


def test_parse_blocks():
    kinds = [(b.kind, b.level) for b in export.parse(SAMPLE)]
    assert kinds == [("title", 0), ("meta", 0), ("heading", 0), ("bullet", 1), ("bullet", 2),
                     ("bullet", 3), ("note", 0), ("table", 0)]


def test_hwpx_round_trip(tmp_path):
    pytest.importorskip("hwpx")
    out = tmp_path / "r.hwpx"
    export.to_hwpx(export.parse(SAMPLE), out)
    text = read.hwpx_text(out)
    for expected in ("시험 보고", "2026. 12. 6. | 시험팀", "□ ", "승인 요청", "1,800만 원", "※ ", "구분"):
        assert expected in text
    xml = zipfile.ZipFile(out).read("Contents/section0.xml").decode("utf-8")
    assert "<hp:tbl" in xml


def test_docx_round_trip(tmp_path):
    docx = pytest.importorskip("docx")
    out = tmp_path / "r.docx"
    export.to_docx(export.parse(SAMPLE), out)
    document = docx.Document(out)
    texts = [p.text for p in document.paragraphs]
    assert texts[0] == "시험 보고"
    assert "○ 예산 1,800만 원" in texts
    assert document.tables[0].cell(1, 1).text == "1"


def test_example_exports(tmp_path):
    pytest.importorskip("hwpx")
    pytest.importorskip("docx")
    blocks = export.parse((ROOT / "examples/one-page-report.md").read_text(encoding="utf-8"))
    export.to_hwpx(blocks, tmp_path / "e.hwpx")
    export.to_docx(blocks, tmp_path / "e.docx")
