---
title: Agent
track: agent
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

讓模型使用工具、分步驟完成任務，並且管得住它。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。先懂迴圈，再比較框架；讓 agent 碰真實資料之前，先看權限與沙箱。

```mermaid
flowchart LR
  subgraph s0["基礎"]
    n0["Agent loop 的設計"]
  end
  subgraph s1["框架"]
    n1["Agent 框架比較"]
  end
  subgraph s2["治理"]
    n2["權限與沙箱"]
  end
  subgraph s3["學習路線"]
    n3["Agent 學習 Roadmap"]
  end
  n0 --> n1
  n0 --> n2
  n0 --> n3
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 基礎 | [[agent/agent-loop\|Agent loop 的設計]] | 概念 | [[model/local-llm-serving\|地端 LLM 部署]] | 草稿 |
| 框架 | [[agent/harness-comparison\|Agent 框架比較：Hermes、pi、Claude Code、smolagents]] | 技術 | [[agent/agent-loop\|Agent loop 的設計]] | 草稿 |
| 治理 | [[agent/permissions-and-sandbox\|權限與沙箱：安裝 agent 外掛前的安全評估]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]]、[[infra/docker\|Docker 映像與指令]] | 草稿 |
| 學習路線 | [[agent/roadmap\|Agent 學習 Roadmap：建立、控制、維運、自我更新]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]] | 草稿 |

## 還沒寫的主題

- MCP 與 A2A 協定
- 記憶設計
- 多 agent 編排
- 軌跡評估與回歸測試
- 追蹤與成本管理
