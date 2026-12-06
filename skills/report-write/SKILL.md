---
name: report-write
description: 한국 회사·기관의 결재 보고서를 개조식으로 쓸 때 사용한다. 기획안, 결과 보고, 품의서, 회의록, 1페이지 보고서를 □·○·- 위계와 두괄식으로 작성한다. "보고서 써 줘", "품의서 초안", "회의록 정리", "1장짜리 보고서로 만들어 줘" 같은 요청에 쓴다. 한글(HWPX)이나 Word 파일이 필요하면 작성 뒤 hwpx-export 스킬로 내보낸다.
---

# 보고서 작성

## 1. 종류를 고른다

| 요청 | 틀 |
|---|---|
| 새 일을 하자고 제안, 예산·인력 승인 | `references/templates/plan.md` (기획안) |
| 끝난 일의 결과와 성과를 알림 | `references/templates/result.md` (결과 보고) |
| 돈을 쓰거나 계약하기 전 승인 | `references/templates/approval-request.md` (품의서) |
| 회의 내용과 결정 사항 기록 | `references/templates/minutes.md` (회의록) |
| 바쁜 결재자를 위한 한 장 요약 | `references/templates/one-page.md` (1페이지 보고서) |

어느 것인지 분명하지 않으면 사용자에게 한 번만 묻는다. 업종별 변형이 `references/templates/` 아래에 있으면 그것을 먼저 쓴다.

## 2. 재료를 확인한다

쓰기 전에 다음이 있는지 본다. 없으면 지어내지 말고 `(확인 필요: 예산 금액)`처럼 빈칸으로 남긴 뒤 마지막에 목록으로 알려 준다.

- 무엇을 결정해 달라는지(승인, 보고만, 의견 요청)
- 수치: 금액, 기간, 인원, 성과 지표와 기준 시점
- 담당 부서와 기한
- 근거 자료의 출처

## 3. 규칙대로 쓴다

`references/rules.md`를 따른다. 핵심만 적으면:

- **두괄식:** 첫 절에 결론·건의를 쓴다.
- **위계 기호:** □ → ○ → - → · 순서로 한 단계씩 내려간다. 참고는 ※.
- **개조식 종결:** `~함`, `~임`, 명사형(`~ 추진`, `~ 예정`)으로 끝낸다. `~습니다`를 쓰지 않는다.
- **숫자:** 천 단위 쉼표, 단위, 기준 시점. 날짜는 `2026. 12. 6.`
- **할 일:** 담당과 기한을 괄호로 붙인다.

## 4. 점검한다

다 쓰면 `report-review` 스킬의 기계 점검을 돌려 R001~R008을 고친다.

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/report-review/scripts/lint.py report.md
```

## 5. 결과물

- 기본은 Markdown이다. 형식은 `hwpx-export` 스킬의 `references/markdown-format.md`를 따른다. 그래야 한글·Word로 바로 내보낼 수 있다.
- 사용자가 한글이나 Word 파일을 원하면 `hwpx-export` 스킬로 내보낸다.
