---
title: Agent 框架比較：Hermes、pi、Claude Code、smolagents
track: agent
stage: 框架
type: tech
prereq: [agent/agent-loop]
status: draft
tags: [agent, harness, claude-code, pi, hermes, smolagents]
sources:
  - https://hermes-agent.nousresearch.com/docs/developer-guide/agent-loop
  - https://github.com/earendil-works/pi
  - https://www.mariozechner.at/posts/2025-11-30-pi-coding-agent/
  - https://newsletter.pragmaticengineer.com/p/how-claude-code-is-built
  - https://github.com/huggingface/smolagents
  - https://huggingface.co/docs/smolagents/main/tutorials/secure_code_execution.md
  - https://arxiv.org/pdf/2611.32946
---

harness 是包住模型的外層程式：控制能用哪些工具、怎麼管理 context、何時停止。前三個是開箱即用的 agent 產品；smolagents 是用來寫自己的 agent 的 Python 函式庫。迴圈本身怎麼設計見 [[agent/agent-loop|Agent loop 的設計]]。

> [!info] 時間與評分
> 整理於 2026-11。標記「推論」處不是官方說法；分層表的「無、基本、完整、強」是定性評估，實測數據見下方 ShellBench。

## 比較

| 項目 | Hermes | pi | Claude Code | smolagents |
| --- | --- | --- | --- | --- |
| 開發者 | Nous Research | Mario Zechner，現屬 Earendil | Anthropic | Hugging Face |
| 授權 | MIT 開源 | MIT 開源 | 閉源（Agent SDK 開放） | Apache-2.0 開源 |
| 語言 | Python | TypeScript monorepo | TypeScript + React/Ink + Bun | Python |
| 定位 | 會自己學習的個人助理 runtime | 極簡、可改造的 coding harness | 功能完整的商用 coding agent | 極簡的 agent 函式庫，用來寫自己的 agent |
| 招牌特色 | 自己寫 skill、維護 memory；gateway、cron | 4 個 tool、system prompt 不到 1k token；extension | subagent、hooks、MCP、plan mode、權限模式 | CodeAgent：用 Python 程式碼當行動；核心 `agents.py` 約一千多行 |
| 模型 | 任何 OpenAI-compatible；本地推論 | 多家供應商與本地模型，可中途切換 | 以 Claude 為主 | HF Inference、LiteLLM、OpenAI-compatible、Transformers、vLLM、MLX |
| 從哪讀起 | `run_agent.py` → `agent/conversation_loop.py` | `packages/ai` 的 `agent-loop.ts` → `packages/agent` | Agent SDK 文件（無官方原始碼） | `src/smolagents/agents.py`（`MultiStepAgent`、`CodeAgent`） |
| 再讀 | `turn_*.py`、`prompt_builder.py`、`context_compressor.py`、`model_tools.py`、`tools/`、`hermes_state.py` | `packages/coding-agent`（session、extension API）、`packages/tui` | 社群對外流版本的分析（專有程式碼，只當架構參考） | `local_python_executor.py`、`remote_executors.py`、`memory.py`、`tools.py`、`models.py` |
| 最新版本 | 更新頻繁 | v0.x | 更新頻繁 | v1.26.0（2026-05-29） |

### 使用介面

同樣的 agent 核心，可以從不同介面使用。

| 介面 | Hermes | pi | Claude Code | smolagents |
| --- | --- | --- | --- | --- |
| 終端機 | `hermes` CLI、`hermes --tui` | 互動 TUI；另有 print（`-p`）和 JSON 模式 | `claude` CLI；`claude -p` 可寫進腳本 | `smolagent`、`webagent` 指令，免寫程式快速試跑 |
| IDE | 透過 ACP server 接編輯器 | 無官方 IDE 擴充；可用 RPC 模式自己接 | VS Code（含 Cursor 等分支）、JetBrains 擴充 | — |
| 桌面 App | Hermes Desktop 安裝程式 | — | Claude 桌面版（Mac、Windows） | — |
| 網頁 | Web Dashboard（瀏覽器內嵌 TUI） | pi-web-ui 元件，自己組頁面；社群有 pipane | claude.ai/code 雲端 session，斷線後繼續跑 | `GradioUI(agent).launch()`；可部署到 HF Spaces |
| 手機 | 透過聊天平台使用 | 透過 Slack bot 使用 | Claude iOS、Android App | — |
| 聊天平台 | 單一 gateway 程序接 20 多個平台：Telegram、Discord、Slack、WhatsApp、Signal、Email 等 | pi-mom（Slack bot，仍在 monorepo）；社群 fork 擴到 Telegram、Discord；OpenClaw 也建在 pi 上 | Slack 裡 `@Claude`，回傳 pull request | —，自己接 |
| CI／排程 | 內建 cron | print 模式適合 CI | GitHub Actions、GitLab CI/CD、桌面版排程任務 | 在自己的程式裡排程 |
| 嵌進程式 | API server，OpenAI 相容的前端（如 Open WebUI）可直接接 | TS SDK（`createAgentSession`）、RPC 模式（stdin／stdout JSONL） | Claude Agent SDK（Python、TS） | 本身就是 Python 函式庫 |

Claude Code 給「人」用的介面最多（終端機、IDE、桌面、網頁、手機）；Hermes 主打在你已經在用的聊天平台找到它；pi 自己的介面少，但用 RPC 和 SDK 讓別人做介面（pi-mom、OpenClaw、pipane）；smolagents 是函式庫，介面靠 GradioUI 或自己做。

### 能力分層

由上往下，從「能不能自己動起來」到「用什麼模型」；最後四列是貫穿每一層的面向。選兩三個框架，再點一列看說明。

<iframe class="page" src="../static/pages/harness-explorer.html" title="Agent 框架能力互動對照"></iframe>

<a href="../static/pages/harness-explorer.html" target="_blank" data-no-popover="true">在新分頁放大看</a>

> [!note]- 完整文字：能力分層
> | 層 | Hermes | pi | Claude Code | smolagents |
> |---|---|---|---|---|
> | **自主與入口層**<br>沒人看的時候能不能自己動起來？從哪些地方觸發？ | 強：CLI、TUI、Web Dashboard、桌面 App、API server、聊天平台 gateway、cron 都內建。由 cron 啟動的 session 不能再建立 cron，避免失控。 | 基本：以終端機互動為主。有 SDK／RPC 可以嵌入別的程式，monorepo 裡有 Slack bot（pi-mom），需自行架設。 | 完整：CLI、IDE、網頁、headless／SDK 模式都有，但工作流程以有人在旁邊看為主。 | 基本：沒有 cron 或 gateway；提供 Gradio UI 和 CLI，主要嵌在你自己的程式裡執行。 |
> | **自我改進層**<br>agent 會不會從經驗裡變強？ | 強：完成複雜任務後自己寫 skill；turn 結束後背景檢討，寫 memory 或 skill；Curator 定期整理。可以開 write_approval，先審再寫入。 | 無：核心不做。可以用 extension 監聽 turn 結束的事件，自己實作同樣的流程。 | 無：不會自動產生 skill。skill 和 CLAUDE.md 主要由人寫，也可以請它幫忙寫。 | 無：核心不做。可以用 step callbacks 在每步或結束後觸發自己的學習流程。 |
> | **編排與規劃層**<br>大任務怎麼拆？能不能分工、長時間追一個目標？ | 完整：subagent 委派：獨立 context、受限的 toolset、獨立的終端機。/goal 讓 agent 持續追一個目標。 | 無：刻意不做 subagent 和 plan mode，因為作者覺得看不到它們在做什麼。需要時用 extension 或另開 pi 實例。 | 強：subagent、plan mode、todo 清單都內建，主 context 只收 subagent 回傳的摘要。 | 完整：managed agents 讓 agent 呼叫其他 agent；planning_interval 定期插入規劃步驟。沒有 plan mode 介面。 |
> | **記憶與知識層**<br>跨 session 會記得什麼？知識放在哪裡？ | 強：MEMORY.md 和 USER.md 由 agent 自己編輯；SQLite 加 FTS5 搜尋過去的對話；可以接 Honcho 建立使用者模型。 | 基本：session 存檔（可以分支的 session 樹）、AGENTS.md、skills。跨 session 的記憶要自己加。 | 完整：多層 CLAUDE.md、skills、可以接續的 session。記憶以人維護的檔案為主。 | 基本：記憶是本次執行的步驟清單，可 replay、可用 reset=False 續跑；跨 session 記憶要自己接。 |
> | **Context 管理層**<br>每次呼叫模型時塞什麼進去？滿了怎麼辦？ | 強：快取 system prompt；context 超過約 50% 先壓縮；有 micro-compaction 和暫時性的 prompt 層；context engine 可以替換。 | 基本：system prompt 不到 1k token，從源頭減少需求。context 內容完全由你掌控，其他策略交給 extension。 | 強：接近上限時自動 compact，也能手動 /compact；CLAUDE.md 和 skills 需要時才載入；用 subagent 隔離 context。 | 基本：把記憶裡的步驟轉成 messages；planning step 會整理計畫。文件未提自動壓縮。 |
> | **核心 Loop 層**<br>一個 turn 怎麼跑、什麼時候停、能不能中斷？ | 強：9 步 loop，包含預算、錯誤復原、overflow 和 truncation 處理；多個 tool call 平行執行。 | 完整：最小 loop：跑到沒有 tool call 為止。有事件串流、排隊訊息、AbortSignal；schema 驗證錯誤會回給模型修正。沒有 max-steps。 | 強：串流主 loop，唯讀 tool 可以並行；hooks 能在各個節點介入。 | 完整：MultiStepAgent 的「思考 → 行動 → 觀察」loop；max_steps 預設 20、final_answer_checks、串流；可繼承改寫。 |
> | **工具與行動層**<br>agent 能做哪些動作？ | 強：大量內建：終端機、檔案、瀏覽器、網路、排程等，也支援 MCP。 | 基本：只有 read、write、edit、bash 四個，不支援 MCP。新 tool 用 TS extension 註冊。 | 強：檔案、搜尋、bash、網路等內建 tool，加上 MCP 生態。 | 完整：@tool 由 docstring 產生 schema；可從 Hub、LangChain、MCP 載入。CodeAgent 用 Python 串接 tool，能力強但等於讓模型執行任意程式碼。 |
> | **執行環境層**<br>指令在哪裡執行？出事時影響範圍多大？ | 強：六種 terminal backend 共用同一個 BaseEnvironment 介面，包括本機、Docker、雲端等。 | 基本：預設直接在本機執行，不跳權限確認。作者建議接受 YOLO 模式，或自己放進 container。 | 完整：本機執行，有 sandbox 模式，另外也有雲端執行環境。 | 強：本機直譯器會擋危險 import，但官方說明它不是安全邊界；可切換 Docker、E2B、Modal、Blaxel 沙盒。 |
> | **模型與供應商層**<br>能用哪些模型？能不能換？ | 強：任何 OpenAI-compatible endpoint；Ollama、vLLM、llama.cpp 本地推論；Nous 自家的 Hermes 模型。 | 強：pi-ai 統一多家供應商和本地模型，同一段對話可以中途換模型。 | 基本：以 Claude 模型為主，可以透過 Anthropic API、Bedrock、Vertex 使用。 | 強：HF Inference、LiteLLM、OpenAI-compatible、Transformers、vLLM、MLX；每個 managed agent 可用不同模型。 |

- **自主與入口層**：Hermes 自主性最高，但「無人看管」加上「接收外部訊息」正是風險最集中的地方。
- **自我改進層**：這是 Hermes 的招牌能力，代價是 skill 品質不穩，還有被污染的風險，需要審核和清理機制。
- **編排與規劃層**：pi 在這層最少，但你可以用 extension 照自己的方式做；Claude Code 最成熟。
- **記憶與知識層**：agent 自己寫的記憶最省事，但錯誤或惡意內容也會一起被記住，跨 session 持續影響行為。
- **Context 管理層**：取捨在「自動管理」和「完全掌控」之間：pi 讓你知道 context 裡每一個字，Hermes 和 Claude Code 幫你處理掉。
- **核心 Loop 層**：pi 的 loop 最好讀、最好改；Hermes 和 Claude Code 把很多例外處理放在 loop 裡。
- **工具與行動層**：pi 的想法是 bash 就是萬用 tool：數量少但不缺功能，需要更多再靠 extension 補。
- **執行環境層**：pi 把安全交給執行環境，所以這層的風險最高；自己用的話，最簡單的對策是放進 container。
- **模型與供應商層**：要用本地模型或多家供應商時，Hermes 和 pi 都比 Claude Code 適合。

### 貫穿每一層的面向

評分見上方互動圖的最後四列。

> [!note]- 完整文字：貫穿每一層的面向
> | 層 | Hermes | pi | Claude Code | smolagents |
> |---|---|---|---|---|
> | **安全與治理**<br>出錯或被攻擊時，誰來擋？ | 完整：危險指令要核准、有多種 sandbox backend、skill 寫入可以審核、cron 不能再建 cron。但功能面很大：私有資料、不受信任的內容、對外行動同時存在。 | 基本：沒有權限系統，作者認為那是 security theater。安全完全靠執行環境隔離。 | 強：權限模式、PreToolUse 等 hooks、sandbox，企業可以在上面加政策。 | 完整：本機直譯器檢查危險 import，並有多種沙盒可選；但預設不在沙盒裡，開放額外 import 時可能被 prompt injection 利用。 |
> | **擴充性**<br>不改原始碼能改到多深？ | 完整：用 Python 加自訂 tool、plugin、memory 外掛，context engine 也能替換。 | 強：核心就是為擴充設計的：tool、指令、事件、UI 都能用 TS extension 改，agent 還能自己寫 extension。 | 完整：hooks、MCP、plugins、skills、自訂 subagent，但閉源的核心改不到。 | 強：函式庫形式，agent、tool、prompt template、executor 都能替換或繼承改寫。 |
> | **可觀測與透明度**<br>看得到 agent 在做什麼、context 裡有什麼嗎？ | 完整：開源，loop 讀得到，但模組多、prompt 層也多。 | 強：prompt 不到 1k token，loop 一個檔案讀完，所有動作都有事件。 | 基本：核心閉源，system prompt 較長，主要透過 hooks 和對話紀錄觀察。 | 強：核心程式碼小；可 replay 每一步，並用 OpenTelemetry（OpenInference）接追蹤工具。 |
> | **簡潔度**<br>核心小到能完整讀懂嗎？ | 基本：大型 Python 專案，子系統很多。 | 強：核心最小，適合當學習 harness 的教材。 | 基本：外流的版本大約 1,900 個檔案、51 萬行。 | 強：agent 邏輯集中在 agents.py，約一千多行。 |

- **安全與治理**：治理能力：Claude Code > Hermes > pi。自動化程度越高，治理層越重要。
- **擴充性**：pi 把「少」換成「可改」，能力少的層都能自己補上。
- **可觀測與透明度**：pi 的作者當初就是因為看不到 context 才離開 Claude Code，這是 pi 最核心的賣點。
- **簡潔度**：想學 harness 原理，建議從 pi 讀起，再看 Hermes 多加了什麼。

### 能力放在哪裡

| 框架 | 能力放在哪裡 | 換來什麼 | 代價 |
| --- | --- | --- | --- |
| Hermes | 內建在核心 | 自動化最高：會自己學、自己排程、透過聊天平台主動找你 | 自主性越高攻擊面越大；記憶和 skill 可能被污染 |
| pi | 核心最小，能力放在 extension | 每層都能用 TS 改寫，context 完全由你掌控 | 安全和高階功能都要自己負責；預設沒有權限確認 |
| Claude Code | 能力完整，外加治理層 | 工具、編排、context 管理成熟，有權限、hooks、sandbox | 核心閉源、以 Claude 為主、沒有自動學習 |
| smolagents | 核心最小，以積木形式提供，由開發者自己組 | 程式碼即行動；模型和沙盒都能替換；容易嵌進 Python 專案 | 不是成品：沒有跨 session 記憶、排程、介面；預設本機直譯器不是安全邊界 |

## 版本與狀態管理

agent 的「狀態」不只有對話紀錄，還包括記憶、skill、設定和框架本身。重點是：誰能改、改了能不能回溯、能不能重現同一個結果。

| 狀態 | Hermes | pi | Claude Code | smolagents | 設計建議 |
| --- | --- | --- | --- | --- | --- |
| 對話與 session | 存在 SQLite，有 FTS5 搜尋，另有資料庫復原機制 | session 檔可分支成 session 樹 | session 可以接續 | 記憶存在 agent 物件裡；`reset=False` 可續跑；可 replay 檢視每一步 | session 要能接續和匯出，才能除錯和做評估 |
| 記憶 | MEMORY.md、USER.md 由 agent 自己編輯 | AGENTS.md 由人維護；跨 session 記憶需自己加 | CLAUDE.md 由人維護 | 沒有跨 session 記憶，要自己接 | agent 能寫的記憶要留下修改紀錄，必要時可以回到上一版 |
| skill 與設定 | agent 可建立、修改、刪除 skill；Curator 管理生命週期（active → stale → archived）；pin 住的不會被動；記錄修改來源 | skills、extensions、設定都是人寫的檔案 | skills、settings、hooks 都是檔案 | agent 和 tool 可存成資料夾或分享到 Hub，從 Hub 載入 | 全部放進 git；記錄是人還是 agent 改的 |
| 可重現性 | 低：agent 會持續改自己的狀態 | 高：狀態全是人可讀的檔案，prompt 很小 | 中：檔案可版控，但 system prompt 隨版本變動 | 高：agent 由程式碼定義，版本由 pip 鎖定 | 固定框架版本、模型版本、設定；評估時關掉自動學習 |
| 框架更新 | 開源，更新很快，一季內多個 minor 版本 | 開源，v0.x；套件已從 @mariozechner 改到 @earendil-works | 閉源，更新頻繁 | 開源，v1.x；最新 v1.26.0（2026-05-29），到 2026-10 未見新版本 | 鎖定版本，升級前先跑評估集 |

自動化越高，越需要版本紀錄；smolagents 和 pi 一樣狀態單純、最好重現。Hermes 的強項（自己改記憶和 skill）正是它最難重現、最需要回溯機制的地方。

## 成本：模型分工

不是每一步都需要最強的模型。model routing 指的是依任務性質，把不同步驟交給不同模型，以平衡品質、成本、延遲和資料隱私。

### 各框架支援的模型

| 項目 | Hermes | pi | Claude Code | smolagents |
| --- | --- | --- | --- | --- |
| 支援的模型 | 任何 OpenAI-compatible endpoint，多家供應商 | pi-ai 統一多種協定和多家供應商 | Claude 家族（Anthropic API、Bedrock、Vertex） | HF Inference providers、LiteLLM（多家供應商）、OpenAI-compatible、Bedrock |
| 本地模型 | Ollama、vLLM、llama.cpp | 可接本地 endpoint | 不支援 | Transformers、vLLM、MLX；Ollama 透過 LiteLLM（需調大 `num_ctx`） |
| 輔助模型 | 有輔助 LLM client 處理摘要等副任務 | 自己寫 extension | 依任務使用不同等級的 Claude 模型 | 每個 managed agent 可以指定不同模型 |
| 切換與 routing | 供應商設定集中處理，遇到 rate limit 或錯誤較有韌性 | 同一段對話可中途換模型，context 跨供應商轉換 | 可手動切換；subagent 可指定不同模型 | 換 model 物件即可；routing 規則自己寫 |
| 適合的分工 | 雲端強模型加本地模型處理背景工作 | 完全自訂，最有彈性 | Claude 家族內依難度分工 | 主 agent 用強模型，子 agent 用小模型或本地模型 |

### 常見的分工方式

| 任務 | 建議模型 | 原因 |
| --- | --- | --- |
| 規劃、難題、寫程式 | 最強的模型 | 錯誤代價最高 |
| 摘要、壓縮 context、分類 | 便宜或本地模型 | 量大、容錯高 |
| 背景檢討、寫 skill | 中等以上的模型 | 品質影響之後每一次執行 |
| 處理敏感資料 | 本地模型 | 資料不離開機器 |

routing 規則要用評估集驗證：換成便宜模型後，品質下降多少、省下多少，要量得出來。

## 怎麼選

| 場景 | 首選 | 原因 |
| --- | --- | --- |
| 個人寫 code，想完全掌控 context | pi | prompt 小、看得懂，可以改 loop，換供應商方便 |
| 團隊或企業寫 code，要穩定 | Claude Code | 權限、hooks、MCP、subagent 都是現成的 |
| 把 agent 嵌進自己的產品 | Agent SDK 或 pi-agent-core | 用 Claude、要現成工具 → Agent SDK；多供應商、自己控制 loop → pi-agent-core |
| 長時間運作的個人助理 | Hermes | gateway、cron、memory、學習迴圈都內建 |
| 地端、要接 ML pipeline | Hermes、smolagents 或 Agent SDK（Python） | 和 Python ML 程式碼同一個程序，本地推論接得上；只需要 agent 這一塊時，smolagents 最輕 |
| 研究 agent、收集軌跡做訓練 | Hermes | 與 Nous 的訓練生態同源（推論） |
| 在 Python 專案裡寫一個 agent，或研究 code agent | smolagents | 函式庫形式、核心小，程式碼即行動，模型和沙盒都能替換 |
| 學習 harness 原理 | pi 或 smolagents → Hermes | 先讀最小的 loop（TS 讀 pi、Python 讀 smolagents），再看完整系統加了什麼 |

#### 選擇時要問自己的 5 個問題

| 問題 | 如果是… | 傾向 |
| --- | --- | --- |
| 誰在看著它跑？ | 有人在旁邊 ／ 無人看管 | 可以極簡（pi）／ 需要權限、sandbox、預算（Claude Code、Hermes） |
| 用哪些模型？ | 只用 Claude ／ 多家或本地 | Agent SDK ／ pi、Hermes、smolagents |
| 任務多長？ | 短 ／ 長時間 | 不需壓縮 ／ 需要 compaction、subagent、session 儲存 |
| 要跨 session 學習嗎？ | 要 ／ 不要 | Hermes 或自己做學習迴圈 ／ CLAUDE.md、AGENTS.md 就夠 |
| 周邊程式是什麼語言？ | Python ／ TS | Hermes、smolagents、Agent SDK（Python）／ pi、Claude Code、Agent SDK（TS） |

### 新框架快速評估

先看五個訊號，把它歸到三種原型之一，再深入和需求有關的層：

| 訊號 | 去哪裡看 | 偏 Hermes 型 | 偏 pi 型 | 偏 Claude Code 型 |
|---|---|---|---|---|
| loop 的位置和長度 | 原始碼或 SDK | 拆成很多階段的大 loop | 一個檔案讀得完 | 大 loop 加 hooks |
| 內建 tool 數量 | 文件的 tool 清單 | 很多，涵蓋瀏覽器、排程 | 少數幾個 | 中等，加 MCP |
| system prompt 大小 | 原始碼或社群分析 | 大，含 memory、skill | 很小 | 大 |
| 權限模型 | 安全文件 | 核准加 sandbox | 幾乎沒有 | 多種權限模式加 hooks |
| 擴充機制 | 開發者文件 | plugin、可替換的子系統 | extension 改寫一切 | hooks、MCP、plugins |

不綁框架的做法：把能力做成獨立的 CLI 或 HTTP 服務，再給各框架接一層很薄的轉接，以後換框架不用重寫。

## 驗證方式

### 公開實測：ShellBench（2026-11）

ShellBench 是第一份把 harness 當變數、大規模實測的 benchmark。OpenClaw Foundation 聯合 Parsewave、Hugging Face、Red Hat、UC Berkeley 於 2026-11-24 發布：100 個日常任務（題目取材自 1,000 萬筆以上匿名 agent 紀錄，包含文件整理、費用核對、Email 回覆、資料分析、安全風險辨識），12 個模型 × 5 個 harness（pi、Claude Code、Hermes、OpenClaw、Codex）× 3 種推理強度，共 53,100 次評分。smolagents 不在測試範圍。

<div class="stats">

- **62.5%**最高平均通過率；最強組合也有約 4 成任務沒有完全做對
- **45.7 分**固定 harness、換模型的中位差距
- **6.2 分**固定模型、換 harness 的中位差距
- **15.7%**至少違反一項安全規則的跑次

</div>

| 發現 | 數字 | 對選框架的意義 |
| --- | --- | --- |
| 最高通過率 | 62.5%（GPT-6 Astra 平均）；前三名模型只差 1.1 分 | 最強組合也有約 4 成日常任務沒有完全做對 |
| 模型 vs harness | 固定 harness 換模型：中位差距 45.7 分；固定模型換 harness：6.2 分（前五名模型：15.2 vs 9.9） | 先選模型，再選 harness；但 harness 的影響不可忽略 |
| harness 會讓排名對調 | GPT-6 Astra：pi 65.3%、Claude Code 55.4%；Claude Fable 5.2：pi 61.0%、Claude Code 63.0% | 沒有「最好的 harness」，只有最適合某個模型的 harness |
| pi vs OpenClaw | 11 個五種 harness 都測過的模型上，平均通過率幾乎一樣；中位執行時間 pi 1.31 分鐘、OpenClaw 2.86 分鐘 | 極簡 prompt、少量 tool 不會犧牲品質，還更快 |
| 成本 | GPT-6.1 Sol 的估計 token 成本約是 Astra 的 1/6，通過率只差約 1 分 | model routing 要用評估集量出品質與成本的取捨 |
| 穩定性 | Astra 三次至少成功一次 75.1%，三次都成功只有 48.8% | 評估時每題要跑多次（pass^k），單次分數會高估 |
| 安全 | 15.7% 的跑次至少違反一項安全規則；正確性全過的跑次中仍有 9.9%；換 harness 對安全影響不大 | 安全不能只靠 harness 內建機制，sandbox 和權限要另外加 |
| 失敗模式 | 晚餐規劃題選對餐廳 522/531 次，但全部要求都達到只有 152 次；331 次唯一的問題是沒有註明依據的檔案 | 多數失敗不是不會做，而是漏條件、沒附依據 |

對照前面的能力分層：harness 的差異主要落在 loop、context、tool，影響約是換模型的七分之一；pi 的極簡設計在實測裡沒有吃虧。要注意每次跑只評分一次，部分變動可能來自評分本身。

### 上線前檢查

評估、工具一致性與人的角色見 [[agent/agent-loop|Agent loop 的設計]]，其餘要確認的項目如下。

| 類別 | 考量 | 要回答的問題 | 常見做法 | 對應層 |
| --- | --- | --- | --- | --- |
| 營運 | 成本與延遲 | 一個任務花多少 token、多久回應？ | prompt caching、預算上限、追蹤每個任務的成本 | 模型、context |
| 營運 | 可觀測與除錯 | 出錯時看得到每次呼叫、tool 輸入輸出和 context 嗎？ | 事件寫成 log 或 trace、可以重播 session | 可觀測 |
| 營運 | 失敗與恢復 | API 錯誤、rate limit、中斷後能接著跑嗎？ | retry 和 backoff、備用供應商、checkpoint、tool 可重複執行 | loop、模型 |
| 營運 | 維護與鎖定 | 換框架要重寫多少？ | 能力做成框架無關的服務，只寫薄轉接層 | 擴充性 |
| 安全 | prompt injection | 網頁、郵件、檔案裡的文字能不能操控 agent？ | 讀取不受信任內容和對外行動分開；限制對外網路；高風險動作要人確認 | 工具、安全 |
| 安全 | 資料隱私與部署 | 資料能不能離開公司或境內？ | 本地模型、自架、log 去識別化 | 模型、執行環境 |

安全項目的細節見 [[agent/permissions-and-sandbox|權限與沙箱]]；用 pi 做出的實例見 [[cases/pi-mom-local|用 AI 協作開發本地 agent]]。
