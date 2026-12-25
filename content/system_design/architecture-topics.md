---
title: 架構主題速查
track: system_design
stage: 方法
type: concept
prereq: [system_design/architecture-process]
status: draft
tags: [architecture, availability, observability, migration]
sources: []
---

架構設計常遇到的主題，以及每題的判斷重點。順序都一樣：先問需求，再分層給方案，最後講取捨；步驟見 [[system_design/architecture-process|架構設計的思考步驟]]。

## 主題地圖

| 主題 | 常見問題 | 判斷重點 | 相關筆記 |
|---|---|---|---|
| 高併發 | 流量暴增怎麼辦？瓶頸怎麼找？ | 沿請求路徑找最貴的資源，用快取、排隊、批次保護它 | [[system_design/request-path\|一個請求經過哪些元件]] |
| 高可用 | 服務掛了怎麼辦？ | 消除單點、健康檢查與自動切換、備份還原；先訂 RTO（多久恢復）與 RPO（最多丟多少資料） | 下方「高可用」 |
| 服務切分 | 單體還是微服務？ | 團隊小先用模組化單體；切分依據是擴展需求不同或團隊邊界 | 下方「服務切分」 |
| 資料庫選型 | SQL 還是 NoSQL？ | 資料形狀、交易需求、查詢方式 | [[system_design/databases\|資料庫型態比較]] |
| 快取 | 放哪層？怎麼保持一致？ | 能不能接受短暫的舊資料 | [[system_design/caching\|快取策略]] |
| 一致性 | 跨服務資料怎麼一致？ | 多數業務用最終一致，配合 Saga、outbox、冪等 | [[system_design/consistency\|一致性與可用性]] |
| 事件驅動 | 為什麼用佇列？訊息重複怎麼辦？ | 解耦與削峰；消費者冪等 | [[system_design/message-queue\|訊息佇列]] |
| 安全與權限 | 認證授權怎麼做？ | 集中驗證（OIDC／SSO）、最小權限、憑證不落地、稽核紀錄 | [[infra/keycloak\|Keycloak]]、[[agent/permissions-and-sandbox\|權限與沙箱]] |
| 可觀測性 | 線上出問題怎麼查？ | metrics、logs、traces 三樣；SLO 與告警；業務指標也要監控 | 下方「可觀測性」 |
| 遷移 | 舊系統怎麼搬？ | 盤點依賴 → 選策略 → 新舊並行 → 切換與回退計畫 | 下方「遷移」 |
| 部署形態 | 地端、雲端還是邊緣？ | 資料敏感度、延遲、網路、成本、維運能力 | 下方「部署形態」 |

## 高可用

- 多副本、跨多個可用區；資料庫有自動切換的備援
- 備份要**演練還原**，沒還原過的備份不算數
- 即時服務要設計降級路徑，例如語音辨識失敗時改由真人處理
- 相依的外部服務要有逾時、重試、熔斷

## 服務切分

微服務換來獨立部署與擴展，代價是網路呼叫、分散式交易與維運成本。適合先拆出去的，是**資源特性明顯不同**的部分，例如需要 GPU 的推論，或需要大量磁碟的地理查詢，而不是為拆而拆。

## 可觀測性

- metrics 看趨勢、logs 看細節、traces 看一個請求經過哪些服務
- 告警綁在 SLO（使用者感受得到的目標）上，不要對每個指標都告警
- LLM 服務另外監控 token、延遲、成本與回答品質；agent 的追蹤見 [[agent/roadmap|Agent 學習 Roadmap]] 的維運階段

## 遷移

| 策略 | 做法 | 適合 |
|---|---|---|
| Rehost | 原樣搬上雲 | 時間緊、先離開舊機房 |
| Replatform | 換成託管服務（資料庫、快取） | 想減少維運，又不改程式架構 |
| Refactor | 重新設計 | 舊架構已經擋住需求 |

分階段的順序：先讓服務無狀態（session、檔案移出機器）→ 容器化與自動部署 → 資料層擴展 → 多地區。每一步都要能單獨回退，並用 IaC 讓環境可以重建。

## 部署形態

| 形態 | 適合 | 代價 |
|---|---|---|
| 公有雲 | 流量起伏大、團隊小 | 長期費用、資料出境限制 |
| 地端／私有雲 | 資料不能外流、用量穩定 | 自己維運與擴容 |
| 邊緣 | 延遲要低、頻寬有限、可離線 | 資源極小，更新與監控困難 |
| 混合 | 敏感資料留地端，其餘上雲 | 兩套環境的整合 |

在 AWS 上把常見概念串起來的樣子：

```mermaid
flowchart TB
  U["使用者"] --> R53["Route 53<br/>延遲／地理路由"]
  R53 --> CF["CloudFront＋WAF"]
  CF --> S3W[("S3 靜態網站")]
  CF --> ALB["ALB（L7）"]
  subgraph VPC["VPC：多個可用區（AZ）"]
    ALB --> SVC["ECS／EKS 服務<br/>無狀態、自動擴展"]
    SVC --> EC[("ElastiCache（Valkey）<br/>session、快取")]
    SVC --> RDS[("RDS／Aurora<br/>Multi-AZ＋Read Replica")]
    SVC --> SQS[["SQS／SNS／MSK"]]
    SQS --> WK["Worker<br/>ECS 或 Lambda"]
    WK --> S3D[("S3 資料湖")]
    WK --> OSS[("OpenSearch Service")]
    SVC --> OSS
  end
  SVC -.-> OBS["CloudWatch<br/>Managed Prometheus＋Grafana"]
```

| 概念 | AWS 託管服務 | 自建對應 |
| --- | --- | --- |
| DNS 與跨地區導流 | Route 53（延遲、地理路由）、Global Accelerator | 每個地區各放一個 NLB |
| CDN 與防護 | CloudFront＋WAF | Cloudflare |
| Load Balancer | ALB（L7）、NLB（L4） | Nginx、HAProxy |
| 運算 | EC2、ECS、EKS、Lambda | EC2＋docker compose |
| 關聯式資料庫 | RDS、Aurora（Limitless 為分片版） | EC2 上自架 MySQL／Postgres |
| 快取 | ElastiCache（Valkey、Redis） | 自架 Redis |
| 佇列與串流 | SQS、SNS、Kinesis、MSK、IoT Core（MQTT） | RabbitMQ、Kafka、Mosquitto |
| 物件儲存 | S3 | MinIO |
| 搜尋 | OpenSearch Service | 自架 Elasticsearch＋Kibana |
| 監控與 log | CloudWatch、Managed Prometheus、Managed Grafana | Prometheus＋Grafana、EFK |
| CI/CD 與映像 | CodePipeline、ECR | Jenkins、自建 Image Registry |
