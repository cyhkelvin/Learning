"""檢查 content/ 的筆記。用法：python3 .claude/skills/check-notes/check_notes.py（在 repo 根目錄執行）

只讀檔、不連網、不改檔。有問題時結束代碼為 1。
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "content")
FIELDS = ["title", "track", "stage", "type", "prereq", "status", "tags", "sources"]
STATUS = {"draft", "learning", "mastered"}
LINK = re.compile(r"(!?)\[\[([^\[\]]+)\]\]")
PRIVATE = {
    "電子郵件": re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    "個人電腦路徑": re.compile(r"/(?:Users|home)/\w[\w.-]*|[A-Za-z]:\\Users\\\w"),
    "疑似金鑰": re.compile(r"\b(?:sk-[\w-]{20,}|gh[pousr]_\w{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16})"),
}


def blank(match):
    """把程式碼換成等長空白，行號不變。"""
    return re.sub(r"[^\n]", " ", match.group())


def main():
    if not ROOT.is_dir():
        sys.exit(f"找不到 {ROOT}，請在 repo 根目錄執行")
    files = sorted(ROOT.rglob("*.md"))
    pages = {f.relative_to(ROOT).with_suffix("").as_posix() for f in files}
    problems, outgoing = [], {}

    def add(file, line, message):
        problems.append(f"{file}:{line} {message}")

    for f in files:
        page = f.relative_to(ROOT).with_suffix("").as_posix()
        text = f.read_text(encoding="utf-8")
        for number, line in enumerate(text.split("\n"), 1):
            for name, pattern in PRIVATE.items():
                if pattern.search(line):
                    add(f, number, f"{name}，確認能不能公開")

        head = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not head:
            add(f, 1, "沒有 frontmatter")
            continue
        meta = dict(re.findall(r"^(\w+):[ \t]*(.*)$", head.group(1), re.M))
        for field in FIELDS:
            if field not in meta and page != "index":
                add(f, 1, f"缺少欄位 {field}")
        if "/" in page and meta.get("track", "").strip("\"'") != page.split("/")[0]:
            add(f, 1, f"track 應該是 {page.split('/')[0]}")
        if "status" in meta and meta["status"].split("#")[0].strip("\"' ") not in STATUS:
            add(f, 1, f"status 不是 {'、'.join(sorted(STATUS))}")
        prereq = re.search(r"^prereq:(.*(?:\n[ \t]*- .*)*)", head.group(1), re.M)
        for target in re.findall(r"[\w./-]*\w", prereq.group(1).split("#")[0]) if prereq else []:
            if target not in pages:
                add(f, 1, f"prereq 找不到 {target}")

        body = re.sub(r"^(```|~~~).*?^\1[^\n]*$|`[^`\n]+`", blank, text, flags=re.S | re.M)
        links = set()
        for number, line in enumerate(body.split("\n"), 1):
            for embed, inner in LINK.findall(line):
                target = re.split(r"\\?\||#", inner)[0].strip()
                if line.lstrip().startswith("|") and re.search(r"(?<!\\)\|", inner):
                    add(f, number, f"表格裡的連結要寫成 \\|：[[{inner}]]")
                if not target or (embed and Path(target).suffix):
                    continue
                if target in pages:
                    links.add(target)
                else:
                    add(f, number, f"連結找不到 {target}")
        outgoing[page] = links - {page}

    for page, links in outgoing.items():
        file = ROOT / f"{page}.md"
        folder = page.split("/")[0]
        if "/" in page and not page.endswith("/index"):
            if not links:
                add(file, 1, "沒有連到任何筆記")
            if page not in outgoing.get(f"{folder}/index", set()):
                add(file, 1, f"{folder}/index.md 沒有列出這篇")

    print("\n".join(problems))
    print(f"檢查 {len(files)} 篇，{len(problems)} 個問題")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
