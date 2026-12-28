---
title: "Tool calling: 讓模型呼叫你的程式"
track: agent
stage: 基礎
type: concept
prereq: [model/llm-api]
status: draft
tags: [agent, tool-calling, function-calling, json-schema]
sources:
  - https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools
  - https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
  - https://platform.openai.com/docs/guides/function-calling
  - https://anthropic.com/engineering/writing-tools-for-agents
---

模型不會真的執行任何東西。它只輸出「我想呼叫哪個工具、參數是什麼」，**由你的程式決定要不要執行**，再把結果交回去。

```mermaid
sequenceDiagram
  participant U as 使用者
  participant P as 你的程式
  participant M as 模型
  participant T as 工具
  U->>P: 明天台北會下雨嗎？
  P->>M: 問題＋工具定義
  M-->>P: 呼叫 get_weather(city=台北, date=明天)
  P->>P: 驗證參數、檢查權限
  P->>T: 執行
  T-->>P: 降雨機率 80%
  P->>M: 工具結果
  M-->>P: 會，記得帶傘
  P-->>U: 顯示回答
```

把這個來回重複到模型不再要求工具，就是 [[agent/agent-loop|agent loop]]。

## 情境

- 需要即時或私有的資料：天氣、訂單、資料庫
- 需要精確計算，不能讓模型心算
- 需要採取行動：建立行事曆、發送通知

## 選項: 工具怎麼設計

| 設計點 | 建議 | 原因 |
|---|---|---|
| 說明文字 | 至少三四句：做什麼、何時用、何時不要用、每個參數的意思 | 對準確度影響最大 |
| 工具數量 | 相關的操作合併成一個，用 `action` 參數區分 | 選項太多會選錯，也占 context |
| 命名 | 加上服務名稱，例如 `github_list_prs` | 工具變多時不會混淆 |
| 參數 | 用 enum 與明確格式；程式已經知道的值不要讓模型填 | 少一個出錯的機會 |
| 回傳 | 只給下一步需要的欄位，太長就分頁 | 結果會一直留在對話裡，每輪都付費 |
| 複雜的輸入 | 附一兩個範例 | 巢狀欄位光靠說明不容易懂 |

使用者 ID 就是「不要讓模型填」的典型：由程式從登入狀態帶入，模型才不會查到別人的資料。

## 取捨: 要不要強制

| 做法 | 得到什麼 | 付出什麼 |
|---|---|---|
| 讓模型自己決定（`auto`） | 不需要工具時可以直接回答 | 偶爾該用卻沒用 |
| 強制使用工具 | 一定會呼叫 | 沒必要時也呼叫；部分較新的模型不支援，會回傳錯誤 |
| 開啟 strict | 參數一定符合 schema | schema 能用的語法較少 |

Strict 只保證**格式**，不保證內容合理。金額、日期範圍、權限仍要由程式檢查。

## 錯誤怎麼處理

- 工具失敗時**也要回傳結果**並標記為錯誤，每個呼叫都要有對應的結果，否則下一次請求會失敗
- 錯誤訊息寫出下一步：「找不到訂單 123，請先用 search_orders 查詢」，比「Error 404」有用
- 同一個工具連續失敗就停止，設定重試上限
- 一次收到多個呼叫時，唯讀的可以同時跑，會寫入的依序跑
- 寫入類工具要能安全重試，例如帶一個不重複的編號，避免重複下單

## 何時選

- **步驟固定**：直接在程式裡依序呼叫 API，不需要讓模型選
- **幾個自己的函式**：直接用 tool calling
- **同一組工具要給多個 AI 應用使用**：包成 [[agent/mcp|MCP]] server
- **工具能刪除、付款或對外發送**：先看 [[agent/permissions-and-sandbox|權限與沙箱]]的分級

本地模型的工具呼叫能力差很多，實測見 [[model/local-model-benchmark|本地模型實測]]。
