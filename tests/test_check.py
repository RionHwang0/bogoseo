from conftest import ROOT, load

check = load("check_under_test", "skills/korean-spelling/scripts/check.py")


def fixed(text):
    return check.check(text)[0]


def test_common_misspellings():
    assert fixed("몇일 뒤 회의") == "며칠 뒤 회의"
    assert fixed("승인이 됬음") == "승인이 됐음"


def test_loanwords_longest_first_and_word_boundary():
    assert fixed("어플리케이션과 어플") == "애플리케이션과 앱"
    assert fixed("어플라이언스 교체") == "어플라이언스 교체"
    assert fixed("컨셉트와 컨셉") == "콘셉트와 콘셉트"


def test_spacing_rules_leave_compounds_alone():
    assert fixed("달성할수 있음") == "달성할 수 있음"
    assert fixed("할수록 좋음") == "할수록 좋음"
    assert fixed("늘어날것같다") == "늘어날 것 같다"
    assert fixed("그것같이 처리") == "그것같이 처리"
    assert fixed("감사해 마지않음") == "감사해 마지않음"
    assert fixed("충족하지않음") == "충족하지 않음"


def test_dates():
    assert fixed("2026-01-15 시행") == "2026. 1. 15. 시행"
    assert fixed("문서번호 2026-123") == "문서번호 2026-123"
    assert fixed("2026년12월6일") == "2026년 12월 6일"


def test_fix_records_line_numbers():
    _, fixes = check.check("정상\n몇일 뒤")
    assert [(f.rule, f.line, f.wrong) for f in fixes] == [("W", 2, "몇일")]


def test_data_files_have_three_columns():
    for name in ("words.tsv", "loanwords.tsv"):
        for raw in (ROOT / "skills/korean-spelling/data" / name).read_text(encoding="utf-8").splitlines():
            if raw.strip() and not raw.startswith("#"):
                assert len(raw.split("\t")) == 3, raw
