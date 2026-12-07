import json
import subprocess
import sys

from conftest import ROOT, load

lint = load("lint_under_test", "skills/report-review/scripts/lint.py")


def rules(text):
    return [f.rule for f in lint.lint(text)]


def test_hierarchy_skip_is_reported_with_line_number():
    findings = lint.lint("□ 추진 방안\n- 1단계 시범 운영")
    assert [(f.rule, f.line) for f in findings] == [("R001", 2)]


def test_section_may_start_with_o_but_not_with_dash():
    assert rules("## 1. 현황\n○ 처리 기간 9일") == []
    assert rules("## 1. 현황\n- 처리 기간 9일") == ["R001"]


def test_sentence_ending_in_bullet():
    assert rules("□ 문의가 늘었습니다.") == ["R002"]
    assert rules("□ 문의 18% 증가") == []


def test_numbers_dates_and_hedges():
    assert rules("○ 12000건 처리") == ["R005"]
    assert rules("○ 2026년 목표") == []
    assert rules("○ 2026.12.6까지") == ["R006"]
    assert rules("○ 2026. 12. 6.까지") == []
    assert rules("○ 효과가 클 것 같음") == ["R007"]


def test_lead_section_check_ignores_document_title():
    no_lead = "# 제목\n## 1. 배경\n□ 가\n## 2. 현황\n□ 나\n## 3. 방안\n□ 다"
    lead = "# 제목\n## 1. 보고 요지\n□ 가\n## 2. 현황\n□ 나\n## 3. 방안\n□ 다"
    assert "R008" in rules(no_lead)
    assert "R008" not in rules(lead)


def test_lead_section_heading_overview_needs_a_conclusion_in_its_body():
    overview_only = "# 결과\n## 1. 개요\n□ 3회, 72명\n## 2. 만족도\n□ 4.5점\n## 3. 계획\n□ 확대"
    overview_with_request = "# 결과\n## 1. 개요\n□ 확대 운영 승인 요청\n## 2. 만족도\n□ 4.5점\n## 3. 계획\n□ 확대"
    assert "R008" in rules(overview_only)
    assert "R008" not in rules(overview_with_request)


def test_cli_json_output(tmp_path):
    report = tmp_path / "r.md"
    report.write_text("□ 문의가 늘었습니다.\n", encoding="utf-8")
    script = ROOT / "skills/report-review/scripts/lint.py"
    result = subprocess.run([sys.executable, str(script), str(report), "--json"], capture_output=True, text=True)
    assert result.returncode == 1
    assert json.loads(result.stdout)[0]["rule"] == "R002"


def test_example_report_is_clean():
    text = (ROOT / "examples/one-page-report.md").read_text(encoding="utf-8")
    assert lint.lint(text) == []
