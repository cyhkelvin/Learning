---
title: System design（概念層）
track: system_design
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

只講**為什麼選**：情境、選項、取捨、何時選。實際怎麼架設與維運放在 [[infra/index|Infra]]。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。先看架構設計的思考步驟，再依需要往下看各主題。這一層可以和主線並行，不必全部看完才往前。

```mermaid
flowchart LR
  subgraph s0["方法"]
    n0["架構設計的思考步驟"]
    n1["架構主題速查"]
    n2["C4 模型"]
  end
  subgraph s1["流量與擴展"]
    n3["一個請求經過哪些元件"]
    n5["快取策略"]
    n6["訊息佇列"]
  end
  subgraph s2["資料"]
    n4["資料庫型態比較"]
    n7["一致性與可用性"]
    n8["分區與分片"]
    n9["大數據平台比較"]
  end
  subgraph s3["通訊"]
    n10["串流協定選擇"]
  end
  subgraph s4["安全"]
    n11["用戶識別與防濫用"]
  end
  n0 --> n1
  n0 --> n2
  n0 --> n3
  n3 --> n5
  n4 --> n5
  n3 --> n6
  n4 --> n7
  n4 --> n8
  n7 --> n8
  n4 --> n9
  n8 --> n9
  n3 --> n11
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 方法 | [[system_design/architecture-process\|架構設計的思考步驟]] | 概念 | [[foundations/software-engineering\|軟體工程基礎]] | 草稿 |
| 方法 | [[system_design/architecture-topics\|架構主題速查]] | 概念 | [[system_design/architecture-process\|架構設計的思考步驟]] | 草稿 |
| 方法 | [[system_design/c4-model\|C4 模型：畫給不同人看的架構圖]] | 概念 | [[system_design/architecture-process\|架構設計的思考步驟]] | 草稿 |
| 流量與擴展 | [[system_design/request-path\|一個請求經過哪些元件]] | 概念 | [[system_design/architecture-process\|架構設計的思考步驟]] | 草稿 |
| 流量與擴展 | [[system_design/caching\|快取策略]] | 概念 | [[system_design/request-path\|一個請求經過哪些元件]]、[[system_design/databases\|資料庫型態比較]] | 草稿 |
| 流量與擴展 | [[system_design/message-queue\|訊息佇列]] | 概念 | [[system_design/request-path\|一個請求經過哪些元件]] | 草稿 |
| 資料 | [[system_design/databases\|資料庫型態比較]] | 概念 | [[foundations/sql\|SQL 與 PostgreSQL 指令]] | 草稿 |
| 資料 | [[system_design/consistency\|一致性與可用性：ACID、BASE、CAP]] | 概念 | [[system_design/databases\|資料庫型態比較]] | 草稿 |
| 資料 | [[system_design/partitioning\|分區與分片]] | 概念 | [[system_design/databases\|資料庫型態比較]]、[[system_design/consistency\|一致性與可用性]] | 草稿 |
| 資料 | [[system_design/big-data-platforms\|大數據平台比較]] | 概念 | [[system_design/databases\|資料庫型態比較]]、[[system_design/partitioning\|分區與分片]] | 草稿 |
| 通訊 | [[system_design/streaming-protocols\|串流協定選擇]] | 概念 | [[data/media/formats-and-ingest\|影音格式與收錄]] | 草稿 |
| 安全 | [[system_design/user-identification\|用戶識別與防濫用]] | 概念 | [[system_design/request-path\|一個請求經過哪些元件]] | 草稿 |

## 還沒寫的主題

- 微服務與單體的取捨
- 可觀測性：觀測什麼、SLO 怎麼訂
- 身分驗證與授權
