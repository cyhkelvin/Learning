---
title: 快取策略
track: system_design
stage: 流量與擴展
type: concept
prereq: [system_design/request-path, system_design/databases]
status: draft
tags: [cache, redis]
sources: []
---

讀取遠多於寫入、而且短時間內看到舊資料沒關係時，快取是最便宜的擴展方式。它在整條路徑的位置見 [[system_design/request-path|一個請求經過哪些元件]]。

## 選項：讀寫策略

<div class="cards">

- **Cache-aside**（最常用）
  - **流程** 讀：先查快取，miss 再讀 DB 並回填。寫：更新 DB 後刪快取
  - **優點** 簡單、快取掛了系統仍可運作
  - **缺點** 第一次讀一定 miss；有短暫不一致
  - **適合** 大部分讀多寫少的場景
- **Read-through**
  - **流程** 應用只問快取，由快取層自己去 DB 載入
  - **優點** 應用程式碼簡單
  - **缺點** 需要支援此模式的快取層
  - **適合** CDN、DAX 這類代理型快取
- **Write-through**
  - **流程** 寫入同時寫快取與 DB，兩者都成功才回應
  - **優點** 快取永遠是新的，讀取一定命中
  - **缺點** 寫入延遲變高；很多寫入的資料可能沒人讀
  - **適合** 寫後很快會被讀的資料，例如設定、個人檔案
- **Write-back**（write-behind）
  - **流程** 只寫快取就回應，之後批次寫回 DB
  - **優點** 寫入最快，可合併多次寫入
  - **缺點** 快取掛掉會遺失尚未寫回的資料
  - **適合** 計數器、按讚數、遊戲分數等可容忍少量遺失
- **Write-around**
  - **流程** 寫入只進 DB，不進快取；讀取 miss 時才載入
  - **優點** 不會被只寫不讀的資料汙染快取
  - **缺點** 剛寫入的資料第一次讀一定 miss
  - **適合** log、歷史紀錄等寫多讀少的資料

</div>

## 淘汰策略與常見問題

* **淘汰**：LRU（最久沒用先丟）、LFU（最少用先丟）、TTL（時間到就丟）。Redis 常設 `allkeys-lru` 或 `allkeys-lfu`。
* **穿透**：查不存在的 key → 快取空值、Bloom filter。
* **擊穿**：熱 key 過期瞬間大量打到 DB → 互斥鎖、背景更新。
* **雪崩**：大量 key 同時過期 → TTL 加隨機值、多層快取、限流。

```mermaid
flowchart LR
  subgraph WT["Write-through：同步雙寫"]
    A1["App"] -->|"① 寫"| C1[("Cache")]
    C1 -->|"② 同步寫入"| D1[("DB")]
  end
  subgraph WB["Write-back：先寫快取"]
    A2["App"] -->|"① 寫"| C2[("Cache")]
    C2 -.->|"② 稍後批次寫入"| D2[("DB")]
  end
  subgraph WA["Write-around：繞過快取"]
    A3["App"] -->|"① 寫"| D3[("DB")]
    D3 -.->|"② 讀取 miss 時才載入"| C3[("Cache")]
  end
```

## 取捨：和資料庫不一致

用 cache-aside 時，**先更新資料庫，再刪除快取**。順序相反的話，中間的讀取會把舊值回填。先更新再刪仍有很小的機率出錯，可用 TTL 兜底、延遲雙刪，或監聽資料庫的變更紀錄（CDC）來刪。

需要強一致的資料就不要快取，見 [[system_design/consistency|一致性與可用性]]。

## 何時選

- 大多數情況：cache-aside＋TTL 加隨機值
- 可容忍少量遺失的計數：write-back
- 寫多讀少：write-around，或根本不快取
- 唯一一份、不能遺失的資料：不放 Redis，放 [[system_design/databases|磁碟型資料庫]]

## 概念自測

> [!question]- 快取穿透、擊穿、雪崩有什麼不同？怎麼解？
> 穿透：查不存在的資料，每次都打到 DB → 快取空值（短 TTL）、Bloom filter、參數驗證。擊穿：熱 key 過期瞬間大量請求打到 DB → 互斥鎖只讓一個請求重建、熱 key 背景更新不過期。雪崩：大量 key 同時過期或 Redis 宕機 → TTL 加隨機值、多層快取、限流與降級、Redis 高可用。

> [!question]- 為什麼要用 Redis？哪些資料適合放？哪些不適合？
> 用來降低主庫負載與延遲。適合：熱門查詢結果、session、token、rate limit 計數、排行榜（sorted set）、分散式鎖、輕量佇列。不適合：唯一一份且不能遺失的資料、很大的物件、需要複雜查詢的資料。要設 TTL 與淘汰策略（例如 allkeys-lru），並監控命中率與記憶體。

> [!question]- Redis 為什麼這麼快？單執行緒為什麼不是瓶頸？
> 資料在記憶體；指令執行是單執行緒，沒有鎖競爭與 context switch；用 epoll 等 I/O 多工同時服務大量連線；資料結構針對各操作最佳化。6.0 起網路 I/O 可多執行緒。代價是一個慢指令會擋住所有請求，所以要用 SCAN 取代 KEYS *、用 UNLINK 非同步刪除、避免大 key。

> [!question]- Redis 的 RDB 和 AOF 有什麼差別？
> RDB 定期 fork 子行程寫快照，檔案小、恢復快，但會遺失上次快照後的寫入。AOF 記錄每個寫入指令，appendfsync everysec 時最多遺失約 1 秒，檔案較大需要 rewrite。常見做法是兩者並用。即使如此，Redis 仍不建議作為唯一資料來源。

> [!question]- 分散式鎖怎麼實作？有什麼風險？
> 用 SET lock_key <唯一值> NX PX 30000 一步完成加鎖與設定過期；釋放時用 Lua 比對唯一值再刪除，避免刪到別人的鎖。業務時間可能超過 TTL 時用看門狗續期。Redis 主從為非同步複寫，故障切換時鎖可能遺失（Redlock 的爭議即在此）。正確性要求高時，搭配 fencing token，或改用 etcd、ZooKeeper、資料庫的鎖。
