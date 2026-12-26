---
title: 分區與分片
track: system_design
stage: 資料
type: concept
prereq: [system_design/databases, system_design/consistency]
status: draft
tags: [partitioning, sharding, scalability]
sources:
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/limitless-architecture.html
  - https://dev.to/planetscale/the-only-scalable-delete-in-postgres-is-drop-table-1596
---

資料大到單張表變慢，用分區；大到單台機器撐不住，才用分片。各資料庫內建的擴展能力見 [[system_design/databases|資料庫型態比較]]。

```mermaid
flowchart TB
  subgraph P["Partitioning：同一個資料庫內切分"]
    T["orders 邏輯表"] --> P1["orders_2026_10"]
    T --> P2["orders_2026_11"]
    T --> P3["orders_2026_12"]
  end
  subgraph S["Sharding：分散到多個資料庫節點"]
    R["Router／應用層<br/>hash(user_id) mod N"] --> S1[("Shard 1")]
    R --> S2[("Shard 2")]
    R --> S3[("Shard 3")]
  end
```

## 選項與取捨

| 面向 | Partitioning（分區） | Sharding（分片） |
| --- | --- | --- |
| 範圍 | 同一個資料庫實例內，把大表切成多個小表 | 把資料分散到多台資料庫，每台只有一部分 |
| 解決什麼 | 大表查詢慢、清舊資料慢、索引太大 | 單機的容量、寫入量、連線數到頂 |
| 對應用的影響 | 幾乎透明，SQL 不用改 | 要知道資料在哪一片，或透過路由層 |
| 優勢 | partition pruning 少掃資料；DROP 分區清舊資料只要毫秒 | 寫入與容量可線性擴展；故障只影響一部分使用者 |
| 劣勢 | 查詢條件沒帶分區鍵時要掃全部；分區太多反而變慢 | 跨片 JOIN 與交易困難；重新分片很痛；維運複雜度大增 |
| 典型例子 | log、訂單、事件依月份分區 | 使用者資料依 user\_id 分到多台；多租戶依 tenant 分庫 |

| 切分方式 | 做法 | 優點 | 缺點 |
| --- | --- | --- | --- |
| Range | 依範圍，例如日期、ID 區間 | 範圍查詢快、清舊資料方便 | 最新的範圍成為寫入熱點 |
| List | 依列舉值，例如地區、租戶 | 直觀，方便依地區管理資料 | 各值資料量不均 |
| Hash | hash(key) mod N | 分布均勻 | 範圍查詢要查所有片；改 N 要大量搬資料 |
| 一致性雜湊 | key 與節點都放在雜湊環上 | 增減節點只搬少量資料 | 需要虛擬節點才能均勻 |
| Directory（查表） | 用一張對照表記錄 key 在哪一片 | 最有彈性，可個別搬移大租戶 | 對照表本身是單點與瓶頸 |

## 擴展的順序

1. **先最佳化**：索引、查詢、連線池、加快取。
2. **垂直擴展**：換大機器，最省工。
3. **讀寫分離**：加 Read Replica 分擔讀取。
4. **Partitioning**：大表依時間分區，清舊資料用 DROP。
5. **垂直切分**：不同業務放不同資料庫（使用者庫、訂單庫）。
6. **Sharding**：單一業務還是太大時才水平分片，選好 shard key（高基數、分布均勻、符合主要查詢）。

分片後要另外處理：全域唯一 ID（Snowflake、UUIDv7）、跨片交易（2PC 或 Saga）、跨片查詢（彙總到搜尋引擎或資料倉儲）、重新分片（一致性雜湊或預先切很多邏輯分片）。

AWS 上 Aurora PostgreSQL Limitless Database 提供託管的分片，採 hash 分片，可用區域以官方文件為準。

## 何時選

- 大表依時間查詢、要定期清舊資料：分區
- 讀取太多：先加讀副本與 [[system_design/caching|快取]]，不用分片
- 寫入量或容量超過單機：分片。跨片交易的處理方式見 [[system_design/consistency|一致性與可用性]]

## 概念自測

> [!question]- Replication 和 Sharding 差在哪？Shard key 怎麼選？
> Replication 複製整份資料，提升讀取量與可用性，但寫入仍集中在主節點，副本會有延遲。Sharding 依 key 把資料切到多個節點，提升寫入量與容量，但跨分片查詢與交易變貴。Shard key 要高基數、分布均勻、符合主要查詢條件；避免單調遞增的 key（如時間戳）造成寫入熱點，可改用 hash 分片。
