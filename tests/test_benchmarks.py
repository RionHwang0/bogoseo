import subprocess
import sys

from conftest import ROOT


def test_benchmark_runner():
    result = subprocess.run([sys.executable, "-m", "benchmarks.run"], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "보고서 리뷰 점검기" in result.stdout
