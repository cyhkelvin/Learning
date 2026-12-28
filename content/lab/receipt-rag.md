---
title: "收據報價 RAG: 先統計成摘要卡，再檢索"
track: lab
stage: 研究中
type: scene
prereq: [app_design/rag, data/retrieval-index]
status: draft
tags: [rag, summary-card, classification, evaluation]
sources:
  - https://neon.com/guides/hybrid-search-postgres-bm25-vector-rrf
  - https://huggingface.co/docs/text-embeddings-inference/quick_tour
  - https://plaid.com/blog/transaction-enrichment-engine
  - https://huggingface.co/blog/sdiazlor/custom-text-classifier-ai-human-feedback
  - https://anthropic.com/engineering/writing-tools-for-agents
  - https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
---

> [!note] 尚未實作
> 這是一般化的設計範例，所有數字都是假設。

假設有大量裝修收據，想讓人問「換窗戶大概多少錢」時，得到有依據的價格範圍。

## 限制條件

- 收據上百萬張，品名寫法很雜、常有縮寫
- 金額不能由 LLM 猜，每個數字都要有來源
- 價格會變，要能只更新受影響的部分
- 收據可能含個人資料，回答只能給統計值

## 核心想法: 先統計成摘要卡，再檢索

**不要把原始收據直接放進向量庫**。只找最像的 20 張讓 LLM 估價，結果容易偏，而且每次都要重算。改成離線先統計，每個「項目＋地區＋等級」寫成一張卡：

> **更換窗戶**｜某城市・中等級
> 範圍：每扇 $700–$1,100，連工帶料
> 案件數：1,240　更新日期：某年某月
> 包含：拆舊窗、安裝、收邊

卡片分兩部分：**文字**轉成向量，用來找到卡片；**欄位**（城市、等級、價格、案件數）原樣存放，用來篩選與回答。

## 元件組合

```mermaid
flowchart TB
  subgraph ON["線上 Online"]
    U(["使用者 User"])
    N8["8 Agent<br/>Prompt + Tools"]
    N9{{"9 評測與發布<br/>Eval gate"}}
  end
  subgraph OFF["離線 Offline"]
    T[/"觸發 Trigger<br/>排程 / 新聞 / 人工"/]
    R[("收據 DB<br/>原始 + 整理後")]
    N4["4 清理與去重<br/>Normalize"]
    N5["5 分類器<br/>Classifier"]
    N6["6 標註<br/>LLM + Human"]
    N7["7 統計與摘要卡<br/>Summary cards"]
  end
  subgraph DATA["知識庫 KB"]
    N1[("1 向量庫<br/>摘要卡 + 數字")]
  end
  subgraph MOD["模型服務 Models"]
    N2["2 Embedding<br/>文字轉向量"]
    N3["3 Reranker<br/>候選重排"]
  end
  U <-->|問題 / 回答| N8
  N9 -->|通過才更新| N8
  R --> N4 --> N5
  T -->|重算受影響項目| N7
  N5 <-->|沒把握 / 標籤| N6
  N5 -->|分類結果| N7
  N7 -->|覆寫卡片| N1
  N8 -->|找摘要卡| N1
  N7 -.->|卡片文字| N2
  N8 -.->|問題文字| N2
  N1 -.->|前 30 張| N3
  R -.->|例外才查，唯讀| N8
```

| 元件 | 做什麼 | 可以先不做嗎 |
|---|---|---|
| 1 摘要卡向量庫 | 存卡片，先篩欄位再比相似度 | 卡片少時，用一般資料表就好 |
| 2 Embedding | 讓不同寫法找到同一張卡 | 分類只有一兩百個時，直接讓 LLM 從清單選 |
| 3 Reranker | 細看前 30 張，重新排序 | 可以，前幾筆已經準就不需要 |
| 4 清理與去重 | 統一寫法與單位 | 必要 |
| 5 分類器 | 規則 → 相似舊案 → LLM，一關不行再往下 | 必要，可先只用規則＋LLM |
| 6 標註 | LLM 先標、人抽查 | 必要，量可以很小 |
| 7 統計與摘要卡 | 算 P25–P75、中位數、案件數 | 必要 |
| 8 Agent | 聽懂問題、查卡片、說明假設 | 必要 |
| 9 評測與發布 | 固定考題，沒退步才上線 | 必要，先 20 題就夠 |

## 兩種問題，兩條路

| 問題 | 做法 |
|---|---|
| 「換窗戶、油漆，多少錢？」 | 逐項查單項價格卡，列出各項與總範圍 |
| 「某個面積、兩房，輕裝修多少錢？」 | 先定義「輕裝修」包含什麼，再查整案卡，用每單位面積的價格換算 |

第二種問題需要每個案子的面積與房數，收據上通常沒有，要從其他資料補；補不到時，用常見項目逐項加總。

## 設定重點

1. agent 只有兩個工具：`search_cards`（先用）與 `query_receipts`（唯讀、只回統計值、例外才用）
2. **更新向量庫不做成 agent 的工具**，避免對話內容改到價格
3. 每個金額都要來自工具結果；查不到就說查不到
4. 城市案件太少時，改用較大範圍的卡，並說明用了哪個範圍
5. 只有數字變動時不必重算向量；卡片用固定編號覆寫，避免新舊並存

## 更新價格

| 觸發 | 做什麼 | 可以自動上線嗎 |
|---|---|---|
| 固定排程、累積新收據 | 重算有變動的卡 | 變動在正常範圍可以 |
| 物價指數公布 | 更新材料係數 | 可以 |
| 漲價新聞 | 先找第二個來源查證，再加有到期日的暫時調整 | 先由人核准 |

例如木材漲 10%，而某項工程的木材占成本 30%，卡片只調 3%，不是整張漲 10%。

## 驗證方式

| 測什麼 | 怎麼測 |
|---|---|
| 分類對不對 | 和人工答案比 |
| 找得到嗎 | 正確的卡有沒有在前幾筆 |
| 範圍準嗎 | 用舊案算範圍，看新案是否約一半落在 P25–P75 |
| agent 做對嗎 | 該追問有追問、工具叫對、數字有來源 |

考題要包含：列出項目的、只說整間的、太模糊的、查無資料的、追問後改條件的。

## 第一版怎麼做

1. 選一個城市、十個項目，用規則＋LLM 分類
2. 程式算出範圍，產生幾十張卡，存進一般資料表
3. 現有的 agent 加一個 `search_cards` 工具
4. 跑 20 題考題，看哪一段分數低，再決定要加什麼

RAG 的通用元件見 [[app_design/rag|RAG]]，索引的作法見 [[data/retrieval-index|檢索索引]]。
