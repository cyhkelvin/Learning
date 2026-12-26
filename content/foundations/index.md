---
title: Foundations（先修）
track: foundations
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

進入主線前要會的東西：程式語言、統計、演算法與開發工具。已經熟悉的可以跳過，遇到不懂的再回來查。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。先會 Python、SQL 與 Git 就能開始看 [[data/index|Data]]；統計在看 [[model/index|Model]] 之前補上。

```mermaid
flowchart LR
  subgraph s0["程式語言"]
    n0["字元編碼"]
    n1["Python 核心概念"]
    n2["Python 工具與套件"]
    n3["SQL 與 PostgreSQL 指令"]
  end
  subgraph s1["Shell"]
    n4["Bash 與常用指令"]
    n5["zsh 終端機配色"]
  end
  subgraph s2["開發工具"]
    n6["Conda 環境管理"]
    n7["編輯器與 Notebook"]
    n8["Git 與 GitHub"]
    n9["Markdown 與 HackMD"]
  end
  subgraph s3["統計"]
    n10["敘述統計與抽樣"]
    n11["經驗法則與柴比雪夫不等式"]
    n12["排列組合與機率"]
    n13["隨機變數與期望值"]
    n14["動差與動差生成函數"]
  end
  subgraph s4["演算法"]
    n15["演算法與資料結構"]
  end
  subgraph s5["軟體工程"]
    n16["軟體工程基礎"]
  end
  n1 --> n2
  n4 --> n5
  n1 --> n6
  n10 --> n11
  n10 --> n12
  n12 --> n13
  n13 --> n14
  n1 --> n15
  n1 --> n16
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 程式語言 | [[foundations/encoding\|字元編碼]] | 概念 | — | 學習中 |
| 程式語言 | [[foundations/python/concepts\|Python 核心概念]] | 概念 | — | 學習中 |
| 程式語言 | [[foundations/python/utils\|Python 工具與套件]] | 技術 | [[foundations/python/concepts\|Python 核心概念]] | 學習中 |
| 程式語言 | [[foundations/sql\|SQL 與 PostgreSQL 指令]] | 技術 | — | 學習中 |
| Shell | [[foundations/shell/bash\|Bash 與常用指令]] | 技術 | — | 學習中 |
| Shell | [[foundations/shell/zsh-colors\|zsh 終端機配色]] | 技術 | [[foundations/shell/bash\|Bash 與常用指令]] | 草稿 |
| 開發工具 | [[foundations/tools/conda\|Conda 環境管理]] | 技術 | [[foundations/python/concepts\|Python 核心概念]] | 學習中 |
| 開發工具 | [[foundations/tools/editors\|編輯器與 Notebook]] | 技術 | — | 學習中 |
| 開發工具 | [[foundations/tools/git\|Git 與 GitHub]] | 技術 | — | 學習中 |
| 開發工具 | [[foundations/tools/markdown\|Markdown 與 HackMD]] | 技術 | — | 學習中 |
| 統計 | [[foundations/statistics/descriptive\|敘述統計與抽樣]] | 概念 | — | 學習中 |
| 統計 | [[foundations/statistics/chebyshev\|經驗法則與柴比雪夫不等式]] | 概念 | [[foundations/statistics/descriptive\|敘述統計與抽樣]] | 學習中 |
| 統計 | [[foundations/statistics/probability\|排列組合與機率]] | 概念 | [[foundations/statistics/descriptive\|敘述統計與抽樣]] | 學習中 |
| 統計 | [[foundations/statistics/random-variable\|隨機變數與期望值]] | 概念 | [[foundations/statistics/probability\|排列組合與機率]] | 學習中 |
| 統計 | [[foundations/statistics/moment\|動差與動差生成函數]] | 概念 | [[foundations/statistics/random-variable\|隨機變數與期望值]] | 學習中 |
| 演算法 | [[foundations/algorithms\|演算法與資料結構]] | 概念 | [[foundations/python/concepts\|Python 核心概念]] | 學習中 |
| 軟體工程 | [[foundations/software-engineering\|軟體工程基礎]] | 概念 | [[foundations/python/concepts\|Python 核心概念]] | 學習中 |

## 還沒寫的主題

- 機率分佈與假設檢定
- 網路基礎（HTTP、DNS、TLS）
