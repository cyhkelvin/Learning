#!/usr/bin/env python3
"""把月報的 items.md 轉成單一檔案的 report.html。

用法：pip install markdown && python3 buffer/build.py buffer/2026-12
items.md 開頭要有 title、month、stats（用 | 分隔，每項最後一個字是數字）。
"""
import html
import pathlib
import re
import sys

import markdown

PAGE = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name}</title>
<meta name="claude:search" content="{month}的檢查月報：列出發現、需要決定的項目、查找範圍與結果。">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Noto+Serif+TC:wght@600&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0d0e18);--ink:light-dark(#14110f,#eceaf4);--soft:light-dark(#5b5a63,#a9a8b8);--line:light-dark(#d9d9e0,#33354a);--link:light-dark(#1d2bd8,#a3abff)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 Inter,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}}
header,main{{padding:clamp(28px,4vw,56px) max(5vw,16px,(100% - 1040px)/2)}}
header{{background:#1d2bd8;color:#fff}}
h1,h2{{font-family:"Noto Serif TC","Songti TC",serif;font-weight:600;line-height:1.25;text-wrap:balance}}
h1{{font-size:clamp(30px,5vw,46px);margin-block:8px 28px}}h2{{font-size:26px;margin:48px 0 12px}}
header p{{margin-block:0}}
dl{{display:flex;flex-wrap:wrap;gap:16px 48px;margin-block:0}}dl div{{display:flex;flex-direction:column-reverse}}
dd{{margin:0;font-size:44px;line-height:1.1;font-weight:600}}dt{{font-size:15px}}
p,ul{{max-width:44em}}a{{color:var(--link)}}code{{overflow-wrap:anywhere;font-size:.92em}}
table{{width:100%;border-collapse:collapse;margin-block:16px}}
th,td{{text-align:start;vertical-align:top;padding:12px 16px 12px 0;border-bottom:1px solid var(--line)}}
th{{color:var(--soft);font-weight:600;font-size:14px}}td:first-child{{font-weight:600;min-width:4em}}
@media(max-width:640px){{thead{{display:none}}tr{{display:block;padding-block:12px;border-bottom:1px solid var(--line)}}td{{display:block;border:0;padding:2px 0}}td::before{{content:attr(data-l);display:block;color:var(--soft);font-size:13px;font-weight:400}}}}
</style></head><body>
<header><p>{name}</p><h1>{title}</h1><dl>{stats}</dl></header>
<main>{body}</main></body></html>
"""


def label_cells(table):
    """在每個儲存格記下欄名，手機版改成直排時要用。"""
    heads = [re.sub("<.*?>", "", h) for h in re.findall(r"<th.*?>(.*?)</th>", table[0], re.S)]

    def row(match):
        names = iter(heads)
        return re.sub(r"<td", lambda _: f'<td data-l="{next(names, "")}"', match[0])

    return re.sub(r"<tr>.*?</tr>", row, table[0], flags=re.S)


def main(folder):
    folder = pathlib.Path(folder)
    _, head, body = (folder / "items.md").read_text(encoding="utf-8").split("---\n", 2)
    meta = {k: html.escape(v.strip()) for k, v in (line.split(":", 1) for line in head.strip().splitlines())}
    stats = ""
    for item in meta["stats"].split("|"):
        label, number = item.strip().rsplit(" ", 1)
        stats += f"<div><dt>{label}</dt><dd>{number}</dd></div>"
    content = markdown.markdown(body, extensions=["tables", "sane_lists"])
    content = re.sub(r"<table>.*?</table>", label_cells, content, flags=re.S)
    page = PAGE.format(name=f"{meta['month']}{meta.get('kind', '技術月報')}", month=meta["month"], title=meta["title"], stats=stats, body=content)
    (folder / "report.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
