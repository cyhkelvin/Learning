---
title: AI Engineer 學習地圖
---

這裡整理 AI Engineer 需要的知識，用 roadmap 安排學習順序，用知識圖譜呈現概念之間的關係。

> [!note] 建置中
> 網站正在重構，各主線的筆記會陸續加入。進度見 [issue #1](https://github.com/cyhkelvin/Learning/issues/1)。

## 架構

```mermaid
flowchart TB
  F["Foundations（先修）<br/>程式語言、統計、演算法"]
  SD["System design（概念層）<br/>為什麼選：決策與取捨"]
  subgraph T["技術主線：比較、成本、結果驗證"]
    direction LR
    D[Data] --> M[Model] --> A[Agent] --> APP[App design]
  end
  INFRA["Infra / DevOps（平台層）<br/>怎麼跑：container、k8s、監控"]
  F --> T
  SD -.-> T
  T -.-> INFRA
```

| 層 | 內容 |
|---|---|
| Foundations | 程式語言、統計、演算法、開發工具 |
| System design | 微服務、資料庫選型、一致性 / 可用性 / 持久性、快取、佇列、通訊協定選擇 |
| Data → Model → Agent → App design | 技術比較、成本與結果驗證 |
| Infra / DevOps | container、k8s、CI/CD、監控、IaC |
