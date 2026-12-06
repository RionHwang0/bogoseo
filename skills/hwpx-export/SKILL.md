---
name: hwpx-export
description: 개조식 보고서 Markdown을 한글(.hwpx) 또는 Word(.docx) 파일로 만들 때 사용한다. "한글 파일로 줘", "hwpx로 저장", "결재 올릴 파일로 만들어 줘", "워드로 내보내 줘" 같은 요청에 쓴다. 제목·작성 정보·절 제목·□○-· 들여쓰기·표 테두리를 갖춘 보고서 서식으로 저장한다.
---

# HWPX·DOCX 내보내기

## 준비

```bash
pip install python-hwpx python-docx
```

## 실행

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/hwpx-export/scripts/export.py report.md -o report.hwpx
python3 ${CLAUDE_PLUGIN_ROOT}/skills/hwpx-export/scripts/export.py report.md -o report.docx
python3 ${CLAUDE_PLUGIN_ROOT}/skills/hwpx-export/scripts/export.py report.md --both
```

플러그인이 아닌 환경에서는 이 스킬 폴더의 `scripts/export.py`를 실행한다.

## 순서

1. 보고서가 `references/markdown-format.md` 형식인지 확인한다. 아니면 그 형식으로 옮긴다(앞머리에 제목·작성일·부서).
2. 내보내기 전에 `report-review`의 기계 점검과 `korean-spelling` 점검을 돌린다.
3. 내보낸다. HWPX는 저장 전에 구조 검증을 하고, 실패하면 오류를 낸다.
4. 확인한다. HWPX는 `hwp-read` 스킬로 다시 읽어 빠진 내용이 없는지 본다.
5. 파일을 사용자에게 준다. 글꼴과 줄 간격은 회사 서식과 다를 수 있으니, 사내 서식이 따로 있으면 알려 달라고 한 줄 덧붙인다.

## 한계

- 이미지, 각주, 병합 셀, 머리말·꼬리말은 아직 내보내지 않는다.
- 한컴오피스 없이 만든 파일이라, 한글에서 열 때 줄 배치가 조금 다를 수 있다.
- 기관별 서식(결재란, 문서 번호 등)은 템플릿 기여로 늘려 간다.
