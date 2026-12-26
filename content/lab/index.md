---
title: Lab（研究中）
track: lab
stage: 總覽
type: concept
prereq: []
status: draft
tags: [roadmap, lab]
sources: []
---

還在研究、結論未定的內容放在這裡，和主線「已整理好的知識」分開。研究成熟後，再把結論移到主線。

```mermaid
flowchart LR
  A["Agent"] -.-> L1["Skill 選用"]
  A -.-> L2["用 AI 協作開發本地 agent"]
  A -.-> L3["這個網站的重構過程"]
  A -.-> L6["技術觀察清單"]
  APP["App design"] -.-> L4["收據報價 RAG 構想"]
  APP -.-> L5["AI 產品討論"]
```

| 頁面 | 在研究什麼 | 狀態 |
|---|---|---|
| [[lab/skill-selection\|Skill 選用]] | 抽象概念要用哪種圖呈現？skill 怎麼挑才客觀？ | 有初步方法 |
| [[lab/pi-mom-local\|用 AI 協作開發本地 agent]] | AI 寫程式、人審核，實際上行不行？ | 有一輪統計 |
| [[lab/learning-refactor\|這個網站的重構過程]] | 多個 AI 怎麼分工？PR 怎麼拆？ | 持續補充 |
| [[lab/receipt-rag\|收據報價 RAG 構想]] | 大量明細資料怎麼做成 RAG？ | 尚未實作 |
| [[lab/ai-products\|AI 產品討論]] | 用過的 AI 產品比較 | 空白頁 |
| [[lab/tech-watch\|技術觀察清單]] | 哪些新技術值得寫成筆記、加進架構圖？ | 每次檢查後更新 |

相關主線：[[agent/index|Agent]]、[[app_design/index|App design]]。
