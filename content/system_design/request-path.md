---
title: "請求路徑: 一個請求經過哪些元件"
track: system_design
stage: 流量與擴展
type: concept
prereq: [system_design/architecture-process]
status: draft
tags: [load-balancer, session, scalability, high-concurrency]
sources:
  - https://docs.aws.amazon.com/prescriptive-guidance/latest/load-balancer-stickiness/app-cookies-stickiness.html
---

先建立地圖：請求從使用者到資料庫會經過哪些元件，每一層又怎麼分擔流量。

## 地圖

```mermaid
flowchart LR
  C["Client<br/>瀏覽器／App"] -.->|"① 查 IP"| DNS["DNS<br/>Route 53"]
  C -->|"② 靜態檔"| CDN["CDN"]
  CDN --> OS[("物件儲存<br/>S3")]
  C -->|"③ API 請求"| LB["Load Balancer"]
  LB --> APP1["App Server 1"]
  LB --> APP2["App Server 2"]
  APP1 --> CACHE[("Cache<br/>Redis／Valkey")]
  APP2 --> CACHE
  APP1 -->|"寫"| DBM[("DB Primary")]
  APP2 -->|"讀"| DBR[("DB Replica")]
  DBM -.->|"複寫"| DBR
  APP1 -->|"非同步工作"| MQ[["Message Queue"]]
  MQ --> W["Worker"]
  W --> DBM
  W --> OS
```

| 元件 | 解決什麼問題 | 沒有它會怎樣 |
| --- | --- | --- |
| DNS | 把網域轉成 IP，也能依地區或延遲導流 | 使用者只能記 IP；無法跨地區分流 |
| CDN | 把靜態檔、圖片放到離使用者近的節點 | 每次都回源站，延遲高、頻寬貴 |
| Load Balancer | 把流量分給多台伺服器、剔除不健康的機器 | 單台伺服器撐全部流量，壞了就全掛 |
| App Server | 商業邏輯；應該盡量無狀態 | — |
| Cache | 把常讀的資料放記憶體 | 資料庫被重複查詢壓垮 |
| DB Primary／Replica | 寫入集中在主節點，讀取分給副本 | 讀寫都擠在一台 |
| Message Queue＋Worker | 把耗時工作改成非同步、削峰 | 請求要等工作做完才回應，尖峰時直接塞爆 |
| 物件儲存 | 存圖片、影片、原始檔等大檔案 | 大檔塞進資料庫，備份與查詢都變慢 |

## 情境: 流量暴增

先分清楚三個動作：

- **擋**：在邊緣丟掉惡意或超量的請求，例如 DDoS 防護、WAF、rate limit
- **分擔**：用快取直接回應。CDN 命中率 90% 時，主機只需處理 10% 的請求
- **分配**：負載平衡器不擋流量，只把進來的請求平均分給多台機器

越往後的層越貴，越要保護：

| 層 | 負責什麼 | 流量大時怎麼做 |
|---|---|---|
| 1. 邊緣（CDN、WAF） | 快取與安全過濾 | 靜態檔與可快取的 API 直接回應；公開 API 設短 TTL |
| 2. 負載平衡 | 分配請求、移除壞掉的機器 | health check、自動擴縮、跨多個可用區 |
| 3. 應用 | 商業邏輯 | 保持無狀態才能直接加機器；I/O 密集用非同步 |
| 4. 快取 | 存熱門資料 | [[system_design/caching\|cache-aside＋TTL 隨機值]] |
| 5. 非同步 | 耗時工作排隊 | [[system_design/message-queue\|佇列]] 削峰填谷，前端用 job id 查進度 |
| 6. 資料 | 最終存放，最難擴展 | 索引 → 讀副本 → 搜尋引擎分擔 → [[system_design/partitioning\|分片]] |
| 7. 推論（AI 特有） | GPU，最貴 | 批次推論、量化、簡單任務分流到小模型，見 [[model/local-llm-serving\|本地 LLM 部署]] |
| 8. 外部服務 | 第三方 API | 限流、指數退避重試、熔斷、逾時降級 |

因人而異或帶登入資訊的回應，不能放進公開快取。

**短時間搶購**這類情境可以這樣組：邊緣限流 → Redis 原子扣庫存 → 佇列非同步建單 → 以冪等 key 防重複。

## 選項: 負載平衡與 session

| 面向 | L4（NLB） | L7（ALB） |
| --- | --- | --- |
| 看得到什麼 | IP、port、TCP／UDP | HTTP 路徑、header、cookie |
| 能做什麼 | 極高吞吐、固定 IP、非 HTTP 協定（MQTT、RTSP 等） | 依路徑或網域分流、sticky session、WAF、認證 |
| 常見用途 | 遊戲、IoT、TCP 服務，或放在 ALB 前提供固定 IP | Web、API、微服務 |

| session 作法 | 做法 | 優點 | 缺點 |
| --- | --- | --- | --- |
| Sticky session | LB 用 cookie 把同一使用者固定導到同一台 | 舊系統不用改程式 | 負載不均；那台機器掛掉 session 就消失；擴縮時效果差 |
| 集中式 session store | session 存在 Redis／Valkey，伺服器無狀態 | 任何一台都能接請求，可自由擴縮 | 多一個依賴，要做高可用 |
| JWT 等無狀態 token | 資訊放在簽章過的 token 裡 | 伺服器完全不用存 session | 難以立即撤銷，token 不能太大 |

ALB 的 sticky session 有兩種：由負載平衡器產生 cookie（依時間長度），或沿用應用程式自己的 cookie。

## 何時選

- 新系統：L7 負載平衡＋無狀態服務，session 放集中式儲存或短效 token
- 舊系統不能改程式：先用 sticky session，再逐步把 session 移出機器
- 非 HTTP 協定（MQTT、RTSP）：L4 負載平衡

免費額度或登入流程要防濫用時，見 [[system_design/user-identification|用戶識別]]。
