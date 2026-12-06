#!/usr/bin/env python3
"""맞춤법·표기 기계 점검기.

문맥과 상관없이 틀린 표기만 고친다. 문맥에 따라 맞을 수도 있는 것(되/돼, 로서/로써,
안/않, 결재/결제 등)은 references/llm-judged.md를 보고 에이전트가 판단한다.

    python3 check.py report.md            # 고칠 곳 목록
    python3 check.py report.md --fix      # 고친 전체 글을 출력
    python3 check.py report.md --json     # 고칠 곳을 JSON으로
    echo "몇일 뒤 회의" | python3 check.py -

규칙 자료는 ../data/*.tsv에 있다. 표준 라이브러리만 쓴다.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# 외래어 뒤에 올 수 있는 조사·접미사. 이 밖의 한글이 바로 붙으면 다른 낱말의 일부로 보고 고치지 않는다.
PARTICLES = (
    "에서", "에게", "으로", "까지", "부터", "처럼", "보다", "이나", "이란", "과의", "와의", "이다", "입니다",
    "은", "는", "이", "가", "을", "를", "의", "에", "로", "와", "과", "도", "만", "나", "란", "용", "형", "팀", "별",
)
AFTER_LOANWORD = r"(?=$|[^가-힣]|(?:" + "|".join(PARTICLES) + r"))"

# 의존명사·보조용언 띄어쓰기. 앞말이 분명한 경우만 넣는다('할수록', '마지않다', '것같이'는 붙여 씀).
VERB_STEMS = (
    r"[가-힣]*할|될|볼|갈|올|쓸|알|받을|있을|없을|만들|드릴|찾을|읽을|보낼|가질|지킬|얻을|맡을|잡을|믿을"
    r"|줄일|늘릴|높일|바꿀|만날|느낄"
)
SPACING_RULES = [
    ("S001", re.compile(r"(" + VERB_STEMS + r")수\s?(있|없)"), r"\1 수 \2", "의존명사 '수'는 띄어 쓴다"),
    ("S002", re.compile(r"([가-힣]?)것같(?=[다은아았습음])"), None, "'것 같다'는 띄어 쓴다"),
    ("S003", re.compile(r"(할|될|있을|없을|볼|갈|올|받을|보낼|만날)때"), r"\1 때", "의존명사 '때'는 띄어 쓴다"),
    ("S004", re.compile(r"에대(해|한|하여)"), r"에 대\1", "'대하다'는 띄어 쓴다"),
    ("S005", re.compile(r"([을를])위(해|한|하여)"), r"\1 위\2", "'위하다'는 띄어 쓴다"),
    ("S006", re.compile(r"(?<!마)지않(?=[다은는고아았을음습으])"), "지 않", "보조용언 '않다'는 띄어 쓴다"),
    ("S007", re.compile(r"뿐만아니라"), "뿐만 아니라", "'아니라'는 띄어 쓴다"),
]

# 날짜 표기: 2026.12.6 / 2026-12-06 → 2026. 12. 6.
DATE_RE = re.compile(r"(?<![\d.])(20\d{2})([./-])(\d{1,2})\2(\d{1,2})(?![\d])(\.?)")
DATE_KO_RE = re.compile(r"(\d{4})년(\d{1,2})월(\d{1,2})일")


@dataclass
class Fix:
    rule: str
    line: int
    wrong: str
    right: str
    reason: str


def _load(name: str) -> list[tuple[str, str, str]]:
    rows = []
    for raw in (DATA / name).read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        wrong, right, *rest = raw.split("\t")
        rows.append((wrong, right, rest[0] if rest else ""))
    # 긴 표기부터 바꿔야 '어플리케이션'이 '어플'보다 먼저 잡힌다.
    rows.sort(key=lambda r: len(r[0]), reverse=True)
    return rows


WORDS = _load("words.tsv")
LOANWORDS = _load("loanwords.tsv")
WORD_RE = [(re.compile(re.escape(w)), r, why) for w, r, why in WORDS]
LOAN_RE = [(re.compile(r"(?<![가-힣])" + re.escape(w) + AFTER_LOANWORD), r, why) for w, r, why in LOANWORDS]


def _space_geot(match: re.Match) -> str:
    """'할것같다' → '할 것 같다'. 앞 글자가 관형형(받침 ㄴ·ㄹ, '는', '던')일 때만 '것' 앞을 띄운다."""
    prev = match.group(1)
    if prev and (prev in "는던" or (0xAC00 <= ord(prev) <= 0xD7A3 and (ord(prev) - 0xAC00) % 28 in (4, 8))):
        return prev + " 것 같"
    return prev + "것 같"


def _fix_line(line: str, number: int, fixes: list[Fix]) -> str:
    def sub(pattern: re.Pattern, repl, rule: str, why: str, text: str) -> str:
        def one(match: re.Match) -> str:
            new = repl(match) if callable(repl) else match.expand(repl)
            if new != match.group(0):
                fixes.append(Fix(rule, number, match.group(0), new, why))
            return new
        return pattern.sub(one, text)

    for pattern, right, why in WORD_RE:
        line = sub(pattern, right, "W", why, line)
    for pattern, right, why in LOAN_RE:
        line = sub(pattern, right, "L", why, line)
    for rule, pattern, repl, why in SPACING_RULES:
        if rule == "S002":
            repl = _space_geot
        line = sub(pattern, repl, rule, why, line)

    def date(match: re.Match) -> str:
        year, month, day = match.group(1), int(match.group(3)), int(match.group(4))
        if not (1 <= month <= 12 and 1 <= day <= 31):
            return match.group(0)
        return f"{year}. {month}. {day}."

    line = sub(DATE_RE, date, "D001", "날짜는 '2026. 12. 6.' 형식으로 쓴다", line)
    line = sub(DATE_KO_RE, r"\1년 \2월 \3일", "D002", "연·월·일 사이는 띄어 쓴다", line)
    return line


def check(text: str) -> tuple[str, list[Fix]]:
    fixes: list[Fix] = []
    out = [_fix_line(line, n, fixes) for n, line in enumerate(text.split("\n"), start=1)]
    return "\n".join(out), fixes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="맞춤법·표기 기계 점검")
    parser.add_argument("path", help="글 파일 경로, 표준 입력은 -")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fix", action="store_true", help="고친 전체 글을 출력")
    group.add_argument("--json", action="store_true", help="고칠 곳을 JSON으로 출력")
    args = parser.parse_args(argv)
    text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
    fixed, fixes = check(text)
    if args.fix:
        sys.stdout.write(fixed)
    elif args.json:
        print(json.dumps([asdict(f) for f in fixes], ensure_ascii=False, indent=1))
    else:
        if not fixes:
            print("기계 점검에서 고칠 표기를 찾지 못했습니다. references/llm-judged.md 항목은 직접 확인하세요.")
        for f in fixes:
            print(f"{f.line}행 [{f.rule}] '{f.wrong}' → '{f.right}' ({f.reason})")
    return 1 if fixes else 0


if __name__ == "__main__":
    sys.exit(main())
