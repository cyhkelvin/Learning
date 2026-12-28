---
title: "App design: 應用設計"
track: app_design
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

依場景（資源、準確率、延遲）把元件組合成應用。元件本身的比較在各主線，這裡只寫怎麼組。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。同一類需求在不同時代的設計差很多：單一模型的應用、管線式應用、agent 應用。目前先寫管線式。

```mermaid
flowchart LR
  subgraph s0["管線式應用"]
    n0["攝影機監看"]
    n1["RAG"]
  end
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 管線式應用 | [[app_design/camera-web-monitoring\|攝影機監看: 把攝影機畫面放上網頁]] | 場景 | [[system_design/streaming-protocols\|串流協定比較]]、[[infra/media-server\|媒體伺服器]] | 草稿 |
| 管線式應用 | [[app_design/rag\|RAG: 架構入門]] | 場景 | [[data/retrieval-index\|檢索索引]]、[[model/local-llm-serving\|本地 LLM 部署]] | 草稿 |

## 還沒寫的主題

- 單一模型應用（語音聽寫、文件掃描）
- 語音 agent
- 有人工審核的 agent 流程
