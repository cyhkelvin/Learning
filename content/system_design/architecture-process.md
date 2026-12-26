---
title: 架構設計的思考步驟
track: system_design
stage: 方法
type: concept
prereq: [foundations/software-engineering]
status: draft
tags: [architecture, adr, estimation]
sources:
  - https://github.com/donnemartin/system-design-primer
---

架構設計是在限制下做取捨，再把理由講清楚。這篇整理從需求到決策紀錄的步驟；每個元件的細節連到各自的筆記。

## 情境

拿到「做一個可以……的系統」這種需求時，先不要畫圖。同樣的功能，使用者 100 人和 100 萬人、能不能接受晚幾秒更新，答案完全不同。

## 六個步驟

| 步驟 | 要做的事 | 要問的問題 |
|---|---|---|
| ① 釐清需求 | 核心 2–3 個功能，以及規模、延遲、一致性、可用性等非功能需求 | 使用者多少？讀多還是寫多？資料保留多久？可接受多久的延遲？ |
| ② 估算 | QPS、尖峰倍數、儲存量、頻寬 | 每天幾筆、每筆多大，一年約多少 |
| ③ API 與資料模型 | 主要 API、資料表結構、原始資料與 metadata 怎麼分 | 需要交易嗎？查詢條件是什麼？ |
| ④ 高階架構 | 從使用者畫到儲存，先求能動 | 最簡單可行的版本長什麼樣？ |
| ⑤ 深入元件 | 挑 1–2 個最關鍵的瓶頸 | 最大的瓶頸在哪？為什麼這樣選？ |
| ⑥ 取捨與維運 | 單點故障、擴展、監控、成本、資料遺失 | 流量變 10 倍，哪裡先壞？ |

每加一個元件，都要說出它解決什麼問題、帶來什麼代價。

## 選項：由便宜到貴

1. **先優化**：索引、快取、批次
2. **再水平擴展**：無狀態服務加機器、讀副本
3. **最後才換架構**：拆服務、分片

沿著請求路徑找瓶頸，做法見 [[system_design/request-path|一個請求經過哪些元件]]。

| 遇到這個需求 | 放這個元件 | 筆記 |
|---|---|---|
| 大量靜態檔、圖片影片 | 物件儲存＋CDN | [[data/storage-layers\|資料分類與儲存]] |
| 讀遠多於寫 | 快取＋讀副本 | [[system_design/caching\|快取策略]] |
| 寫入尖峰、耗時處理 | 佇列＋Worker | [[system_design/message-queue\|訊息佇列]] |
| 即時推送 | WebSocket 或 MQTT，連線狀態放 Redis | [[system_design/streaming-protocols\|串流協定選擇]] |
| 全文或模糊搜尋 | 搜尋引擎，從主庫同步 | [[system_design/databases\|資料庫型態比較]] |
| 單機資料庫撐不住 | 分區 → 讀寫分離 → 分片 | [[system_design/partitioning\|分區與分片]] |

## 三個常見骨架

多數系統是下面三種骨架的組合。

**搜尋（收集 → 索引 → 查詢）**：寫入路徑與讀取路徑分開；原始資料存物件儲存，索引可以重建。

```mermaid
flowchart LR
  Q[["URL Queue"]] --> CR["Crawler"]
  CR --> RAW[("Raw HTML<br/>物件儲存")]
  RAW --> IX["Indexer"]
  IX --> IDX[("Index<br/>倒排索引")]
  IX -.->|"新發現的連結"| Q
  CL["Client"] --> LB["LB"]
  LB --> APP["App Server"]
  APP --> CA[("Cache")]
  CA --> IDX
```

**即時通訊（長連線＋一般 API）**：要知道使用者連在哪一台；圖片影片不經過訊息伺服器。

```mermaid
flowchart LR
  C["Client"] <-->|"WebSocket"| CS["Chat Server"]
  C -->|"HTTP"| LB["LB"]
  LB --> API["API Server"]
  API --> CA[("Cache")]
  CA --> DB[("NoSQL<br/>訊息")]
  CS --> DB
  CS --> MEDIA[("圖片／影片<br/>物件儲存")]
  MEDIA --> CDN["CDN"]
  CDN --> C
```

**讀寫分離＋非同步處理**：讀寫伺服器分開擴展；大檔經 CDN 給使用者。

```mermaid
flowchart LR
  C["Client"] --> LB["Load Balancer"]
  LB --> SW["Server（write）"]
  LB --> SR["Server（read）× N"]
  SW --> MQ[["Message Queue"]]
  MQ -->|"raw data"| OS[("Object Store")]
  MQ -->|"metadata"| DBM[("DB master")]
  DBM -->|"複寫"| DBS[("DB replica")]
  DBS --> CA[("Cache")]
  CA --> SR
  OS --> CDN["CDN"]
  CDN --> C
```

## 留下決策紀錄（ADR）

選完之後，用一頁寫下脈絡，半年後才知道當初為什麼這樣選：

| 欄位 | 寫什麼 |
|---|---|
| 背景 | 遇到什麼問題、有哪些限制 |
| 選項 | 2–3 個方案，各自的優缺點 |
| 決定 | 選了哪個、為什麼 |
| 放棄了什麼 | 這個選擇的代價 |
| 何時重新檢討 | 例如流量超過多少、團隊超過幾人 |

需求還不明確時，先寫 1–2 頁提案（問題、情境、方案、不做什麼）給相關的人看過，再開始寫程式；並事先訂好停損點。

## 常見錯誤

| 錯誤 | 改成 |
|---|---|
| 一開始就畫圖 | 先問 3–5 個問題 |
| 一次放滿 Kafka、K8s、分片 | 先畫最簡單的版本，說明流量到多少才需要加 |
| 只講元件名稱 | 每個元件說「解決什麼、代價是什麼」 |
| 忽略資料模型 | 寫出主要表格與 key |
| 沒提失敗情境 | 說明某元件掛掉時會怎樣、資料會不會遺失 |

## 範例：多攝影機 AI 事件平台

| 步驟 | 內容 |
|---|---|
| ① 需求 | 500 台攝影機；偵測到事件時通知並保存片段；事件 metadata 保留 1 年、片段保留 90 天；告警延遲數秒內 |
| ② 估算 | 假設每台每分鐘 1 個事件：500 × 60 × 24＝每天 72 萬筆，約每秒 8 筆，尖峰抓 10 倍約 80 筆。每筆 metadata 1 KB，每天約 0.7 GB。若 10% 的事件存 5 MB 片段，每天約 360 GB，90 天約 32 TB |
| ③ 資料模型 | 片段放物件儲存，路徑含日期與攝影機 ID；events 表（event_id、camera_id、tenant_id、type、ts、clip_key）依日期分區 |
| ④ 架構 | 推論在邊緣做，只傳事件與片段；MQTT 收事件與下發命令；佇列削峰；Worker 寫資料庫與告警 |
| ⑤ 深入 | 500 路影像全部上傳頻寬太大，所以在邊緣推論。事件依時間查詢，過期用 `DROP` 分區清除 |
| ⑥ 取捨 | MQTT QoS 1 可能重複，Worker 以 event_id 冪等寫入；邊緣節點斷線時本地暫存再補傳 |

```mermaid
flowchart LR
  CAM["攝影機 × 500<br/>RTSP"] --> EDGE["邊緣推論節點<br/>DeepStream＋YOLO"]
  EDGE -->|"MQTT：事件、狀態"| IOT["AWS IoT Core<br/>MQTT Broker"]
  EDGE -->|"事件片段"| S3[("S3：影片片段<br/>一段時間後轉冷儲存")]
  IOT --> KDS[["SQS／Kinesis"]]
  KDS --> WK["Worker<br/>寫入、判斷告警"]
  WK --> PG[("Postgres：事件 metadata<br/>依日期分區")]
  WK --> SNS["SNS 告警"]
  UI["管理 UI"] --> API["API（ECS／EKS）"]
  API --> PG
  API --> CA[("Valkey<br/>攝影機即時狀態")]
  API -->|"Presigned URL"| S3
  API -->|"下發命令"| IOT
```

攝影機畫面要給人看時，另見 [[app_design/camera-web-monitoring|攝影機畫面上網頁]]。畫架構圖的方法見 [[system_design/c4-model|C4 模型]]。
