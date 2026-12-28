---
title: "RAG: 架構入門"
track: app_design
stage: 管線式應用
type: scene
prereq: [data/retrieval-index, model/local-llm-serving]
status: draft
tags: [rag, retrieval, rerank, agentic-rag]
sources:
  - https://www.sbert.net/examples/applications/retrieve_rerank/README.html
  - https://docs.ragas.io/
---

LLM 不知道你的私有資料，也不知道最新消息。RAG（Retrieval-Augmented Generation）在每次回答前先找出相關資料，連同問題一起交給 LLM。

常見的八種 RAG 架構，其實是**同一條流程打開不同的選配元件**。

## 限制條件

| 條件 | 會影響什麼 |
|---|---|
| 資料形式 | 只有文字，還是有圖片、表格 |
| 問題類型 | 查一段內容，還是要串起好幾份資料 |
| 延遲 | 每加一個元件就多一段等待 |
| 權限 | 不同人能看的資料不同時，要在**檢索階段**就過濾 |

## 元件組合

最基本的版本只有三步：

1. **建索引**：文件切成小段，轉成向量存起來。只在資料變動時做，見 [[data/retrieval-index|檢索索引]]
2. **檢索**：問題也轉成向量，找出意思最接近的幾段
3. **生成**：把找到的段落放進 prompt，LLM 根據它們回答

例如問「請假要提前幾天？」，程式先從員工手冊找出請假那一段，再請 LLM 用那段內容回答，而不是憑印象猜。

虛線框是選配；省略時直接接到下一步。

```mermaid
flowchart TB
  subgraph OFF["離線：建索引"]
    direction LR
    D[/"資料來源"/]
    MM["多模態編碼器"]
    CH["切塊 Chunking"]
    EM["Embedding"]
    V[("向量庫")]
    BM[("關鍵字索引")]
    KG["建知識圖譜"]
    G[("圖資料庫")]
  end
  subgraph ON["線上：每次提問"]
    direction LR
    Q(["問題"])
    RT{"要不要查<br/>查哪裡"}
    HY["改寫 / HyDE"]
    RE["檢索"]
    FU["融合 Fusion"]
    RR["重排 / 檢查"]
    P["Prompt + 上下文"]
    L["LLM"]
    A(["回答"])
  end
  OFF -->|"索引供「檢索」使用"| ON
  D --> CH --> EM --> V
  D -.-> MM -.-> V
  D -.-> BM
  D -.-> KG -.-> G
  Q --> RT --> HY --> RE
  RT -.->|不用查| L
  RE --> FU --> RR --> P --> L --> A
  RR -.->|不夠，再查| RE
  classDef opt stroke-dasharray:5 4
  class MM,BM,KG,G,RT,HY,FU,RR opt
```

### Agentic: 把整條 RAG 當成一個工具

上一張圖每次提問只走一遍。Agentic RAG 由 [[agent/agent-loop|agent]] 決定要不要查、查哪裡、查幾次。例如「比較去年和今年的請假規定」，要先查今年、再查去年，兩次都拿到才回答。

```mermaid
flowchart LR
  Q(["問題"]) --> O["Agent<br/>規劃、選工具"]
  O <-->|查| T1["RAG 檢索<br/>上一張圖"]
  O <-->|查| T2[("資料庫 / SQL")]
  O <-.->|查| T3["搜尋、外部 API"]
  O <-.-> M["記憶"]
  O <-.-> S["子 agent"]
  O -->|資料夠了| A(["回答"])
  classDef opt stroke-dasharray:5 4
  class T3,M,S opt
```

### 必要與選配元件

先只做必要元件，遇到明確的問題再加選配。每加一個元件，都會多一份延遲、成本與維護。

| 元件 |  | 解決什麼問題 | 什麼時候加 | 關鍵字 |
| --- | --- | --- | --- | --- |
| 切塊 | 必要 | 長文件拆成好找的小段 | — | chunking, overlap |
| Embedding＋向量庫 | 必要 | 用意思找資料，不必字面相同 | — | vector DB, pgvector, cosine |
| Prompt＋LLM | 必要 | 根據找到的內容回答 | — | grounding, citation |
| 多模態編碼器 | 選配 | 圖片、表格、語音也能找 | 資料不只文字 | CLIP, multimodal embedding |
| 關鍵字索引 | 選配 | 型號、代碼、專有名詞 | 向量找不到精確的字 | BM25, full-text search |
| 知識圖譜 | 選配 | 跨多份資料的關係 | 問題要串起多個實體 | GraphRAG, entity extraction |
| 路由 | 選配 | 簡單問題不查、選對索引 | 問題類型差很多 | query routing, classification |
| 改寫 / HyDE | 選配 | 問法和資料寫法差太多 | 正確資料常沒被找到 | query rewriting, HyDE |
| 融合 | 選配 | 合併多個索引的結果 | 有兩個以上索引 | RRF, hybrid search |
| 重排 / 檢查 | 選配 | 找到的內容排序不對或不相關 | 正確資料有找到，卻沒排在前面 | reranker, cross-encoder, CRAG |
| Agent 迴圈 | 選配 | 多步驟、要用別的工具 | 一次檢索不夠 | tool use, MCP |

### 八種架構對照

點一種架構，看它在基本款之外打開哪些元件；也可以點虛線框自己組合。

<iframe class="page" src="../static/pages/rag-explorer.html" title="RAG 八種架構互動對照"></iframe>

<a href="../static/pages/rag-explorer.html" target="_blank" data-no-popover="true">在新分頁放大看</a>

> [!note]- 完整對照表
> | 架構 | 多模態 | 關鍵字 | 圖譜 | 路由 | 改寫 | 融合 | 重排檢查 | Agent | 主要解決 |
> | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
> | 1 Naive RAG |  |  |  |  |  |  |  |  | 基本款 |
> | 2 Multimodal RAG | ● |  |  |  |  |  |  |  | 非文字資料 |
> | 3 HyDE |  |  |  |  | ● |  |  |  | 問法和資料寫法差太多 |
> | 4 Corrective RAG |  |  |  |  |  |  | ● |  | 找到的內容不相關 |
> | 5 Graph RAG |  |  | ● |  |  |  |  |  | 需要串多份資料的關係 |
> | 6 Hybrid RAG |  |  | ● |  |  | ● |  |  | 同時要意思與關係 |
> | 7 Adaptive RAG |  | ● | ● | ● |  |  |  |  | 問題類型差很多 |
> | 8 Agentic RAG |  |  |  |  |  |  |  | ● | 要多步驟、要用其他工具 |

名稱容易混淆：圖上的 **Hybrid RAG** 指向量＋知識圖譜；許多教學說的 **hybrid search** 則是向量＋關鍵字。看到時先確認指的是哪一種。

## 設定順序: 從最簡單開始，看哪裡壞再加

<div class="steps">

1. 先做 **Naive RAG**，同時準備 20 到 50 題考題。
2. 正確資料**沒被找到**：加關鍵字索引，或改寫 / HyDE。
3. 有找到但**排在後面或混進錯的**：加重排 / 檢查。
4. 問題要**串起好幾份資料的關係**：才考慮知識圖譜。
5. 需要**多步驟或其他工具**：再包一層 agent。

</div>

判斷方法是分開測：「正確資料有沒有進前 30 筆」測的是檢索，「前幾名對不對」測的是重排，「回答有沒有照資料講」測的是生成。哪一段分數低，就補哪一段。

資料庫的選擇見 [[system_design/databases|資料庫型態比較]]。

## 驗證方式

| 測什麼 | 指標 | 分數低時補哪裡 |
|---|---|---|
| 檢索 | Recall@k：正確資料有沒有進前 k 筆 | 關鍵字索引、改寫 |
| 重排 | Hit@1、MRR：正確答案排第幾 | reranker |
| 生成 | 回答有沒有照資料講、有沒有附依據 | prompt、模型 |

一個把統計資料做成摘要卡的例子，見 [[lab/receipt-rag|收據報價 RAG]]。
