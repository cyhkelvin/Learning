---
title: A2A 值得獨立成篇，4 處既有筆記可以更新
month: 2026 年 12 月
stats: 建議寫成筆記 1 | 建議更新筆記 4 | 繼續觀察 4
---

檢查日期 2026-12-26。這是第一次檢查，作為之後比對的基準，所以沒有「和上個月相比」。

## 需要你決定

在 issue 或對話回覆編號和處理方式就好：**納入**、**繼續觀察**，或**只留備份**。沒有回覆的留在 buffer。

| 編號 | 發現 | 建議 | 會改到哪裡 |
|---|---|---|---|
| A1 | A2A 在 2026-03 發布 1.0 穩定版，2026-08 加入 Agentic AI Foundation | 納入：另寫一篇，說明不同廠商的 agent 怎麼互相委派工作 | 新增 `agent/a2a`，接在 MCP 之後 |
| A2 | vLLM 已到 0.36.0（2026-12-25） | 納入：更新版本，並確認比較結論是否仍成立 | `model/inference-servers`（PR 25 的新筆記，寫的是 0.33.0） |
| A3 | Technology Radar 把 agent 沙箱列為 Adopt | 納入：補一個來源與採用程度 | `agent/permissions-and-sandbox` |
| A4 | 依風險分級的人工審核列為 Trial；流於形式的人工審核列為 Caution | 納入：補進「控制」階段 | `agent/roadmap` |
| A5 | 小型語言模型列為 Trial | 納入：補一個來源 | `model/local-model-benchmark` |

Adopt、Trial、Assess、Caution 是 Technology Radar 的四個分級，依序是建議採用、可以試用、值得了解、要小心。

## 為什麼建議寫 A2A

| 條件 | 結果 |
|---|---|
| 是新問題 | 現有筆記只有 MCP 篇的一列比較，沒有講怎麼委派工作 |
| 有證據 | Agentic AI Foundation 的公告，加上 Google 的說明 |
| 站得住 | 已有 1.0 穩定版 |
| 接得上 | 先修是 MCP，之後接多 agent |

## 已經在處理

MCP、記憶與 context 管理、vLLM 與 SGLang 這次也符合條件，已經寫在 [PR 25](https://github.com/cyhkelvin/Learning/pull/25)，不用另外決定。

## 繼續觀察

- **OpenTelemetry GenAI 規範**：搬到獨立的 repo，還沒確認穩定程度
- **漸進揭露 context、用 subagent 管理 context**：目前只有一個二級來源
- **自我改進的 harness**：做法還在變
- **用程式呼叫工具**：還在早期

再判定的時間寫在 `buffer/watchlist.md`。

## 這次查了哪些地方

| 來源 | 查到哪裡 | 結果 |
|---|---|---|
| [MCP changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) | 2026-07-28 版 | 讀到 |
| [A2A 加入 AAIF 的公告](https://aaif.io/blog/a2a-joins-aaif)、[Google 的一週年文章](https://opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html) | 2026-08、2026-04 | 讀到 |
| [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-agent-spans/) | 舊頁面 | 只讀到搬移公告，新位置讀不到 |
| [Technology Radar 第 35 期](https://www.thoughtworks.com/en-us/radar/techniques) | 2026-11，技術類 45 項 | 讀到；平台、工具、語言三類沒有查 |
| PyPI | vLLM、SGLang、smolagents、LangGraph、MCP、A2A 的套件版本 | 讀到 |
| roadmap.sh | AI Engineer 的 PDF 版 | 讀到；AI Agents 頁讀不到主題 |

沒有查：其他筆記 `sources` 欄列出的專案，以及超過 6 個月的技術比較（目前最舊的整理於 2026-11）。
