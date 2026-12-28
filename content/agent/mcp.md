---
title: "MCP: 工具的共通接頭"
track: agent
stage: 協定
type: concept
prereq: [agent/tool-calling]
status: draft
tags: [agent, mcp, a2a, protocol, oauth]
sources:
  - https://modelcontextprotocol.io/specification/2026-07-28/changelog
  - https://blog.modelcontextprotocol.io/posts/2026-07-28/
---

MCP（Model Context Protocol）規定 AI 應用和工具之間怎麼溝通。工具包成一個 MCP server 之後，支援 MCP 的應用都能使用，不必每家各寫一次。

![沒有 MCP 時，3 個應用接 4 個工具要寫 12 個串接；有 MCP 時只要 3 + 4 個](images/mcp.svg)

> [!info] 版本
> 整理於 2026-12，依據 2026-07-28 版規格。這一版改動很大，舊教學裡的連線流程已經不適用，各家應用支援到哪一版要另外確認。

## 情境

- 同一個資料庫，想讓聊天工具、編輯器、自己寫的 agent 都能查
- 想用別人已經做好的整合，例如 GitHub、資料庫、瀏覽器

## 三個角色與三種能力

| 角色 | 是什麼 | 例子 |
|---|---|---|
| Host | 使用者操作的 AI 應用 | Claude Code、編輯器 |
| Client | Host 裡負責連線的元件，一個 server 配一個 | 由應用內建 |
| Server | 提供能力的程式 | 自己寫的資料庫查詢 server |

| 能力 | 誰決定要用 | 例子 |
|---|---|---|
| Tools | 模型 | 查詢、寫入 |
| Resources | 應用 | 檔案內容、資料表結構 |
| Prompts | 使用者 | 預先寫好的指令範本 |

最後仍然變成 [[agent/tool-calling|tool calling]]：host 把 server 提供的工具定義交給模型，模型要求呼叫時，再轉給 server 執行。

## 選項: 連線方式

| 方式 | 怎麼跑 | 適合 |
|---|---|---|
| stdio | 應用在本機啟動 server，用標準輸入輸出溝通 | 個人使用、讀本機檔案 |
| Streamable HTTP | server 是一個網路服務 | 團隊共用、雲端服務，要處理登入與授權 |

舊的 HTTP+SSE 已經淘汰，新的 server 不要再用。

### 2026-07-28 版的重點

| 改變 | 影響 |
|---|---|
| 變成**無狀態**：移除連線時的握手與 session ID | 每個請求可以送到任何一台機器，遠端 server 容易擴充 |
| 跨呼叫的狀態，由 server 發一個代號，當成一般參數傳回來 | 狀態看得見，除錯較容易 |
| Server 需要更多資訊時，回傳 `input_required`，由 client 補上後重送 | 取代 server 主動發請求 |
| Roots、Sampling、Logging 列為淘汰 | 新的 server 不要使用 |
| 工具清單要用固定順序回傳 | 提高 prompt cache 的命中率，見 [[model/llm-api\|LLM API]] |

## 取捨

| 選項 | 得到什麼 | 付出什麼 |
|---|---|---|
| 直接寫 tool calling | 最簡單，全在自己的程式裡 | 每個應用各接一次 |
| MCP server | 做一次，多處使用；有現成的可以裝 | 多一個服務要維護；工具定義占 context |
| 讓 agent 用現成的指令列工具 | 不必寫整合，模型多半已經會用 | 要給 shell 權限，範圍較難限制 |

## 和 A2A、Skills 的差別

| | 連接什麼 | 一句話 |
|---|---|---|
| MCP | Agent ↔ 工具與資料 | 能做什麼 |
| A2A | Agent ↔ 另一個 agent | 請別人做 |
| Agent Skills | 給 agent 的說明文件 | 知道怎麼做 |

三者可以一起用：Skill 說明流程，流程中透過 MCP 查資料。

## 何時選

- **只有一個應用、幾個函式**：直接 tool calling
- **兩個以上的應用要共用**：寫 MCP server
- **已有官方的 server**：先用現成的，只開需要的工具
- **安裝第三方 server 之前**：它等於在你的權限下執行別人的程式，工具說明裡也可能藏指令。先看 [[agent/permissions-and-sandbox|權限與沙箱]]的檢查清單
