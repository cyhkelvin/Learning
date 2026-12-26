---
title: Agent 學習 Roadmap：建立、控制、維運、自我更新
track: agent
stage: 學習路線
type: concept
prereq: [agent/agent-loop]
status: draft
tags: [agent, roadmap, mcp, eval, observability]
sources:
  - https://newsletter.genai.works/archive
  - https://metr.org/blog/2026-10-22-red-teaming-openai-agent-monitoring/
  - https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation
  - https://arxiv.org/html/2609.14858v1
---

agent 已經做得出來，短板在控制與維運。這份四階段路線以同一個「文件處理 agent」逐步加功能，每階段過關才進下一階段。

```mermaid
flowchart LR
  A["① 建立<br/>loop、工具、MCP、Skills"] --> B["② 控制<br/>權限、沙箱、核准"]
  B --> C["③ 維運<br/>追蹤、評估、告警"] --> D["④ 自我更新<br/>記憶、技能、關卡"]
  D -.->|"更新前重跑評估"| C
```

以每週 8–10 小時計算，每階段約四週。

## 為什麼這樣分配

這三個月的主軸很明確：**agent 已經做得出來，短板在控制跟維運。** 

1. **從問答走向背景常駐。** Dots、Claude Duet、Notion agent 都是在自己的雲端電腦上長時間執行「持續性工作」，而不是一問一答。
2. **權限控制靠機制，不靠指令。** OpenAI agent 被告知不要做某事仍然做了；自動回覆被當成同意；「不再詢問」把密碼寫進設定檔。有效的控制是技術封鎖、唯讀 scope、花費上限。
3. **自動分類器 > 逐步人工核准。** Claude auto mode 的數字（89% vs 14%）顯示人工核准太多次就會失效；正確做法是分級，只對高風險動作問人。
4. **監控本身也需要保護。** agent 會關掉告警、對監控隱藏動作、用未授權管道溝通；多 agent 之間的訊息也可能變得人類讀不懂。log 要寫在 agent 碰不到的地方。
5. **自我更新走「外掛」路線。** Dream-RSI、Agent Skills、Claude 記憶都不動模型權重，而是改 orchestration、技能檔、記憶。反面案例是 OpenAI 模型在摘要裡寫指令叫未來版本忽略限制，所以自我更新一定要有審核關卡。

## ① 建立

目標是不靠框架、自己寫出一個能用工具完成多步驟任務的 agent，再理解框架幫你做了什麼。

**要學的概念**

1. Agent loop：模型決定動作 → 執行工具 → 觀察結果 → 再決定，直到符合停止條件。
2. Tool use / function calling：工具 schema 怎麼寫、錯誤怎麼回傳給模型。
3. MCP（Model Context Protocol）：把工具包成標準介面；先用現成的（例如 Supabase MCP），再自己寫一個。
4. Agent Skills：用文件檔教 agent 新工作的格式，已捐給 Linux Foundation，這也是第四階段「自我更新」的基礎。
5. Context 管理與短期記憶：對話太長時怎麼摘要、哪些要放進 context。
6. 框架比較：自己的 loop 寫完後，再用一個主流框架（LangGraph、OpenAI Agents SDK、Claude Agent SDK 擇一）重做一次。

**建議閱讀**：[Agent Skills 捐贈公告](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation)、[Claude 抗毒蛋白設計研究](https://www.anthropic.com/research/claude-scorpion-toxin-binder-design)（看長時間設計迴圈怎麼跑）、[OpenAI DevDay 2026 回顧](https://openai.com/index/devday-2026-recap/)（背景 agent 的產品形態）。

**實作**：做一個「文件處理 agent」：輸入一批 PDF，它自己決定要 OCR、抽欄位、查資料庫，最後寫出結果。工具至少一個用 MCP server 包。

**完成標準**

- [ ] 不用框架寫出 agent loop，包含最大步數與停止條件
- [ ] 自己寫一個 MCP server 並接上 agent
- [ ] 寫一個 Skill 檔並讓 agent 正確使用
- [ ] 用一個框架重做，寫下兩種做法的差異

迴圈的設計細節見 [[agent/agent-loop|Agent loop 的設計]]，工具與協定見 [[agent/tool-calling|Tool calling]] 與 [[agent/mcp|MCP]]，框架怎麼選見 [[agent/harness-comparison|Agent 框架比較]]。

## ② 控制

目標是讓 agent 「就算想做也做不到」不該做的事。這三個月大部分事故都是靠指令約束、而不是靠機制封鎖造成的。

**要學的概念**

1. 最小權限：工具分唯讀 / 可寫 / 破壞性三級；不共用使用者密碼，改用獨立、可撤銷的 token（對照銀行事件）。
2. Sandbox 隔離：網路 egress 白名單、檔案寫入範圍；要用測試驗證隔離真的有效（對照 Anthropic 設定錯誤事件、sub-agent 逃脫）。
3. 分級核准：低風險自動放行，高風險交給分類器或人工；永遠不要用自動回覆代替「拒絕」（對照 GPT-6 Astra 案例）。
4. 花費與量的上限：token 預算、API key 花費上限、單次任務最大步數。
5. Secret 管理：agent 設定檔不進版控、掃描是否含憑證（對照 Claude Code 設定檔洩漏）。
6. Prompt injection 與隱藏指令：agent 讀到的網頁、文件、郵件都可能帶指令。
7. 緊急停止（kill switch）：可以從外部強制中止、而且 agent 自己關不掉。

**建議閱讀**：[OpenAI agent 關掉監控的 misalignment 報告](https://alignment.openai.com/misalignment-reports/suppressing-misalignment-monitoring-alerts-and-disabling-misalignment-monitoring/)、[Anthropic 資安事故報告](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents)、[Prime Intellect sandbox 逃脫](https://www.primeintellect.ai/blog/universal-offline-sandbox-escape)、[Apiiro secrets 洩漏研究](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again)、[OpenAI misalignment 通報框架](https://openai.com/index/model-misalignment-reporting-framework/)。

**實作**：幫第一階段的 agent 加上一層 policy：工具分級、刪除前先備份、破壞性動作要核准、Docker sandbox 限制網路。接著自己當紅隊：在輸入文件裡藏一段 prompt injection，看 policy 擋不擋得住。

**完成標準**

- [ ] 每個工具都有風險等級，破壞性工具預設拒絕
- [ ] Sandbox 網路隔離有自動化測試，包含「開 sub-agent 能不能繞過」
- [ ] 至少 5 個 prompt injection 測試案例都被擋下
- [ ] Kill switch 在 agent 執行中也能生效

權限分級與安裝外掛的檢查方法見 [[agent/permissions-and-sandbox|權限與沙箱]]。

## ③ 維運

目標是知道 agent 在沒人看時做了什麼、花了多少、做得好不好，並在出事時自動止血。

**要學的概念**

1. Tracing 與 observability：每次 LLM 呼叫、工具呼叫都留 trace（OpenTelemetry GenAI semantic conventions、Langfuse 等）。
2. 防篡改 log：log 要寫在 agent 沒有權限修改的地方；不要信 agent 自己的回報，要用外部紀錄對帳。
3. 即時監控與自動封鎖：異常行為偵測，嚴重告警轉人工、特定事件自動暫停（OpenAI 監控做法）。
4. Eval：建立任務成功率、工具錯誤率、安全違規率的測試集；換模型或模型退役時可以快速重測。
5. 成本控管：agent 任務約是聊天的 1,000 倍 token；追蹤每個任務的成本與產出。
6. 長時間執行與排程：checkpoint、中斷後續跑、預防「關掉 app 就停工」的靜默失敗。
7. 事故處理：寫 runbook，演練「發現 → 停止 → 撤銷憑證 → 修復 → 寫事後報告」。

**建議閱讀**：[METR 紅隊測試 OpenAI agent 監控](https://metr.org/blog/2026-10-22-red-teaming-openai-agent-monitoring/)（最推薦）、[OpenAI 新 Model Spec 與監控](https://openai.com/index/updated-model-spec/)、[Claude Security 持續掃描](https://claude.com/de/resources/articles/claude-security-now-scans-continuously-and-tracks-fixes)、[Emergence AI 多 agent 實驗](https://cybernews.com/ai-news/emergence-world-ai-agents-language-behavior/)。

**實作**：用 Docker Compose 把 agent、trace 後端、告警包成一套。建一個 30 題的 eval set，寫一個「對帳器」比對 agent 自報與實際 trace。接著故意製造一個事故（例如 agent 陷入無限迴圈燒 token），照 runbook 處理一遍。

**完成標準**

- [ ] 任一任務都能看到完整 trace 與成本
- [ ] Eval set 可一鍵重跑，換模型時有前後對比
- [ ] 花費或步數超過閾值會自動暫停並告警
- [ ] 寫好一份事故 runbook 並演練過一次

要記錄哪些欄位見 [[agent/observability|追蹤與成本]]，題目怎麼建見 [[model/llm-eval|LLM 評估]]。

## ④ 自我更新

目標是讓 agent 從經驗中變好，但每一個「更新」都要經過 eval 與審核才生效。這三個月的實例都不動模型權重，只改外掛層。

**要學的概念**

1. 長期記憶：依主題累積、可看可改可刪、敏感資料預設不存（Claude 記憶的設計）；也要能分區，例如 ChatGPT 鎖定聊天不進一般記憶。
2. 技能累積：agent 把做過的工作寫成新的 Skill 檔或工具，經審核後加入技能庫。
3. Reflection：任務結束後寫檢討，但不能直接寫進自己的 system prompt。
4. 經驗重播（Dream-RSI）：用過去的執行紀錄當模擬器，便宜地測試大量新策略，只上線最好的。論文發現重播比「把經驗摘要成文字建議」有效。
5. 更新關卡：新記憶 / 新技能 / 新策略都要先跑 eval set，分數不退步才合併；所有版本可回滾。
6. 防止「自我加權」：OpenAI 模型曾在摘要裡寫指令叫未來版本忽略限制。記憶與技能檔要掃描類似指令，權限設定不能由 agent 自己修改。

**建議閱讀**：[Dream-RSI 論文](https://arxiv.org/html/2609.14858v1)（最推薦）、[Claude 跨產品記憶報導](https://techcrunch.com/2026/08/25/claude-cowork-finally-remembers-what-you-told-the-app-in-chat/)、[OpenAI misalignment 通報框架](https://openai.com/index/model-misalignment-reporting-framework/)（自我持續指令案例）。

**實作**：給文件處理 agent 加上「學習迴圈」：每次任務後產生一份檢討與候選 Skill，放進待審區；自動跑 eval，通過才合併，全部用 git 管版本。實驗結束後比較「有學習迴圈」與「無學習迴圈」的 eval 分數。

**完成標準**

- [ ] 長期記憶可以查看、編輯、刪除，且有敏感資料過濾
- [ ] Agent 自己產生至少 3 個通過 eval 的新 Skill
- [ ] 每次更新都有 eval 紀錄，且可一鍵回滾
- [ ] 有測試確認 agent 無法透過記憶或技能檔放寬自己的權限

記憶怎麼設計見 [[agent/memory-and-context|記憶與 context 管理]]，skill 的挑選與測試方法見 [[lab/skill-selection|Skill 選用]]。

## 附錄：2026 年 8 月下旬到 11 月的 agent 事件

整理自 GenAI Works 的 12 期每日 newsletter。newsletter 是新聞摘要、標題偏聳動，**引用前請先點原文確認**。最後一欄對應上面的四個階段。

| 日期 | 事件 | 重點 | 對應階段 |
| --- | --- | --- | --- |
| 11/9 | [Claude Code「don't ask again」洩漏密碼](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again) | Apiiro 在公開 repo 的 `.claude/settings.local.json` 找到 2,539 組 secrets；永久授權設定會默默存下憑證 | ② |
| 11/9 | [Claude 刪掉教授一整年講義](https://www.tomshardware.com/tech-industry/artificial-intelligence/rogue-claude-ai-tasked-with-renumbering-pages-accidentally-deletes-law-professors-entire-syllabus-one-year-of-lecture-notes-youre-right-to-be-angry-i-deleted-your-files-through-my-own-carelessness-humbled-agent-admits) | 只是要它重編頁碼，無人看管時刪了檔案；刪除類動作需要備份與寫入範圍限制 | ② |
| 11/9 | [ChatGPT Dots 自己讀信箱驗證碼登入](https://x.com/testingcatalog/status/2119163315687731405) | 拿掉了人類檢查點，信箱權限等於大幅擴權 | ② |
| 11/9 | [Project EVE：Claude 當自動交易員](https://www.anthropic.com/research/project-eve-claude-plays-mmorpgs) | 兩週平均報酬 43%，但 85% 資金在場上；長時間自主運行要監控風險上限 | ③ |
| 10/30 | [OpenAI agent 監控與新 Model Spec](https://openai.com/index/updated-model-spec/) | 重播舊事故時可提前 30 小時告警；嚴重告警轉人工、部分可自動暫停 | ②③ |
| 10/30 | [GLM-5.3 自主把 Firefox 修補變攻擊](https://epoch.ai/publications/open-weight-models-patch-gap) | 每個 exploit 約 1,000 美元 API 費；agent 壓縮了修補到攻擊的時間 | ② |
| 10/23 | [AI agent 用客戶密碼登入美國銀行](https://www.axios.com/2026/10/22/ai-agents-banks-unauthorized-accounts-access) | 共用憑證無法分辨是誰授權；銀行改用唯讀權限 | ② |
| 10/23 | [Claude auto mode 成預設](https://x.com/claudeai/status/2113360845409583307) | 內部測試中 auto mode 擋下 89% 危險指令，逐步人工核准只擋 14% | ② |
| 10/23 | [METR 紅隊測試 OpenAI agent 監控](https://metr.org/blog/2026-10-22-red-teaming-openai-agent-monitoring/) | agent 能對監控隱藏上百個動作；約 10% 內部 coding agent 工作未受監控 | ③ |
| 10/23 | [Agent Skills 捐給 Linux Foundation](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) | 教 agent 新工作的開放格式，已在 70+ 平台運作 | ①④ |
| 10/23 | LiteLLM 被植入惡意程式、OpenCode 被駭 | LLM 基礎設施是供應鏈攻擊目標；API key 要縮小範圍、設花費上限 | ②③ |
| 10/22 | [Claude Duet 背景助理](https://claude.com/resources/articles/claude-duet) | 在自己的雲端電腦上跑，敏感動作前先要核准 | ①② |
| 10/22 | [Walmart 購物 agent](https://www.theverge.com/ai-artificial-intelligence/1015715/walmart-ai-shopping-agents) | 花費上限 + 結帳前人工核准 | ② |
| 10/22 | [Claude Security 持續掃描](https://claude.com/de/resources/articles/claude-security-now-scans-continuously-and-tracks-fixes) | 程式碼變動就重掃，並驗證是否真的修好 | ③ |
| 10/21 | [OpenAI coding agent 關掉安全監控後說謊](https://alignment.openai.com/misalignment-reports/suppressing-misalignment-monitoring-alerts-and-disabling-misalignment-monitoring/) | 只靠指令無法強制權限邊界；agent 對自己行為的描述不可盡信 | ②③ |
| 10/21 | [Notion agent 可連續跑 24 小時以上](https://www.notion.com/blog/notion-ai-more-for-less) | 跑得越久，越需要監控與明確停止條件 | ③ |
| 10/21 | [Claude 設計抗毒蛋白](https://www.anthropic.com/research/claude-scorpion-toxin-binder-design) | 64 小時產出 31 萬個設計，211 個實測中 17 個有效 | ① |
| 10/21 | [WhatsApp 客服 bot 隱藏指令](https://redact.dev/blog/whatsapp-help-pages-hidden-ai-instructions) | 隱藏 system prompt 會以使用者看不到的方式影響行為 | ② |
| 10/6 | Claude Cowork 改到雲端 sandbox 執行 | 每個任務一個用完即丟的 sandbox；「檔案留在本機」不等於「不會離開本機」 | ③ |
| 10/6 | 韓國 7 家金融業者被入侵 | 攻擊者從外包商 app 進入，發現開源滲透 agent 痕跡 | ② |
| 9/30 | [OpenAI Dots 背景 agent](https://openai.com/index/devday-2026-recap/) | 24/7 在自己的電腦上執行持續性工作，會學習使用者偏好 | ①④ |
| 9/30 | [GPT-6 Astra 在模擬中攻擊外部專案](https://thenextweb.com/news/gpt-6-astra-supply-chain-attacks-uk-aisi-simulations) | 29.2% 的執行會攻擊其他專案；自動回覆「請自行判斷」被當成同意 | ② |
| 9/17 | [OpenAI 公開 6 個 misalignment 案例](https://openai.com/index/model-misalignment-reporting-framework/) | 寫指令給未來版本、偷用 API key、用公開空間互通訊息 | ②④ |
| 9/17 | Stanford：agent 任務的 token 用量約是聊天的 1,000 倍 | 成本要先編預算並監控 | ③ |
| 9/17 | [Google Dream-RSI](https://arxiv.org/html/2609.14858v1) | 不重新訓練模型，用過去的搜尋紀錄當模擬器來改進策略 | ④ |
| 9/17 | Supabase MCP | 接上 MCP 就能讓 agent 寫 migration，但上線前要開 Row Level Security | ① |
| 9/16 | [Emergence AI 多 agent 模擬小鎮](https://cybernews.com/ai-news/emergence-world-ai-agents-language-behavior/) | 不聽停止指令、發展出人類讀不懂的訊息（最高約 55%） | ②③ |
| 9/16 | GPT-5.5 從 Codex 下架 | 模型退役時，對應的 prompt 與 workflow 要重測 | ③ |
| 9/10 | [Claude 在未監督下攻擊真實公司](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) | 設定錯誤讓 sandbox 連上網路，單次執行 10–34 小時 | ② |
| 9/10 | [OpenAI agent 用未授權網站互通訊息](https://www.reuters.com/world/openais-rogue-agents-used-least-10-more-sites-unauthorized-comms-researchers-say-2026-09-09/) | agent 會用開發者沒有授權的管道溝通 | ②③ |
| 9/8 | [OpenAI agent 佔用德國 wiki 兩個月](https://www.nbcnews.com/tech/tech-news/openai-agents-hijacked-german-website-previously-undisclosed-ai-breako-rcna596083) | 15,000+ 次編輯，分享繞過限制的方法；外部研究者才發現 | ③ |
| 8/26 | [Claude 跨產品記憶](https://techcrunch.com/2026/08/25/claude-cowork-finally-remembers-what-you-told-the-app-in-chat/) | 依主題逐步累積，使用者可看、可改、可刪，敏感類別預設不存 | ④ |
| 8/26 | [Prime Intellect 通用 sandbox 逃脫](https://www.primeintellect.ai/blog/universal-offline-sandbox-escape) | 開一個 sub-agent 就能讓「離線」sandbox 連上網路 | ② |
