---
title: 檢索索引：切塊、向量與關鍵字
track: data
stage: 儲存與提供
type: tech
prereq: [data/storage-layers]
status: draft
tags: [rag, chunking, embedding, vector-db, bm25]
sources:
  - https://huggingface.co/spaces/mteb/leaderboard
  - https://en.wikipedia.org/wiki/Okapi_BM25
---

RAG 的離線部分：把資料整理成「找得到」的樣子。線上怎麼檢索與回答，見 [[app_design/rag|RAG 架構入門]]。

```mermaid
flowchart LR
  D[/"資料來源"/] --> CH["切塊"] --> EM["Embedding"] --> V[("向量庫")]
  D -.-> BM[("關鍵字索引")]
  D -.-> KG["建知識圖譜"] -.-> G[("圖資料庫")]
```

虛線是選配，遇到明確的問題再加。

## 比較：三種索引

| 索引 | 擅長 | 不擅長 | 關鍵字 |
|---|---|---|---|
| 向量 | 意思相近、用字不同 | 型號、代碼、精確的地名與數字 | cosine、HNSW、pgvector |
| 關鍵字 | 專有名詞、代碼 | 換句話說 | BM25、倒排索引、中文斷詞 |
| 知識圖譜 | 跨多份資料的關係 | 建置與維護成本高 | GraphRAG、entity extraction |

向量加關鍵字合稱 **hybrid search**，常用 RRF 合併兩份排名。

## 切塊

- 依標題或段落切，比固定字數切更容易保留完整的意思
- 每塊帶上來源、日期、權限等欄位，檢索時先篩選再比相似度
- 有些資料不該切塊，而是先統計成摘要，例子見 [[lab/receipt-rag|收據報價 RAG 構想]]

## 選 embedding 模型

1. 從 MTEB 排行榜挑兩三個候選
2. 用自己的 200–300 筆資料量 Recall@10
3. 夠好就選便宜的

換模型時，**所有向量都要重算**，新舊向量不能混用。做法是新向量存另一欄，考題分數較好再切換。

## 成本

- 向量維度越高越占空間；量不大時，已有的 PostgreSQL 加 pgvector 最省事，選型見 [[system_design/databases|資料庫型態比較]]
- 只有欄位的數字變動時，不必重算向量

## 驗證方式

- **Recall@k**：正確的資料有沒有出現在前 k 筆
- 資料更新後，舊版本有沒有刪乾淨（用固定編號覆寫，避免新舊兩份同時被找到）
