---
name: hwp-read
description: 한글 문서(.hwp, .hwpx)를 읽어 Markdown으로 바꿀 때 사용한다. 받은 보고서·공문·서식을 요약하거나 검토하거나 다시 쓸 때, 사용자가 HWP/HWPX 파일을 주면 먼저 이 스킬로 내용을 꺼낸다. 표와 병합 셀을 Markdown 표로 살린다.
---

# HWP·HWPX 읽기

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/hwp-read/scripts/read.py 보고서.hwp -o 보고서.md
```

플러그인이 아닌 환경에서는 이 스킬 폴더의 `scripts/read.py`를 실행한다.

## 어떤 도구로 읽나

1. **kordoc**(Node.js): `kordoc` 명령이 있으면 그것을, 없으면 `npx -y kordoc`으로 받아서 쓴다. 처음 한 번은 내려받느라 십여 초 걸린다.
2. **unhwp**(`pip install unhwp`): Node.js가 없을 때. 표는 잘 읽지만 □·○ 같은 줄 앞 기호를 Markdown 목록 기호(`-`)로 바꿔서, 보고서 위계를 검토할 때는 kordoc보다 불리하다.
3. 둘 다 없으면 `.hwp`는 pyhwp의 `hwp5txt`, `.hwpx`는 압축 안 XML에서 문단 글자만 꺼낸다. 표 구조는 잃는다.

순서는 공개 벤치마크 [hwp-parser-bench](https://github.com/RionHwang0/hwp-parser-bench)(정부 보도자료 198건 + 정답 합성 문서) 결과를 따랐다.

- kordoc: HWP 본문 정확도 1위(99.6%), 배포용 문서도 읽음, HWPX 본문·표 글자 100%. 줄 앞 □·○ 기호를 그대로 남겨 보고서 위계가 보인다.
- unhwp: HWPX 표 칸 위치 정확도 1위(99.3%, kordoc 95.1%), 가장 빠름.
- pyhwp `hwp5txt`: HWP 본문 41.9%로 마지막 수단.

벤치마크 결과가 바뀌면 이 순서도 바꾼다.

## 읽은 뒤

- 어떤 도구로 읽었는지(표준 오류의 `[kordoc]` 등)를 사용자에게 한 줄 알린다. unhwp로 읽었으면 위계 기호가 바뀌었을 수 있고, 마지막 수단으로 읽었으면 표가 빠졌다고 말한다.
- 보고서를 검토하려면 `report-review`, 맞춤법은 `korean-spelling` 스킬로 이어 간다.
- 배포용(암호화) 문서나 DRM 문서는 읽지 못할 수 있다. 그때는 한글에서 다른 이름으로 저장(HWPX)해 달라고 요청한다.
