"""스킬의 기계 점검기를 정답이 있는 사례로 잰다.

    python -m benchmarks.run            # 표로 출력
    python -m benchmarks.run --markdown # README에 붙일 Markdown 표
    python -m benchmarks.run --misses   # 틀린 사례 목록

리뷰 점검기(report-review/scripts/lint.py)는 규칙별 정밀도·재현율을,
맞춤법 점검기(korean-spelling/scripts/check.py)는 사례별 정답 일치를 잰다.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).resolve().parent / "cases"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclass가 모듈을 찾을 수 있게
    spec.loader.exec_module(module)
    return module


lint = _load("bogoseo_lint", ROOT / "skills/report-review/scripts/lint.py")
spell = _load("bogoseo_check", ROOT / "skills/korean-spelling/scripts/check.py")


def review() -> tuple[dict, list]:
    cases = json.loads((CASES / "review.json").read_text(encoding="utf-8"))
    tp, fp, fn = Counter(), Counter(), Counter()
    misses = []
    for case in cases:
        found = {f.rule for f in lint.lint(case["text"])}
        expected = set(case["expected"])
        for rule in found & expected:
            tp[rule] += 1
        for rule in found - expected:
            fp[rule] += 1
        for rule in expected - found:
            fn[rule] += 1
        if found != expected:
            misses.append((case["id"], sorted(expected), sorted(found), case.get("note", "")))
    rules = sorted(set(tp) | set(fp) | set(fn))
    table = {r: (tp[r], fp[r], fn[r]) for r in rules}
    table["전체"] = (sum(tp.values()), sum(fp.values()), sum(fn.values()))
    return {"cases": len(cases), "rules": table}, misses


def spelling() -> tuple[dict, list]:
    rows = []
    for raw in (CASES / "spelling.tsv").read_text(encoding="utf-8").splitlines():
        if raw.strip() and not raw.startswith("#"):
            source, expected, kind, *note = raw.split("\t")
            rows.append((source, expected, kind, note[0] if note else ""))
    result = Counter()
    misses = []
    for source, expected, kind, note in rows:
        output, _ = spell.check(source)
        result[f"{kind}_total"] += 1
        if kind == "script":
            if output == expected:
                result["script_fixed"] += 1
            else:
                misses.append(("script", source, expected, output, note))
        elif kind == "ok":
            if output != source:
                result["ok_broken"] += 1
                misses.append(("ok", source, expected, output, note))
        elif kind == "llm":
            if output != source:
                result["llm_touched"] += 1
                if output != expected:
                    misses.append(("llm", source, expected, output, note))
    return dict(result), misses


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "-"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--markdown", action="store_true")
    parser.add_argument("--misses", action="store_true")
    args = parser.parse_args()

    r, r_misses = review()
    s, s_misses = spelling()
    lines = ["### 보고서 리뷰 점검기 (lint.py)", "",
             f"사례 {r['cases']}건. 정밀도 = 찾은 것 중 맞은 비율, 재현율 = 있어야 할 것 중 찾은 비율.", "",
             "| 규칙 | 맞게 찾음 | 잘못 찾음 | 놓침 | 정밀도 | 재현율 |", "|---|---|---|---|---|---|"]
    for rule, (tp, fp, fn) in r["rules"].items():
        lines.append(f"| {rule} | {tp} | {fp} | {fn} | {pct(tp, tp + fp)} | {pct(tp, tp + fn)} |")
    lines += ["", "### 맞춤법 점검기 (check.py)", "",
              "| 사례 종류 | 건수 | 결과 |", "|---|---|---|",
              f"| 기계 점검 대상(틀린 표기) | {s.get('script_total', 0)} | {s.get('script_fixed', 0)}건 정답대로 고침 ({pct(s.get('script_fixed', 0), s.get('script_total', 0))}) |",
              f"| 바른 표기(고치면 안 됨) | {s.get('ok_total', 0)} | {s.get('ok_broken', 0)}건 잘못 고침 |",
              f"| 문맥 판단 대상(되/돼, 로서/로써 등) | {s.get('llm_total', 0)} | 점검기는 손대지 않음, 에이전트 판단 몫 ({s.get('llm_touched', 0)}건 건드림) |"]
    print("\n".join(lines))
    if args.misses:
        print("\n### 틀린 리뷰 사례")
        for case_id, expected, found, note in r_misses:
            print(f"- {case_id}: 정답 {expected}, 점검기 {found} — {note}")
        print("\n### 틀린 맞춤법 사례")
        for kind, source, expected, output, note in s_misses:
            print(f"- [{kind}] {source} → 점검기: {output} / 정답: {expected} — {note}")


if __name__ == "__main__":
    main()
