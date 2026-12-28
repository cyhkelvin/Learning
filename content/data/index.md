---
title: "Data: 資料"
track: data
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

資料從哪裡來、怎麼處理、放在哪裡、怎麼給模型和應用使用。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。資料的生命週期是取得、攝取、清理、轉換、驗證、標記、儲存。目前先寫了取得、影音、轉換與儲存。

```mermaid
flowchart LR
  subgraph s0["取得"]
    n0["公開資料集"]
  end
  subgraph s1["影音"]
    n1["影音格式與收錄"]
    n2["FFmpeg"]
  end
  subgraph s2["轉換"]
    n3["Spark 與湖倉"]
  end
  subgraph s3["儲存與提供"]
    n4["資料分類與儲存"]
    n5["檢索索引"]
  end
  n1 --> n2
  n4 --> n5
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 取得 | [[data/datasets\|公開資料集]] | 技術 | — | 學習中 |
| 影音 | [[data/media/formats-and-ingest\|影音格式與收錄]] | 技術 | — | 草稿 |
| 影音 | [[data/media/ffmpeg\|FFmpeg: 常用指令]] | 技術 | [[data/media/formats-and-ingest\|影音格式與收錄]] | 學習中 |
| 轉換 | [[data/spark-and-lakehouse\|Spark 與湖倉]] | 技術 | [[system_design/big-data-platforms\|大數據平台比較]]、[[foundations/python/concepts\|Python 核心概念]] | 草稿 |
| 儲存與提供 | [[data/storage-layers\|資料分類與儲存]] | 概念 | [[system_design/databases\|資料庫型態比較]] | 草稿 |
| 儲存與提供 | [[data/retrieval-index\|檢索索引: 切塊、向量與關鍵字]] | 技術 | [[data/storage-layers\|資料分類與儲存]] | 草稿 |

## 還沒寫的主題

- 資料清理與品質驗證
- 標註流程
- 文件 OCR 的資料處理
- 資料授權與內容保護
