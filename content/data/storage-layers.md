---
title: 資料分類與儲存
track: data
stage: 儲存與提供
type: concept
prereq: [system_design/databases]
status: draft
tags: [object-storage, metadata, data-lake]
sources: []
---

先分清楚資料的種類，才知道該放哪裡。

## 分類

| 類別 | 例子 | 特性 | 放哪裡 | AWS |
| --- | --- | --- | --- | --- |
| Raw data（原始資料） | 影片、圖片、上傳的 CSV、錄音 | 大、只新增不修改、很少整份讀 | 物件儲存，依時間或來源分路徑 | S3（搭配生命週期轉冷） |
| Metadata（中繼資料） | 檔案路徑、擁有者、狀態、標籤、權限 | 小、常查詢、需要一致性 | 關聯式資料庫 | RDS／Aurora |
| 衍生資料 | 清理後的表、推論結果、特徵 | 可由原始資料重算 | 資料湖（Parquet）或資料倉儲 | S3＋Glue／Athena |
| 索引資料 | 全文索引、向量 | 為查詢而存，可重建 | 搜尋引擎、向量索引 | OpenSearch Service |
| 熱資料／狀態 | session、即時計數、裝置狀態 | 讀寫頻繁、可遺失或可重建 | 記憶體快取 | ElastiCache（Valkey） |
| 事件與 log | 點擊、裝置事件、應用 log、指標 | 大量、依時間、常只看近期 | 串流＋時間分區儲存 | Kinesis／MSK、CloudWatch |

```mermaid
flowchart LR
  IN["上傳／裝置／爬蟲"] --> GW["Ingestion API"]
  GW -->|"原始檔"| RAW[("Raw 區<br/>S3，只新增不修改")]
  GW -->|"metadata"| META[("RDBMS<br/>路徑、擁有者、狀態")]
  GW -->|"事件"| Q[["Queue／Stream"]]
  Q --> PROC["處理 Worker<br/>清理、推論、轉檔"]
  PROC -->|"衍生資料"| CUR[("Curated 區<br/>S3 Parquet")]
  PROC -->|"索引"| IDX[("搜尋／向量索引")]
  PROC -->|"更新狀態"| META
  CUR --> LAKE["分析與訓練<br/>Athena、Spark"]
  APP["API Server"] --> HOT[("熱資料快取")]
  APP --> META
  APP --> IDX
  APP -->|"Presigned URL"| RAW
```

## 原則

1. 大檔不進資料庫，資料庫只存路徑
2. 使用者用有時效的網址（presigned URL）直接上傳、下載，不經過 API 伺服器
3. 原始資料只新增、不修改
4. 衍生資料與索引都要能從原始資料重建

## 相關筆記

- 各類資料庫怎麼選：[[system_design/databases|資料庫型態比較]]
- 衍生資料的大量處理：[[data/spark-and-lakehouse|Spark 與湖倉]]
- 影音檔的收錄：[[data/media/formats-and-ingest|影音格式與收錄]]
- 向量與全文索引：[[data/retrieval-index|檢索索引]]
