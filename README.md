# bogoseo — 결재 보고서를 한글 파일로 완성하는 에이전트 스킬

[![CI](https://github.com/RionHwang0/bogoseo/actions/workflows/ci.yml/badge.svg)](https://github.com/RionHwang0/bogoseo/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![good first issues](https://img.shields.io/github/issues/RionHwang0/bogoseo/good%20first%20issue?label=good%20first%20issues)](https://github.com/RionHwang0/bogoseo/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)

한국 회사·기관에서 실제로 올리는 **결재 보고서**를 AI 에이전트가 쓰고, 점검하고, **한글(HWPX)·Word 파일**로 내보내게 하는 스킬 모음입니다.

- 기획안, 결과 보고, 품의서, 회의록, 1페이지 보고서 틀
- 개조식(□ → ○ → - → ·), 두괄식, 수치·담당·기한 규칙
- 기계로 잡을 수 있는 문제는 점검기가 찾고, 판단할 문제는 점검표로 검토
- 맞춤법·띄어쓰기·외래어·날짜 표기 점검(문서가 외부 서비스로 나가지 않음)
- 받은 HWP/HWPX 보고서 읽기

점검기의 정확도는 정답이 있는 사례로 재서 아래에 공개합니다.

## 스킬

| 스킬 | 하는 일 |
|---|---|
| [`report-write`](skills/report-write/SKILL.md) | 보고서 종류별 틀과 작성 규칙으로 개조식 보고서를 씀 |
| [`report-review`](skills/report-review/SKILL.md) | 기계 점검기(`lint.py`, 규칙 R001~R008) + 판단 점검표(R009~R016)로 검토 |
| [`korean-spelling`](skills/korean-spelling/SKILL.md) | 확실한 오류는 `check.py`로 고치고, 되/돼·로서/로써처럼 문맥이 필요한 것은 에이전트가 판단 |
| [`hwpx-export`](skills/hwpx-export/SKILL.md) | 보고서 Markdown → `.hwpx`, `.docx` (제목, 작성 정보, 들여쓰기, 표 테두리) |
| [`hwp-read`](skills/hwp-read/SKILL.md) | `.hwp`, `.hwpx` → Markdown (kordoc, 없으면 unhwp·pyhwp) |

## 설치

### Claude Code

```text
/plugin marketplace add RionHwang0/bogoseo
/plugin install bogoseo@bogoseo
```

### 다른 에이전트(Codex, Cursor 등)

`skills/` 아래 폴더들을 에이전트가 읽는 스킬 폴더(예: 프로젝트의 `.claude/skills/`)에 복사하세요. 각 스킬은 `SKILL.md` 하나와 참고 자료, 스크립트로 되어 있어 SKILL.md를 읽을 수 있는 에이전트라면 쓸 수 있습니다.

### 파이썬 패키지

```bash
pip install python-hwpx python-docx   # 한글·Word 내보내기
pip install unhwp                      # 선택: Node.js 없이 HWP/HWPX 읽기
```

점검기(`lint.py`, `check.py`)는 표준 라이브러리만 씁니다. HWP 읽기는 Node.js가 있으면 `npx -y kordoc`을 씁니다.

## 써 보기

```text
지난 두 달 회의록 자동 작성 시범 결과로 1페이지 보고서 써 줘.
시간은 건당 42분에서 15분으로 줄었고, 3개 부서 46명이 참여했어. 한글 파일로 줘.
```

에이전트는 `report-write`의 1페이지 틀로 초안을 쓰고, `report-review`와 `korean-spelling`으로 점검한 뒤, `hwpx-export`로 `.hwpx`를 만듭니다. 결과 예시는 [`examples/`](examples/)에 있습니다([Markdown](examples/one-page-report.md), [HWPX](examples/one-page-report.hwpx), [DOCX](examples/one-page-report.docx)).

점검기만 따로 돌릴 수도 있습니다.

```bash
python3 skills/report-review/scripts/lint.py 보고서.md                      # 기계 점검 결과
python3 skills/korean-spelling/scripts/check.py 보고서.md                   # 고칠 곳 목록
python3 skills/korean-spelling/scripts/check.py 보고서.md --fix > 고친.md   # 고친 전체 글
python3 skills/hwpx-export/scripts/export.py 보고서.md --both               # 보고서.hwpx, 보고서.docx
```

## 정확도

`python -m benchmarks.run`으로 다시 잴 수 있습니다. 사례는 [`benchmarks/cases/`](benchmarks/cases/)에 있습니다.

#### 보고서 리뷰 점검기 (lint.py)

사례 63건. 정밀도 = 찾은 것 중 맞은 비율, 재현율 = 있어야 할 것 중 찾은 비율.

| 규칙 | 맞게 찾음 | 잘못 찾음 | 놓침 | 정밀도 | 재현율 |
|---|---|---|---|---|---|
| R001 | 5 | 0 | 0 | 100.0% | 100.0% |
| R002 | 6 | 0 | 0 | 100.0% | 100.0% |
| R003 | 1 | 0 | 0 | 100.0% | 100.0% |
| R004 | 5 | 1 | 1 | 83.3% | 83.3% |
| R005 | 4 | 0 | 0 | 100.0% | 100.0% |
| R006 | 4 | 0 | 0 | 100.0% | 100.0% |
| R007 | 4 | 0 | 0 | 100.0% | 100.0% |
| R008 | 6 | 0 | 1 | 100.0% | 85.7% |
| 전체 | 35 | 1 | 2 | 97.2% | 94.6% |

#### 맞춤법 점검기 (check.py)

| 사례 종류 | 건수 | 결과 |
|---|---|---|
| 기계 점검 대상(틀린 표기) | 68 | 67건 정답대로 고침 (98.5%) |
| 바른 표기(고치면 안 됨) | 12 | 0건 잘못 고침 |
| 문맥 판단 대상(되/돼, 로서/로써 등) | 10 | 점검기는 손대지 않음, 에이전트 판단 몫 (0건 건드림) |

**읽을 때 주의:** 사례는 아직 규칙을 만든 사람이 직접 썼습니다. 그래서 이 숫자는 "규칙이 의도대로 동작하는가"를 재는 회귀 시험에 가깝고, 실제 보고서에서의 정확도는 더 낮을 수 있습니다. 실제 보고서에서 나온(민감 정보를 지운) 사례를 보내 주시면 숫자가 더 정직해집니다. 놓치는 사례도 일부러 넣어 두었습니다(예: 배경 절의 "필요함"을 결론 신호로 잘못 읽는 경우, 목록에 없는 모호한 표현). R008(두괄식)은 0.1.1에서 절 제목만 보던 방식을 첫 절 본문까지 보도록 바꾸면서 사례 11건을 함께 더했습니다. 규칙과 사례를 같은 사람이 같이 만든 것이라 재현율 85.7%는 낙관적인 값입니다.

## 기여하기

작은 기여를 환영합니다. PR 하나로 끝나는 일이 대부분입니다.

- **보고서 틀 추가:** 업종·기관별 품의서, 보고서 양식(금융, 공공, 제조, 병원 등)
- **점검 규칙 추가:** 규칙 설명 + 나쁜 예·좋은 예 + 벤치마크 사례
- **맞춤법 쌍 추가:** 자주 틀리는 표기와 시험 사례
- **한글 서식 추가:** 기관별 보고서 서식(글꼴, 여백, 결재란)
- **문서 번역·개선**

처음이라면 [첫 기여 가이드](CONTRIBUTING.md#첫-기여-가이드)부터 보세요. [CONTRIBUTING.md](CONTRIBUTING.md)와 [입문용 이슈](https://github.com/RionHwang0/bogoseo/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)를 보세요. 질문과 아이디어는 [Discussions](https://github.com/RionHwang0/bogoseo/discussions)에 남겨 주세요.

## English

**bogoseo** (보고서, "report") is a set of agent skills for writing Korean workplace approval reports — proposals, result reports, purchase requests (품의서), meeting minutes and one-page reports — in the bullet-point style Korean organizations use (개조식, □ → ○ → - → ·, conclusion first), reviewing them with a deterministic linter plus a judgment checklist, checking Korean spelling locally, and exporting them to Hangul (`.hwpx`) and Word (`.docx`) files. It also reads incoming `.hwp`/`.hwpx` files. Install in Claude Code with `/plugin marketplace add RionHwang0/bogoseo` and `/plugin install bogoseo@bogoseo`, or copy `skills/` into any agent that reads `SKILL.md`. Accuracy of the linters is measured on labeled cases (see above). Contributions — templates, rules, spelling pairs, HWPX styles, translations — are welcome; see the good-first-issue list.

## 라이선스

MIT. 내보내기는 [python-hwpx](https://github.com/airmang/python-hwpx)(Apache-2.0)와 [python-docx](https://github.com/python-openxml/python-docx)(MIT), 읽기는 [kordoc](https://github.com/chrisryugj/kordoc)·[unhwp](https://github.com/iyulab/unhwp)·[pyhwp](https://github.com/mete0r/pyhwp)를 설치해서 씁니다(이 저장소에 포함하지 않음).
