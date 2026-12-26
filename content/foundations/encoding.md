---
title: 字元編碼
track: foundations
stage: 程式語言
type: concept
prereq: []
status: learning
tags: [unicode, encoding]
sources: []
---

文字在電腦裡是位元組，編碼決定怎麼對應。中文常見的問題是 GBK（或 Big5）與 UTF-8 混用而出現亂碼。

## chinese encode
 - [GBK and UTF8](https://kknews.cc/tech/g252r48.html)
 - [unicode](https://blog.miniasp.com/post/2019/01/02/Common-Regex-patterns-for-Unicode-characters)

## 在 Python 裡處理

- `str.encode('unicode-escape')`：印出字串的 Unicode 碼位
- 讀寫檔案時明確指定 `encoding='utf-8'`
- 更多用法見 [[foundations/python/utils|Python 工具與套件]]，命令列轉碼（`iconv`、`unix2dos`）見 [[foundations/shell/bash|Bash 與常用指令]]
