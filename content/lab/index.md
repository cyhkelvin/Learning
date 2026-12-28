---
title: "Lab: 研究中"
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
  A -.-> L6["概念圖 skill"]
  A -.-> L3["Learning 網站重構"]
  APP["App design"] -.-> L4["收據報價 RAG"]
  APP -.-> L5["AI 產品比較"]
```

| 頁面 | 在研究什麼 | 狀態 |
|---|---|---|
| [[lab/skill-selection\|Skill 選用: 抽象概念要用哪種方式呈現]] | 抽象概念要用哪種圖呈現？skill 怎麼挑才客觀？ | 有初步方法 |
| [[lab/concept-diagram-skill\|概念圖 skill: 把抽象機制畫成一張圖]] | 怎麼讓 AI 把抽象機制畫成一張看得懂的圖？ | 有第一版，未盲測 |
| [[lab/learning-refactor\|Learning 網站重構: 過程與學到的事]] | 多個 AI 怎麼分工？PR 怎麼拆？ | 持續補充 |
| [[lab/receipt-rag\|收據報價 RAG: 先統計成摘要卡，再檢索]] | 大量明細資料怎麼做成 RAG？ | 尚未實作 |
| [[lab/ai-products\|AI 產品比較]] | 用過的 AI 產品，哪些值得繼續用？ | 空白頁 |

相關主線：[[agent/index|Agent]]、[[app_design/index|App design]]。
