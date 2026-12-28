---
title: "概念圖 skill: 把抽象機制畫成一張圖"
track: lab
stage: 研究中
type: concept
prereq: [lab/skill-selection]
status: draft
tags: [agent-skills, diagram, svg, mermaid, visualization]
sources:
  - https://bytebytego.com/guides
  - https://github.com/ByteByteGoHq/system-design-101
  - https://blog.bytebytego.com/p/ep216-rags-vs-agents
  - https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/creative/creative-concept-diagrams
  - https://github.com/yizhiyanhua-ai/fireworks-tech-graph
  - https://github.com/cathrynlavery/diagram-design
---

ByteByteGo 的圖解常常一張就講清楚一個概念。能不能把這種**安排資訊的方法**寫成 skill，讓 AI 替這個網站的筆記畫圖？

第一版已經寫好，並用它的規則畫了四張圖。目前只有同一個作者自己試過，還沒有盲測，不能說它比其他 skill 好。

## 第一版的成果

**機制**：兩個階段共用中間的一樣東西。用在 [[model/llm-inference|LLM 推論原理]]。

![LLM 推論的兩個階段：prefill 一次讀完輸入並寫入 KV cache，decode 每次讀 cache 產生一個 token](../model/images/llm-inference.svg)

**前後對比**：兩邊畫一樣的東西，只有中間不同。用在 [[agent/mcp|MCP]]。

![沒有 MCP 時，3 個應用接 4 個工具要寫 12 個串接；有 MCP 時只要 3 + 4 個](../agent/images/mcp.svg)

另外兩張在 [[agent/memory-and-context|記憶與 context 管理]]（組成）與 [[model/fine-tuning|微調]]（對比）。

## 參考了什麼

| 觀察到的做法 | 寫進 skill 的規則 |
|---|---|
| 一張圖只講一個主題 | 先寫下「問題、答案、看得見的差別」三句話，寫不出來就不畫 |
| 流程用編號帶著走，並跟著一個具體例子 | 編號只用在真的有先後的步驟；用真實的字詞，不用 A、B |
| 比較時左右並排、項目對齊 | 兩邊畫同樣的東西，只留一處不同 |
| 顏色區分角色 | 顏色有固定意思，重點色只給重點 |

觀察來自 ByteByteGo 的文章文字，以及網路上別人整理的風格指南。這次**沒有逐張分析原圖**，所以對視覺細節的歸納還很粗略。

> [!warning] 版權
> ByteByteGo 的公開圖庫採 CC BY-NC-ND 4.0：可以註明出處轉載，但不能商用，也不能修改後再散布。這裡只學安排資訊的方法，圖都自己畫，不放原圖、不描圖、不用對方的圖示。

## 為什麼不直接用現成的

| Skill | 特色 | 用在這個網站的問題 |
|---|---|---|
| concept-diagrams（Hermes） | 扁平、少顏色，規則清楚 | 輸出是 HTML 頁面，不是可以嵌進筆記的圖 |
| fireworks-tech-graph | 12 種風格，有自動檢查重疊 | 重點在風格與輸出格式，要另裝 Python 套件 |
| diagram-design | 54 種圖，只用一個強調色 | 輸出是 HTML；預設字型不含中文 |

三個都是 MIT 授權，比較依據是說明文件，沒有安裝實測。它們多半解決「怎麼畫得好看」，而這裡缺的是前一步：**這張圖要說什麼**。[[lab/skill-selection|Skill 選用]]把這兩層分別稱為視覺與論點。

第一版借用了兩個想法：顏色要有意思、畫完用程式檢查。

## 什麼時候用 SVG，什麼時候用 Mermaid

| 內容 | 用什麼 | 原因 |
|---|---|---|
| 誰連到誰、先後順序 | Mermaid | 改一行字就好，排版自動處理 |
| 大小、數量、位置、前後差異是重點 | SVG | Mermaid 不能控制大小與位置 |

SVG 也是文字檔，可以做版本控管，但改動比 Mermaid 麻煩，所以只用在值得的地方。

## 做法

skill 放在 repo 的 [`.claude/skills/concept-diagram/SKILL.md`](https://github.com/cyhkelvin/Learning/blob/main/.claude/skills/concept-diagram/SKILL.md)。用 Claude Code 開啟這個 repo 時就能使用。

```mermaid
flowchart LR
  A["判斷<br/>要不要畫"] --> B["三句話<br/>問題、答案、差別"] --> C["選構圖<br/>四選一"] --> D["畫 SVG"] --> E["程式檢查<br/>重疊、超出"] --> F["看截圖"]
  F -.->|"修正"| D
```

## 學到的事

1. **程式檢查抓得到文字，抓不到線**：第一版的回頭箭頭和另一條線交叉，檢查全部通過，看截圖才發現
2. **字寬要留空間**：中文字型在每台電腦不同，方塊剛好塞滿的字，換一台就會超出
3. **深色模式**：以圖片嵌入的 SVG 不會跟著網站切換顏色，所以每張都自帶白底

## 待研究

- [ ] 盲測：同一段內容，讓這個 skill、現成的 skill、沒有 skill 各畫三次，由不知道來源的人評分
- [ ] 找一個不熟這個主題的人看 10 秒，請他說出重點，檢查圖有沒有達到目的
- [ ] 逐張分析 10 張左右的優秀圖解，補上視覺細節的規則
- [ ] 手機上的可讀性：橫的圖在窄螢幕字會太小
- [ ] 通過之後，把「什麼時候用哪種圖」的結論移到主線
