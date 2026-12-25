---
title: 訊息佇列
track: system_design
stage: 流量與擴展
type: concept
prereq: [system_design/request-path]
status: draft
tags: [queue, kafka, rabbitmq, event-driven]
sources: []
---

工作太久、流量忽高忽低，或不想讓兩個服務互相等待時，在中間放一個佇列。

## 概念

| 概念 | 說明 |
| --- | --- |
| 為什麼用 | 解耦（生產者不用知道誰處理）、削峰（尖峰先排隊）、非同步（請求先回應，背景再做） |
| Queue vs Pub/Sub vs Log | Queue：一則訊息只給一個消費者（SQS、RabbitMQ）。Pub/Sub：一則訊息給所有訂閱者（SNS、MQTT）。Log：訊息保留、可重放（Kafka、Kinesis） |
| 投遞保證 | 大多是 at-least-once，所以消費者要冪等（同一訊息處理兩次結果相同） |
| 失敗處理 | 重試加退避；超過次數送到 Dead-letter Queue 人工檢查 |
| 順序 | 需要順序時用 FIFO 佇列或依 key 分區，代價是吞吐下降 |

```mermaid
flowchart LR
  P["Producer<br/>API Server"] -->|"送出工作"| Q[["Queue"]]
  Q --> C1["Consumer 1"]
  Q --> C2["Consumer 2"]
  C1 -->|"失敗重試超過上限"| DLQ[["Dead-letter Queue"]]
  P2["Producer"] -->|"發布事件"| T(("Topic"))
  T --> S1["訂閱者：寄信"]
  T --> S2["訂閱者：更新搜尋索引"]
  T --> S3["訂閱者：寫入資料湖"]
```

## 選項

| 選項 | 強項 | 適合 |
|---|---|---|
| RabbitMQ、SQS | 路由彈性，確認與重試機制完善 | 任務佇列：寄信、轉檔、產報表 |
| Kafka、Kinesis | 持久化、可重放、高吞吐、分區內有序 | 事件串流、CDC、進入 [[system_design/big-data-platforms\|大數據平台]] |
| Redis Streams | 已有 Redis 時最省事 | 中小規模 |
| MQTT | 輕量、適合不穩定的網路 | 裝置與感測器 |

## 取捨

- 換來解耦與削峰，代價是多一個系統要維護，而且結果變成非同步，畫面要能顯示「處理中」
- 訊息可能重複送達，消費者必須冪等，見 [[system_design/consistency|一致性與可用性]]
- 要求全域有序會大幅降低吞吐；多數情況只需要同一個 key 內有序

## 何時選

- 需要重放、保留多天、多個系統各讀一份：Kafka 類
- 只要「做完就好」的工作：RabbitMQ 或 SQS
- 請求能在 1–2 秒內做完、量也不大：先不要加佇列

## 概念自測

> [!question]- 可以用 Redis 當訊息佇列嗎？什麼時候要用 Kafka 或 RabbitMQ？
> Redis Pub/Sub 不持久化，離線的消費者會漏訊息；List 可做簡單佇列；Streams 有 consumer group 與 ACK，適合中小規模。Kafka 是持久化日誌，可重放、高吞吐、分區內有序，適合事件串流、CDC 與資料管線。RabbitMQ 路由彈性、確認與重試機制完善，適合任務佇列。依「需不需要重放、保留多久、吞吐多大」選擇。
