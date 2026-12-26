---
title: Infra / DevOps（平台層）
track: infra
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

只講**怎麼跑起來**：安裝、設定、維運。為什麼選某種架構，放在 [[system_design/index|System design]]。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。先會 Linux 與 Docker，其他服務都建立在這兩個之上。

```mermaid
flowchart LR
  subgraph s0["系統"]
    n0["Ubuntu 操作"]
    n1["WSL"]
  end
  subgraph s1["容器"]
    n2["Docker 映像與指令"]
  end
  subgraph s2["GPU 與邊緣"]
    n3["NVIDIA 平台與工具"]
  end
  subgraph s3["影音服務"]
    n4["媒體伺服器"]
  end
  subgraph s4["身分與權限"]
    n5["Keycloak 單一登入"]
  end
  n0 --> n1
  n2 --> n3
  n2 --> n4
  n2 --> n5
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 系統 | [[infra/linux\|Ubuntu 操作]] | 技術 | — | 學習中 |
| 系統 | [[infra/wsl\|WSL]] | 技術 | [[infra/linux\|Ubuntu 操作]] | 學習中 |
| 容器 | [[infra/docker\|Docker 映像與指令]] | 技術 | — | 學習中 |
| GPU 與邊緣 | [[infra/nvidia\|NVIDIA 平台與工具]] | 技術 | [[infra/docker\|Docker 映像與指令]] | 學習中 |
| 影音服務 | [[infra/media-server\|媒體伺服器]] | 技術 | [[infra/docker\|Docker 映像與指令]]、[[system_design/streaming-protocols\|串流協定選擇]] | 草稿 |
| 身分與權限 | [[infra/keycloak\|Keycloak 單一登入]] | 技術 | [[infra/docker\|Docker 映像與指令]] | 學習中 |

## 還沒寫的主題

- Kubernetes
- CI/CD
- 監控：Prometheus 與 Grafana
- 基礎設施即程式碼（IaC）
- 模型伺服器 vLLM 的架設與維運（比較見 [[model/inference-servers|推論伺服器比較]]）
