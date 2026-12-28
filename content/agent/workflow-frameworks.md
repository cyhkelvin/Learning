---
title: "工作流框架: LangGraph、Agent SDK、Dify、n8n"
track: agent
stage: 框架
type: tech
prereq: [agent/agent-loop]
status: draft
tags: [agent, langgraph, agent-sdk, dify, n8n, workflow]
sources:
  - https://docs.langchain.com/oss/javascript/langgraph/overview
  - https://docs.langchain.com/oss/python/langgraph/interrupts
  - https://code.claude.com/docs/en/agent-sdk/overview
  - https://openai.github.io/openai-agents-python/
  - https://docs.dify.ai/policies/open-source
  - https://docs.n8n.io/
---

四種工具解決不同的問題：流程由**誰決定**、用**程式還是畫面**來組。步驟固定時不需要 agent；先畫出流程，再選工具。

> [!info] 時間
> 整理於 2026-12，依官方文件整理，沒有做效能測試。可以直接使用的 agent 產品（Claude Code、pi 等）見 [[agent/harness-comparison|Agent 框架比較]]。

## 比較

```mermaid
flowchart LR
  Q{"下一步<br/>由誰決定？"}
  Q -->|"我先畫好流程"| W{"誰來維護？"}
  Q -->|"模型自己決定"| A["Agent SDK"]
  W -->|"工程師，用程式"| L["LangGraph"]
  W -->|"也有非工程師，用畫面"| V["Dify 或 n8n"]
```

| | LangGraph | Agent SDK（Claude、OpenAI） | Dify | n8n |
|---|---|---|---|---|
| 是什麼 | 把流程寫成圖的程式框架 | 現成的 agent loop，嵌進自己的程式 | 做 LLM 應用的平台 | 串接各種服務的自動化平台 |
| 怎麼組 | 程式：節點、邊、共用狀態 | 程式：指令、工具、子 agent | 畫面拖拉 | 畫面拖拉，可插入程式 |
| 流程控制 | 最明確，每一步都能指定 | 交給模型，用權限與 hook 限制 | 畫好的流程 | 畫好的流程 |
| 強項 | 中斷後續跑、等人核准、狀態保存 | 檔案、指令、MCP 等能力內建 | 內建知識庫與聊天介面 | 整合的服務多，適合定時與事件觸發 |
| 弱項 | 要學的概念多，小題大作的機會高 | 綁定供應商的程度較高 | 複雜邏輯難以版本控管與測試 | LLM 相關的測試與評估要自己補 |
| 授權 | MIT | 依各家條款 | 修改過的 Apache 2.0：不能拿來經營多租戶服務，也不能移除標誌 | Fair-code，不是 OSI 認定的開源；對外提供服務前要看條款 |

## 用框架前的檢查

| 需求 | 自己寫要多少 | 值得用框架嗎 |
|---|---|---|
| 依序呼叫三次模型 | 幾十行 | 不用 |
| 依分類走不同的路 | 一個 `if` | 不用 |
| 跑幾小時，當機後從中間繼續 | 要設計狀態保存 | 值得 |
| 等主管隔天核准再繼續 | 要保存狀態與喚醒機制 | 值得 |
| 讀檔、改檔、執行指令的 agent | 工具、權限、context 壓縮都要做 | 值得 |

## 使用 LangGraph 要注意

用 `interrupt()` 等人核准時：

- 一定要設定 checkpointer，正式環境要存在資料庫；恢復時用同一個 `thread_id`
- 恢復後，該節點會**從頭執行**，不是從中斷那一行繼續。中斷之前的程式會再跑一次，所以寄信、寫資料庫要放在中斷**之後**，或做成重複執行也沒關係

## 成本

- **學習**：框架會把 prompt 與請求包起來，出錯時要能看到實際送出的內容，先接好[[agent/observability|追蹤]]
- **維運**：Dify 與 n8n 要自己架設與更新，或付費使用雲端版
- **換掉的代價**：prompt、工具、評估題目放在框架外面，換框架時才帶得走

## 怎麼選

| 情境 | 選 | 原因 |
|---|---|---|
| 收到表單後分類、通知、寫進試算表 | n8n | 整合現成，LLM 只是其中一步 |
| 給內部同仁用的文件問答 | Dify | 知識庫與介面都有，最快看到成果 |
| 有審核、會跑很久、要能稽核的流程 | LangGraph | 狀態與中斷點都明確 |
| 處理檔案、寫程式、步驟事先不知道 | Agent SDK | 工具與權限已經做好 |
| 還不確定 | 先直接呼叫 API | 弄清楚需求再選 |

## 驗證方式

1. 挑一個真實流程，用兩個候選各做一次最小版本
2. 用同一組題目比成功率、費用與時間，見 [[model/llm-eval|LLM 評估]]
3. 故意在中途關掉程式，看能不能接著做完
4. 請另一個人改一個步驟，看要花多久
