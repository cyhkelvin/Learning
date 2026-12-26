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

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。先懂工具呼叫與迴圈，再比較框架；讓 agent 碰真實資料之前，先看權限與沙箱。

```mermaid
flowchart LR
  subgraph s0["基礎"]
    n4["Tool calling"]
    n0["Agent loop 的設計"]
  end
  subgraph s1["框架"]
    n1["Agent 框架比較"]
    n5["工作流框架"]
  end
  subgraph s4["協定"]
    n6["MCP"]
  end
  subgraph s5["架構"]
    n7["記憶與 context 管理"]
    n8["多 agent"]
  end
  subgraph s2["治理"]
    n2["權限與沙箱"]
    n9["追蹤與成本"]
  end
  subgraph s3["學習路線"]
    n3["Agent 學習 Roadmap"]
  end
  n4 --> n6
  n0 --> n1
  n0 --> n5
  n0 --> n7
  n7 --> n8
  n0 --> n9
  n0 --> n2
  n0 --> n3
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 基礎 | [[agent/tool-calling\|Tool calling：讓模型呼叫你的程式]] | 概念 | [[model/llm-api\|呼叫 LLM API]] | 草稿 |
| 基礎 | [[agent/agent-loop\|Agent loop 的設計]] | 概念 | [[model/local-llm-serving\|地端 LLM 部署]] | 草稿 |
| 框架 | [[agent/harness-comparison\|Agent 框架比較：Hermes、pi、Claude Code、smolagents]] | 技術 | [[agent/agent-loop\|Agent loop 的設計]] | 草稿 |
| 框架 | [[agent/workflow-frameworks\|工作流框架：LangGraph、Agent SDK、Dify、n8n]] | 技術 | [[agent/agent-loop\|Agent loop 的設計]] | 草稿 |
| 協定 | [[agent/mcp\|MCP：工具的共通接頭]] | 概念 | [[agent/tool-calling\|Tool calling]] | 草稿 |
| 架構 | [[agent/memory-and-context\|記憶與 context 管理]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]]、[[model/llm-api\|呼叫 LLM API]] | 草稿 |
| 架構 | [[agent/multi-agent\|多 agent：什麼時候值得拆]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]]、[[agent/memory-and-context\|記憶與 context 管理]] | 草稿 |
| 治理 | [[agent/permissions-and-sandbox\|權限與沙箱：安裝 agent 外掛前的安全評估]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]]、[[infra/docker\|Docker 映像與指令]] | 草稿 |
| 治理 | [[agent/observability\|追蹤與成本：看見 agent 做了什麼]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]]、[[model/llm-eval\|LLM 評估]] | 草稿 |
| 學習路線 | [[agent/roadmap\|Agent 學習 Roadmap：建立、控制、維運、自我更新]] | 概念 | [[agent/agent-loop\|Agent loop 的設計]] | 草稿 |

## 還沒寫的主題

- A2A 協定的實作（目前只在 MCP 筆記比較過）
- 軌跡評估：評 agent 的過程，不只評結果
- Computer use：讓 agent 操作畫面
