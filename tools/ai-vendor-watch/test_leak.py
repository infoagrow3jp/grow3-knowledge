# -*- coding: utf-8 -*-
"""公開前の確かめ（公開しない語の照合）の試験。語はすべて架空。
実行: このフォルダで py -3 -X utf8 -m pytest -q test_leak.py -p no:cacheprovider"""
import json
import sys
from pathlib import Path

import openpyxl
import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402


@pytest.fixture
def home(tmp_path, monkeypatch):
    dirs = tmp_path / "顧客"
    for n in ("株式会社みほん工業", "㈱てすと電気", "例山林業㈲", "一般財団法人かくう協会", "合同会社Ｓａｍｐｌｅｎ", "かくう医院（医療法人れい会）",
              "進行表", "見学会", "あいまい一式"):
        (dirs / n).mkdir(parents=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "札付け"
    ws.append(["番号", "語", "元のフォルダ名", "MFの見立て", "小林さんの札", "メモ"])
    for w, mf, own in (("みほん工業", "会社の名前", None), ("㈱てすと電気", "会社の名前", None), ("例山林業㈲", "会社の名前", None),
                       ("一般財団法人かくう協会", "会社の名前", None), ("Ｓａｍｐｌｅｎ", "会社の名前", None), ("かくう医院", "会社の名前", None),
                       ("れい会", "会社の名前", None), ("進行表", "ふつうの言葉", None), ("見学会", "ふつうの言葉", None), ("あいまい一式", "分からない", None)):
        ws.append([None, w, None, mf, own, None])
    wb.save(tmp_path / "札.xlsx")
    (tmp_path / "config.json").write_text(json.dumps({"leak_check": {
        "name_dirs": [str(dirs)], "words": [], "ignore": ["外した語"], "tags_file": "札.xlsx"}}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(run, "HOME", tmp_path)
    monkeypatch.setenv("USERNAME", "zz")
    return tmp_path


def stops(text):
    return bool(run.leak_scan(text))


def test_ordinary_word_alone_passes_but_company_form_stops(home):
    for w in ("進行表", "見学会"):
        assert not stops(f"新しい{w}の書き方が変わった")
        for t in (f"株式会社{w}", f"{w}株式会社", f"㈱{w}", f"{w}㈲", f"有限会社 {w}", f"{w}様", f"{w} 御中", f"(株){w}"):
            assert stops(f"前 {t} 後"), t
    assert not stops("進行表様々な形")                    # 「様々」は敬称ではない


def test_company_and_unknown_always_stop(home):
    for w in ("みほん工業", "かくう医院", "れい会", "あいまい一式"):
        assert stops(f"前{w}後"), w


def test_holes_are_closed(home):
    """㈱・㈲・法人の語を付けずに書いても、半角・大文字小文字が違っても止まる。"""
    for t in ("てすと電気", "例山林業", "かくう協会", "Samplen", "SAMPLEN", "Ｓａｍｐｌｅｎ", "株式会社てすと電気"):
        assert stops(f"前 {t} 後"), t


def test_new_folder_stops_until_tagged(home):
    assert not stops("あたらしい屋の話")
    (home / "顧客" / "あたらしい屋").mkdir()
    assert stops("あたらしい屋の話")
    assert run.leak_words()["あたらしい屋"] == "まだ見ていない"


def test_owner_tag_wins(home):
    wb = openpyxl.load_workbook(home / "札.xlsx")
    ws = wb.active
    for r in ws.iter_rows(min_row=2):
        if r[1].value == "あいまい一式":
            r[4].value = "ふつうの言葉"
        if r[1].value == "進行表":
            r[4].value = "会社の名前"
    wb.save(home / "札.xlsx")
    assert not stops("あいまい一式の話") and stops("進行表の話")


def test_missing_or_broken_tags_file_stops_everything(home):
    (home / "札.xlsx").write_bytes(b"broken")
    for w in ("進行表", "みほん工業", "あいまい一式"):
        assert stops(f"前{w}後"), w


def test_other_kinds_still_stop_and_public_text_never_has_the_word(home):
    assert "鍵らしい文字列" in run.leak_scan("AKIA" + "A" * 16)
    assert "個人のパス" in run.leak_scan("C:\\Users\\abc")
    out = run.leak_scan("みほん工業と、かくう医院の話")
    assert out == ["顧客名など（2語）"]


def test_stopped_words_go_only_to_private_file(home):
    run.leak_record("claude-usage", "みほん工業の話")
    rec = [json.loads(x) for x in (home / "leak_hits.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rec[0]["words"][0]["word"] == "みほん工業" and rec[0]["words"][0]["tag"] == "会社の名前"
