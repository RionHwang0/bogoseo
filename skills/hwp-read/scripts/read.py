#!/usr/bin/env python3
"""HWP·HWPX 파일을 Markdown으로 읽는다.

    python3 read.py 보고서.hwpx              # Markdown을 표준 출력으로
    python3 read.py 보고서.hwp -o 보고서.md

순서: kordoc(Node.js) → unhwp(pip) → pyhwp hwp5txt 또는 압축 안 XML(글자만).
kordoc 명령이 없으면 `npx -y kordoc`으로 받아서 쓴다. kordoc을 먼저 쓰는 까닭은 SKILL.md에 있다.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def with_kordoc(path: Path) -> str | None:
    env = dict(os.environ)
    # kordoc의 OCR용 선택 패키지(onnxruntime) 내려받기를 건너뛴다. 글 추출에는 필요 없다.
    env.setdefault("ONNXRUNTIME_NODE_INSTALL", "skip")
    if shutil.which("kordoc"):
        cmd = ["kordoc", str(path)]
    elif shutil.which("npx"):
        cmd = ["npx", "-y", "kordoc", str(path)]
    else:
        return None
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0 or not result.stdout.strip():
        sys.stderr.write(result.stderr[-2000:])
        return None
    return result.stdout


def with_unhwp(path: Path) -> str | None:
    try:
        import unhwp  # pip install unhwp
    except ImportError:
        return None
    try:
        return unhwp.to_markdown(str(path))
    except Exception as error:  # 배포용·손상 문서 등
        sys.stderr.write(f"unhwp: {error}\n")
        return None


def with_pyhwp(path: Path) -> str | None:
    tool = shutil.which("hwp5txt")
    if not tool:
        return None
    result = subprocess.run([tool, str(path)], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def hwpx_text(path: Path) -> str:
    """kordoc이 없을 때 HWPX 본문 글자만 문단 단위로 꺼낸다(표 구조는 잃는다)."""
    out = []
    with zipfile.ZipFile(path) as z:
        sections = sorted(n for n in z.namelist() if re.match(r"Contents/section\d+\.xml$", n))
        for name in sections:
            xml = z.read(name).decode("utf-8")
            for para in re.findall(r"<hp:p\b.*?</hp:p>", xml, flags=re.S):
                text = "".join(re.findall(r"<hp:t>(.*?)</hp:t>", para, flags=re.S))
                text = re.sub(r"<[^>]+>", "", text)
                if text.strip():
                    out.append(text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
    return "\n\n".join(out) + "\n"


def read(path: Path) -> tuple[str, str]:
    order = [("kordoc", with_kordoc), ("unhwp", with_unhwp)]
    if path.suffix.lower() == ".hwp":
        order.append(("pyhwp(hwp5txt)", with_pyhwp))
    for engine, reader in order:
        text = reader(path)
        if text is not None and text.strip():
            return text, engine
    if path.suffix.lower() == ".hwpx":
        return hwpx_text(path), "hwpx-xml"
    raise SystemExit("HWP를 읽으려면 Node.js(kordoc), unhwp(pip install unhwp), pyhwp 중 하나가 필요합니다.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HWP/HWPX → Markdown")
    parser.add_argument("path")
    parser.add_argument("-o", "--output")
    args = parser.parse_args(argv)
    text, engine = read(Path(args.path))
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"{args.output} ({engine})", file=sys.stderr)
    else:
        sys.stdout.write(text)
        print(f"[{engine}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
