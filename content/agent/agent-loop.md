---
title: Agent loop 的設計
track: agent
stage: 基礎
type: concept
prereq: [model/local-llm-serving]
status: draft
tags: [agent, loop, tool-use, context]
sources:
  - https://hermes-agent.nousresearch.com/docs/developer-guide/agent-loop
  - https://www.mariozechner.at/posts/2025-11-30-pi-coding-agent/
  - https://huggingface.co/docs/smolagents/reference/agents.md
---

agent 是「LLM＋工具＋一個迴圈」：模型決定動作、執行工具、看結果、再決定，直到做完。各家框架的差別，多半在這個迴圈裡的幾個決策點。框架本身的比較見 [[agent/harness-comparison|Agent 框架比較]]。

```mermaid
flowchart LR
  Q(["任務"]) --> CTX["組 context"] --> M["呼叫模型"]
  M -->|"要用工具"| G{"安全閘門"}
  G -->|"允許"| T["執行工具"] --> CTX
  G -->|"拒絕"| CTX
  M -->|"沒有工具呼叫"| END(["回覆並存檔"])
```

## 七個決策點

四者的骨架都是 ReAct：組 context → 呼叫模型 → 有 tool call 就執行並回填 → 沒有就結束。下面把一個 turn 拆成 7 個決策點，同時看四個框架怎麼做，以及自己設計時的建議。

```
while (true) {
  ctx = prepare(history)         // ① context 管理：壓縮、快取、注入
  res = await model(ctx, signal) // ② 可中斷的模型呼叫
  if (!res.toolCalls) break      // ③ 停止條件
  for (call of schedule(res))    // ④ tool 執行：並行還是依序
    gate(call) → run(call)       // ⑤ 安全閘門
  history.push(results)
  history.push(drainQueue())     // ⑥ 中途插話
}
afterTurn(history)               // ⑦ 存檔、memory、學習
```

| 決策點 | Hermes | pi | Claude Code | smolagents | 設計建議 |
| --- | --- | --- | --- | --- | --- |
| ① context | 超過約 50% 先壓縮；快取 system prompt；注入暫時性 prompt 層 | 幾乎不處理，prompt 很小 | 接近上限自動 compact；CLAUDE.md、skills 按需載入 | 記憶中的步驟轉成 messages；用 planning step 定期更新計畫 | 固定前段 + 變動內容放後段，加一個門檻觸發摘要 |
| ② 呼叫 | 可中斷的 API 呼叫，含錯誤和 overflow 處理 | 整條 pipeline 都能用 AbortSignal 中斷 | 串流、可中斷 | 支援串流，逐步產出每個步驟 | 一開始就支援中斷和 retry |
| ③ 停止 | 回文字就停，另有預算機制 | 沒有 tool call 才停，沒有 max-steps | 沒有 tool call 就停，Stop hook 可介入 | 呼叫 `final_answer` 就停；`max_steps` 預設 20；可用 final\_answer\_checks 驗證答案 | 無人看管時一定要有預算上限 |
| ④ 執行 | 多個 tool call 用 thread pool 平行 | TypeBox + AJV 驗證，錯誤回給模型修正 | 唯讀 tool 並行、寫入類依序 | CodeAgent 一步寫一段 Python，可在一步內串多個 tool、用迴圈；ToolCallingAgent 用 JSON | 依安全性分流，並把驗證錯誤回給模型 |
| ⑤ 安全 | 危險指令要核准，多種執行環境 | 不做權限確認，交給 container | 權限模式 + PreToolUse 等 hooks + sandbox | 本機直譯器會檢查危險 import，但不是安全邊界；可選 Docker、E2B、Modal、Blaxel | sandbox 是底線，核准機制是加分 |
| ⑥ 插話 | 中斷呼叫 | 排隊訊息在 turn 之間注入 | 可在 turn 進行中插入訊息 | step callbacks 可在步驟後暫停；`reset=False` 保留記憶續跑 | 排隊注入比硬中斷簡單 |
| ⑦ 結束後 | 存 SQLite、flush memory、背景檢討寫 skill | 交給 extension 和 session 層 | 寫入 session 紀錄、hooks | 回傳結果、token 用量、耗時；記憶留在物件裡，不跨 session 保存 | 先存檔；學習放到非同步的 side agent |

一句話：Hermes 是「loop 加上它管理的一堆狀態」，pi 是「純 loop 加事件串流」，Claude Code 是「loop 加上治理層」，smolagents 是「最小 loop，行動用程式碼表達」。

## 可以掛勾的位置

掛勾分兩種：包在模型呼叫和 tool 呼叫外面的**攔截點**（middleware），可以檢查、修改或擋下；以及在開始、每一輪、結束時觸發的**生命週期 hooks**。

| 掛勾點 | 通用 | Hermes | pi | Claude Code | smolagents |
| --- | --- | --- | --- | --- | --- |
| 模型呼叫前後 | `on_model_call` | 壓縮、暫時性 prompt 層、快取標記 | `context`、`before_provider_request`、`after_provider_response` | 不開放改寫請求；只有 `PreCompact`、`PostCompact` | 記憶轉 messages；定期 planning step |
| tool 呼叫前後 | `on_tool_call` | 危險指令核准、`tool_executor` 攔截 | `tool_call`（可擋）、`tool_result`（可改） | `PreToolUse`（可擋）、`PermissionRequest`、`PostToolUse` | executor（本機或沙盒）、危險 import 檢查 |
| 每一輪 | — | iteration 準備 | `turn_start`、`turn_end` | `PostToolBatch` | `step_callbacks` |
| 開始 | `on_start` | 產生 task\_id、建立 system prompt | `input`、`before_agent_start`、`agent_start` | `SessionStart`、`UserPromptSubmit` | 初始化 system prompt、寫入 task |
| 結束 | `on_end` | 存 session、flush memory、背景檢討 | `agent_end`、`session_shutdown` | `Stop`（可要求繼續）、`SessionEnd` | `final_answer_checks`、回傳 RunResult |
| 誰能掛 | — | 多為內部階段，靠 plugin 或改程式 | 全部開放給 extension | 外部腳本（shell、HTTP、prompt） | 建構 agent 時傳參數 |

掛勾點開放程度：pi 最開放（模型和 tool 前後都能改）；Claude Code 開放 tool 和生命週期，但不開放改寫模型請求；smolagents 用參數注入；Hermes 的功能最多，但多半是內建階段，不是給使用者掛的介面。

註：pi 依 extension 文件；Claude Code 依官方 hooks 文件，只列常用事件；Hermes 依開發者指南的 loop 步驟整理，非公開 hook API。

## 取捨

| 取捨 | 一邊 | 另一邊 | 建議 |
| --- | --- | --- | --- |
| prompt 大小 | pi：前沿模型已懂 coding agent，短 prompt 就夠 | Hermes、Claude Code：功能多，需要更多指示 | 功能用到才加 prompt，並保持穩定以命中快取 |
| 要不要 subagent | pi：不做，因為看不到它在做什麼 | Claude Code：用 subagent 隔離 context | 常需要大量搜尋或讀很多檔時再加 |
| 學習放哪裡 | 放在 loop 裡：即時，但拖慢回應 | Hermes：turn 結束後背景執行 | 非同步執行，保留人工審核開關 |
| 行動格式 | JSON tool call：Hermes、pi、Claude Code，以及 smolagents 的 ToolCallingAgent | 程式碼即行動：smolagents 的 CodeAgent，一步可串多個 tool；官方稱步數約少 30% | 強模型、需要組合多步運算時用程式碼行動，但一定要放沙盒；小模型或簡單 tool 用 JSON |

## 迴圈之外：評估、工具與人的角色

這三項不在單一 turn 裡，但決定 loop 能不能長期穩定運作。

| 面向 | Hermes | pi | Claude Code | smolagents | 設計建議 |
| --- | --- | --- | --- | --- | --- |
| 評估與回歸測試 | session 和軌跡存在 SQLite；與 Nous 的 RL 訓練環境同源，適合批次評估（推論） | 事件串流可完整記錄 session；作者用 Terminal-Bench 驗證；評估框架需自備 | 官方不提供評估框架；可用 headless 模式或 Agent SDK 批次跑任務，用 hooks 記錄 | repo 附 benchmark 腳本；可用 OpenTelemetry（OpenInference）追蹤，接 Phoenix 等評估工具 | 固定任務集加自動評分；改 prompt、skill、模型時都重跑；保存軌跡做比對 |
| tool／skill 設計與一致性 | 內建 tool 多，skill 由 agent 自己寫；一致性靠 Curator 整理、pin、`write_approval` | 只有 4 個 tool，參數用 schema 驗證；skill 依 Agent Skills 標準 | 內建 tool 由官方維護，外加 MCP；SKILL.md 按需載入 | `@tool` 由 docstring 和型別產生 schema；可從 Hub、LangChain、MCP 載入 tool；沒有 skill 機制 | tool 少而通用，命名和回傳格式一致，錯誤訊息可讀；skill 用 SKILL.md 格式，prompt 只放索引 |
| human in the loop | 危險指令核准、skill 寫入審核；cron 與 gateway 情境常無人看管 | 刻意不做權限確認；靠人在旁邊看、隨時中斷、排隊插話 | 多種權限模式、plan mode 先審計畫、hooks 自訂核准 | step callbacks 在規劃後暫停，讓人審閱或修改計畫再續跑 | 依可逆性分級：可逆的自動做，不可逆的要核准；先審計畫再執行；完成時發摘要 |

## 何時選

- **固定步驟的工作**：不需要 agent，寫成一般流程更穩、更好測
- **步驟會依結果改變**：用一個 agent 加兩三個工具
- **需要讀大量資料再彙整**：加 subagent 隔離 context
- **無人看管執行**：一定要有步數與花費上限，並放進沙箱，見 [[agent/permissions-and-sandbox|權限與沙箱]]

從零實作的練習順序見 [[agent/roadmap|Agent 學習 Roadmap]]。
