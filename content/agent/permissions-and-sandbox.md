---
title: 權限與沙箱：安裝 agent 外掛前的安全評估
track: agent
stage: 治理
type: concept
prereq: [agent/agent-loop, infra/docker]
status: draft
tags: [security, mcp, sandbox, prompt-injection, least-privilege]
sources:
  - https://supabase.com/docs/guides/ai-tools/mcp
  - https://github.com/vercel/vercel-deploy-claude-code-plugin
  - https://github.com/Yeachan-Heo/oh-my-claudecode
  - https://github.com/ChromeDevTools/chrome-devtools-mcp
  - https://owasp.org/www-project-top-10-for-large-language-model-applications/
---

外掛、MCP server 與 hook 讓 agent 能做更多事，也讓它出錯時的影響更大。**權限靠機制限制，不能只靠指令**：寫在 prompt 裡的「不要刪檔」不是安全邊界。

## 情境：三種風險同時存在時最危險

```mermaid
flowchart LR
  P["能讀私有資料"] --> R{"三者同時成立<br/>＝高風險"}
  U["會讀到不受信任的內容<br/>網頁、信件、資料列"] --> R
  E["能對外行動<br/>寫入、發送、部署"] --> R
  R --> S["拿掉其中一個，<br/>或加上人工核准"]
```

不受信任的內容可能藏有指令（prompt injection），agent 會誤以為是使用者的要求。

## 選項：工具分級

| 等級 | 例子 | 處理方式 |
|---|---|---|
| 唯讀 | 搜尋、讀檔、查詢 | 自動放行 |
| 可回復的寫入 | 改 git 管理的檔案、建立草稿 | 自動放行，保留紀錄 |
| 不可回復或對外 | 刪除、部署到正式環境、付款、寄信 | 預設拒絕，逐次由人核准 |

人工核准太多次就會變成習慣性同意，所以只在最後一級問人。

## 四個外掛的評估範例

評估時間為 2026 年底，外掛更新很快，安裝前請重新查看官方說明。

| 外掛 | 能做什麼 | 主要風險 | 較安全的用法 |
|---|---|---|---|
| Supabase MCP | 讀寫資料庫、執行 migration | 能寫入正式資料；資料列裡的文字可能帶指令 | 只連開發專案，設定 `project_ref`、`read_only=true`，並用 `features` 限制工具 |
| Vercel plugin | 部署網站 | `/deploy` 預設發佈到正式環境 | 先部署 preview，確認後再發佈 |
| oh-my-claudecode | 多 agent 編排（社群專案） | hook 在每次工具呼叫時執行，有供應鏈風險 | 只在用完即丟的環境試用 |
| Chrome DevTools MCP | 操作瀏覽器、讀取網路請求 | 看得到 cookie 與登入狀態 | `--isolated` 使用獨立設定檔，加上 `--no-usage-statistics --no-performance-crux`，並固定版本 |

## 沙箱

| 限制 | 做法 |
|---|---|
| 檔案 | 只掛載需要的資料夾，其餘唯讀 |
| 網路 | 對外連線用白名單；這是防止資料外流最有效的一層 |
| 憑證 | 不放進沙箱；需要時給短效、可撤銷、範圍小的 token |
| 資源 | 限制時間、步數、花費上限 |

用 [[infra/docker|Docker]] 可以做出基本隔離。要**測試**隔離真的有效，包括「開一個 subagent 能不能繞過」。

## 安裝前檢查清單

- [ ] 來源是官方或可信的維護者，並看過它會執行什麼
- [ ] 權限只開到剛好夠用
- [ ] 不使用 `--dangerously-skip-permissions` 這類略過確認的模式；真的要用，只在沙箱裡用
- [ ] 設定檔與 token 加進 `.gitignore`，不進版控
- [ ] 固定版本，不自動更新
- [ ] 一次只裝一個，確認沒問題再裝下一個
- [ ] 知道怎麼停用、怎麼撤銷憑證

## 何時選

- **自己的電腦、有人在旁邊看**：工具分級＋人工核准
- **長時間或無人看管**：一定要有沙箱、花費上限與外部的停止開關
- **連到正式環境**：唯讀憑證；需要寫入時走既有的 API 與審核流程，並在伺服器端限制可改的範圍

各框架內建的權限機制見 [[agent/harness-comparison|Agent 框架比較]]，練習方式見 [[agent/roadmap|Agent 學習 Roadmap]] 的控制階段。
