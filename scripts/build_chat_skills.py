#!/usr/bin/env python
"""Claudeチャット（claude.ai）へ渡すスキルの一式を作る。

チャットは、スキルのフォルダの中しか読めない。そこで、スキルのフォルダ（SKILL.md と
references）に、SKILL.md が指す正本の写しを references へ足した一式を作る。
写しの1行目に、正本の名前・写した日・正本のハッシュを書く。

- 中身は、コミット済みの版（HEAD）から取る。作業中の変更は入れない。
- 出力先は引数で渡す（既定は Dropbox の drafts\\事業設計仮説\\チャットへ渡すスキル_YYYYMMDD）。
- `--check <一覧.md>` で、前に作った一式が、今の正本より古くなっていないかを見る。

使い方：
  python scripts/build_chat_skills.py [出力先フォルダ]
  python scripts/build_chat_skills.py --check <出力先フォルダ>/一覧.md
"""
import datetime
import hashlib
import io
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# スキル名 → references に写す正本（リポジトリからの相対パス）
SKILLS = {
    "grow3-judgment": [],
    "coaching-training": ["grow3-training-design-os.md", "grow3-coaching-training-os.md"],
    "sns-repurpose": ["grow3-blog-writing-context.md"],
    "hr-system-design": ["grow3-hr-system-design-os.md", "grow3-frameworks.md",
                         "grow3-marketing-os.md", "grow3-support-os.md"],
    "brand-review": ["grow3-marketing-os.md"],
    "blog-writing": ["grow3-blog-writing-context.md", "grow3-blog-concept-map.md"],
}
SKIP_DIRS = ("evals/",)


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), check=True, capture_output=True).stdout


def head_files(prefix):
    out = git("ls-tree", "-r", "--name-only", "-z", "HEAD", "--", prefix).decode("utf-8")
    return [p for p in out.split("\0") if p]


def sha(data):
    return hashlib.sha256(data).hexdigest()[:16]


def build(out_dir):
    today = datetime.date.today().isoformat()
    commit = git("rev-parse", "--short", "HEAD").decode().strip()
    rows = []
    for skill, canon in SKILLS.items():
        base = ".claude/skills/%s/" % skill
        for path in head_files(base):
            rel = path[len(base):]
            if rel.startswith(SKIP_DIRS):
                continue
            dst = os.path.join(out_dir, skill, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(git("show", "HEAD:" + path))
        for c in canon:
            data = git("show", "HEAD:" + c)
            h = sha(data)
            dst = os.path.join(out_dir, skill, "references", os.path.basename(c))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            head = "<!-- 正本 %s の写し。写した日 %s。正本のハッシュ %s（コミット %s）。直すのは正本。この写しは直さない。 -->\n" % (c, today, h, commit)
            with open(dst, "wb") as f:
                f.write(head.encode("utf-8") + data)
            rows.append((skill, c, h))
        rows.append((skill, base + "SKILL.md", sha(git("show", "HEAD:" + base + "SKILL.md"))))
    lines = [
        "# チャットへ渡すスキルの一覧（%s、コミット %s）" % (today, commit),
        "",
        "- 作ったもの：`scripts/build_chat_skills.py`（リポジトリ grow3-knowledge）。手で書き分けていない。",
        "- 各フォルダが、スキル1本。SKILL.md はリポジトリと同じ。`references` に、SKILL.md が指す正本の写しが入っている。",
        "- 正本を変えたら、もう一度このスクリプトを流して、一式を作り直す。古いかどうかは `--check` で分かる。",
        "",
        "| スキル | 元のファイル | ハッシュ |",
        "|---|---|---|",
    ]
    lines += ["| %s | %s | %s |" % r for r in rows]
    with io.open(os.path.join(out_dir, "一覧.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("作成: %s（スキル %d本）" % (out_dir, len(SKILLS)))


def check(listing):
    stale = 0
    for line in io.open(listing, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("スキル", "---"):
            continue
        skill, path, h = cells
        now = sha(git("show", "HEAD:" + path))
        if now != h:
            stale += 1
            print("古い: %s（%s）" % (path, skill))
    print("結果: 古いもの %d件" % stale)
    return 1 if stale else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args and args[0] == "--check":
        sys.exit(check(args[1]))
    out = args[0] if args else os.path.join(
        os.path.expanduser("~"), "Dropbox", "grow3-knowledge_workspace", "drafts", "事業設計仮説",
        "チャットへ渡すスキル_" + datetime.date.today().strftime("%Y%m%d"))
    build(out)


if __name__ == "__main__":
    main()
