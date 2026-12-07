# 기여 안내

bogoseo는 작은 기여가 모여 자라는 저장소입니다. 처음 오픈소스에 기여하는 분도 환영합니다. 대부분 PR 하나, 파일 한두 개로 끝납니다.

## 첫 기여 가이드

오픈소스 PR이 처음이어도 아래 순서대로 하면 됩니다.

1. [입문용 이슈](https://github.com/RionHwang0/bogoseo/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)에서 하나를 고릅니다. 이슈마다 **완료 기준**이 적혀 있습니다.
2. 이슈에 "제가 해 보겠습니다"라고 댓글을 남깁니다. 다른 사람과 겹치지 않게 담당자로 지정해 드립니다. 일주일 동안 소식이 없으면 다시 열어 둡니다.
3. 저장소를 포크하고 브랜치를 만듭니다(예: `template/finance-approval`).
4. 아래 "기여 종류"의 안내대로 파일을 고치고, `pytest -q`와 `python -m benchmarks.run`을 돌립니다.
5. PR을 엽니다. 본문에 이슈 번호(`Closes #12`)와 무엇을 확인했는지 적어 주세요.
6. 보통 **하루 안에** 리뷰합니다. 고칠 곳은 구체적으로 알려 드리고, 작은 표현 차이는 병합하면서 직접 다듬기도 합니다.

막히면 이슈 댓글이나 [Discussions](https://github.com/RionHwang0/bogoseo/discussions)에 편하게 물어보세요. 실제 회사 보고서를 예시로 쓸 때는 회사·사람 이름과 내부 숫자를 반드시 지워 주세요.

## 시작

```bash
git clone https://github.com/<내 계정>/bogoseo.git
cd bogoseo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python -m benchmarks.run
```

## 기여 종류

### 1. 보고서 틀 추가 (`skills/report-write/references/templates/`)

- 업종·기관별 변형은 `<종류>-<업종>.md`로 만듭니다. 예: `approval-request-finance.md`(금융권 상품 출시 품의서).
- 앞머리(`title`, `date`, `department`, `author`)와 [내보내기 형식](skills/hwpx-export/references/markdown-format.md)을 지킵니다.
- 칸은 `(무엇을 쓸지)`처럼 괄호로 안내합니다. 실제 회사·사람 이름, 내부 정보는 넣지 않습니다.
- `skills/report-write/SKILL.md`의 표에 한 줄을 더합니다.
- `python3 skills/report-review/scripts/lint.py <틀>`로 점검해 봅니다(괄호 안내문 때문에 나오는 경고는 괜찮습니다).

### 2. 점검 규칙 추가 (`skills/report-review/references/checklist.md`)

- 새 규칙은 마지막 번호 다음 ID를 씁니다(현재 R016 다음은 R017). 있는 ID는 바꾸지 않습니다.
- **왜**, **나쁨**, **좋음** 예시를 씁니다.
- 기계로 확실히 잡을 수 있으면 `scripts/lint.py`에 넣고, 아니면 점검표에만 둡니다.
- `benchmarks/cases/review.json`에 사례를 최소 세 개 더합니다: 잡아야 하는 것 둘, 잡으면 안 되는 것 하나.

### 3. 맞춤법 쌍 추가 (`skills/korean-spelling/data/`)

- `words.tsv`(일반 낱말)나 `loanwords.tsv`(외래어)에 `틀린 표기<TAB>바른 표기<TAB>설명` 한 줄.
- **어느 문맥에서도 틀린 표기만** 넣습니다. 다른 낱말 안에 들어갈 수 있는 짧은 표기(예: `구지`는 `대구지역` 안에도 있음)는 넣지 않습니다.
- 문맥에 따라 맞을 수 있는 쌍은 `references/llm-judged.md`에 씁니다.
- 근거는 국립국어원 표준국어대사전·한글 맞춤법·외래어 표기법입니다. 설명 칸에 근거를 적어 주세요.
- `benchmarks/cases/spelling.tsv`에 사례를 더합니다(`script` 또는 `ok`, `llm`).

### 4. 한글 서식 추가 (`skills/hwpx-export/`)

- `scripts/export.py`의 `STYLE` 값을 바꾸거나 새 스타일을 추가합니다(예: 공공기관 보고서 서식).
- 한글에서 열어 본 화면 캡처를 PR에 붙여 주세요.

### 5. 문서 개선·번역

- 오탈자, 더 쉬운 설명, 영어 문서 등.

## PR 규칙

- PR 하나에 한 가지 변경.
- `pytest -q`와 `python -m benchmarks.run`이 통과해야 합니다. 벤치마크 숫자가 바뀌면 README의 표도 함께 고칩니다.
- 실제 보고서를 사례로 쓸 때는 회사·사람·금액 등 식별 정보를 바꾸거나 지웁니다.
- AI 도구로 만든 기여도 환영합니다. 내용을 직접 확인하고 책임질 수 있으면 됩니다.

## 이슈

- 버그나 제안은 이슈 양식을 써 주세요.
- 하고 싶은 이슈가 있으면 댓글로 알려 주세요. 겹치지 않게 맡겨 드립니다.

## 행동 강령

[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)를 따릅니다.
