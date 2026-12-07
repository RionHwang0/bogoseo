#!/usr/bin/env python3
"""보고서 기계 점검기 (report linter).

개조식 결재 보고서에서 규칙으로 확실히 잡을 수 있는 문제만 찾는다.
판단이 필요한 항목(결론의 타당성, 근거의 충분함 등)은 checklist.md를 보고 사람이나
에이전트가 검토한다.

    python3 lint.py report.md            # 사람이 읽는 출력
    python3 lint.py report.md --json     # 규칙 ID와 줄 번호가 담긴 JSON
    cat report.md | python3 lint.py -    # 표준 입력

표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass

# 위계 기호와 수준. ※(참고)는 위계 밖이라 따로 다룬다.
LEVELS = {"□": 1, "■": 1, "○": 2, "◦": 2, "-": 3, "–": 3, "·": 4, "ㆍ": 4}
SYMBOL_NAMES = {1: "□", 2: "○", 3: "-", 4: "·"}
BULLET_RE = re.compile(r"^(\s*)([□■○◦\-–·ㆍ※])\s+(.*)$")
HEADING_RE = re.compile(r"^\s*(#{1,6})\s+(.*)$")
TABLE_RE = re.compile(r"^\s*\|")

# R002: 개조식이 아닌 서술형 종결. "~니다", "~다." 형태만 잡는다(명사 "바다"처럼 마침표 없는 다는 제외).
SENTENCE_END_RE = re.compile(r"(니다|니까)[.!?]?\s*$|[가-힣]다\.\s*$|[가-힣]요\.\s*$")

# R004: 수치나 기한 없이 쓰면 뜻이 흐려지는 표현.
VAGUE_TERMS = [
    "등등", "여러 가지", "다양한", "적극적으로", "적극 검토", "최대한", "가능한 한", "조속히", "조속한 시일",
    "추후", "향후 검토", "필요시", "필요 시", "어느 정도", "상당히", "상당 부분", "대폭", "만전을 기",
    "원활한", "원활히", "효율적으로", "다각적으로", "지속적으로 노력",
]

# R005: 천 단위 쉼표 없이 쓴 네 자리 이상 수량·금액. 연도("2026년"), 번호, 시각은 제외한다.
NUMBER_UNIT_RE = re.compile(
    r"(?<![\d,.])(\d{4,})(?![\d,.])\s?(원|천원|만원|백만원|억원|명|건|개|대|회|톤|kg|km|㎡|가구|개소|시간|매)"
)

# R006: 2026.12.6 / 2026-12-06 / 2026/12/6 → 2026. 12. 6.
DATE_RE = re.compile(r"(?<![\d.])(20\d{2})([./-])(\d{1,2})\2(\d{1,2})(?![\d])(\.?)")

# R007: 근거 없는 추측·완곡 표현.
HEDGE_RE = re.compile(r"것\s?같(다|음|습니다|은)|라고\s?생각(됨|함|된다|한다|합니다|됩니다)|인\s?듯(함|하다)?(?=\s|$|[.,])")

# R008: 첫 부분에 결론·요약이 있는지 볼 때 쓰는 제목 낱말. '개요'는 배경만 담는 경우가 많아
# 제목만으로는 통과시키지 않고, 그 절 본문에 결론 신호가 있는지 본다.
SUMMARY_HEADINGS = ("요약", "결론", "요지", "핵심", "총평", "건의", "요청", "검토 결과", "결과 요약", "결정 사항", "승인")
# R008: 첫 절 본문에 있으면 결론·요청을 먼저 쓴 것으로 보는 낱말.
LEAD_SIGNALS = (
    "결론", "건의", "요청", "승인", "결재", "결정", "하고자 함", "하고자 하오니", "바람", "필요함",
    "추진함", "추진하고자", "도입하고자", "결과", "요약", "판단됨", "판단함", "제안",
)

MAX_BULLET_CHARS = 70  # R003: 한 항목 글자 수 상한(기호 제외). 보고서 한 줄 약 40자 기준 두 줄 이내.


@dataclass
class Finding:
    rule: str
    line: int
    message: str
    text: str


def _strip_inline_md(text: str) -> str:
    return re.sub(r"[*_`]", "", text)


def lint(text: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.splitlines()
    prev_level = 0  # 직전 위계 수준. 제목을 만나면 0으로 돌아간다.
    headings: list[tuple[int, str]] = []
    bodies: list[list[str]] = [[]]  # 제목마다 그 아래 본문 줄(맨 앞은 제목 전 본문)
    first_bullet_seen = False

    for number, raw in enumerate(lines, start=1):
        line = raw.rstrip()
        if not line.strip():
            continue
        heading = HEADING_RE.match(line)
        if heading:
            headings.append((len(heading.group(1)), heading.group(2).strip()))
            bodies.append([])
            prev_level = 0
            continue
        bodies[-1].append(line)
        if TABLE_RE.match(line):
            body = line
            _check_tokens(findings, number, body, in_table=True)
            continue

        bullet = BULLET_RE.match(line)
        if bullet:
            symbol, body = bullet.group(2), _strip_inline_md(bullet.group(3))
            if symbol != "※":
                level = LEVELS[symbol]
                # R001: 위계 건너뛰기(□ 다음에 바로 -). 절 첫 항목은 □나 ○로 시작할 수 있다.
                allowed = 2 if prev_level == 0 else prev_level + 1
                if level > allowed:
                    expected = SYMBOL_NAMES[min(allowed, 4)]
                    findings.append(Finding(
                        "R001", number,
                        f"위계 기호를 건너뛰었습니다: '{symbol}' 앞에 '{expected}' 수준 항목이 없습니다.",
                        line.strip(),
                    ))
                prev_level = level
                first_bullet_seen = True
            # R002: 개조식이 아닌 서술형 종결.
            if SENTENCE_END_RE.search(body):
                findings.append(Finding(
                    "R002", number,
                    "개조식 항목이 서술형 문장으로 끝납니다(~니다/~다.). '~함', '~임' 또는 명사형으로 끝내세요.",
                    line.strip(),
                ))
            # R003: 너무 긴 항목.
            if len(body) > MAX_BULLET_CHARS:
                findings.append(Finding(
                    "R003", number,
                    f"한 항목이 {len(body)}자로 깁니다({MAX_BULLET_CHARS}자 이하 권장). 하위 항목으로 나누세요.",
                    line.strip(),
                ))
            _check_tokens(findings, number, body)
            continue

        _check_tokens(findings, number, _strip_inline_md(line))

    # R008: 절이 셋 이상인데 앞의 두 절 제목에 요약·결론이 없고, 첫 절 본문에도 결론·요청 신호가
    # 없으면 두괄식이 아닐 가능성. 맨 앞 '# 제목'(1수준)은 문서 제목이라 절에서 뺀다.
    if headings and headings[0][0] == 1:
        sections, section_bodies = headings[1:], bodies[2:]
    else:
        sections, section_bodies = headings, bodies[1:]
    if len(sections) >= 3 and first_bullet_seen:
        lead = [text for _, text in sections[:2]]
        lead_body = " ".join(section_bodies[0]) if section_bodies else ""
        heading_ok = any(key in h for h in lead for key in SUMMARY_HEADINGS)
        body_ok = any(signal in lead_body for signal in LEAD_SIGNALS)
        if not heading_ok and not body_ok:
            findings.append(Finding(
                "R008", 1,
                "앞부분에 요약·결론(건의) 절이 없습니다. 결론을 먼저 쓰는 두괄식인지 확인하세요.",
                " / ".join(text for _, text in sections[:3]),
            ))

    findings.sort(key=lambda f: (f.line, f.rule))
    return findings


def _check_tokens(findings: list[Finding], number: int, body: str, in_table: bool = False) -> None:
    for term in VAGUE_TERMS:
        if term in body:
            findings.append(Finding(
                "R004", number,
                f"모호한 표현 '{term}': 수치·기한·대상을 구체적으로 쓰세요.",
                body.strip(),
            ))
    for match in NUMBER_UNIT_RE.finditer(body):
        digits = match.group(1)
        findings.append(Finding(
            "R005", number,
            f"'{digits}{match.group(2)}': 네 자리 이상 수는 천 단위 쉼표를 넣으세요(예: {int(digits):,}).",
            body.strip(),
        ))
    for match in DATE_RE.finditer(body):
        year, month, day = match.group(1), int(match.group(3)), int(match.group(4))
        if 1 <= month <= 12 and 1 <= day <= 31:
            findings.append(Finding(
                "R006", number,
                f"날짜 '{match.group(0)}'는 '{year}. {month}. {day}.' 형식으로 쓰세요.",
                body.strip(),
            ))
    if not in_table and HEDGE_RE.search(body):
        findings.append(Finding(
            "R007", number,
            "추측 표현(~것 같음, ~라고 생각됨, ~인 듯)입니다. 근거를 대거나 단정하세요.",
            body.strip(),
        ))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="개조식 보고서 기계 점검")
    parser.add_argument("path", help="Markdown 보고서 파일 경로, 표준 입력은 -")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    args = parser.parse_args(argv)
    text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
    findings = lint(text)
    if args.json:
        print(json.dumps([asdict(f) for f in findings], ensure_ascii=False, indent=1))
    else:
        if not findings:
            print("기계 점검에서 찾은 문제가 없습니다. checklist.md로 판단 항목을 검토하세요.")
        for f in findings:
            print(f"{f.line}행 [{f.rule}] {f.message}\n    {f.text}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
