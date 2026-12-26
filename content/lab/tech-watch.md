---
title: 技術觀察清單
track: lab
stage: 研究中
type: concept
prereq: [agent/roadmap]
status: draft
tags: [tech-radar, mcp, a2a, observability, inference]
sources:
  - https://modelcontextprotocol.io/specification/2026-07-28/changelog
  - https://claude.com/ja/blog/bringing-mcp-2026-07-28-to-claude
  - https://aaif.io/blog/a2a-joins-aaif
  - https://opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html
  - https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-agent-spans/
  - https://www.thoughtworks.com/en-us/radar/techniques
  - https://pypi.org/project/vllm/
  - https://pypi.org/project/sglang/
---

看到新技術時先記在這裡，條件成熟才寫成筆記、加進架構圖。判定規則見 [定期更新機制](https://github.com/cyhkelvin/Learning/blob/main/docs/UPDATE.md)。

> [!info] 上次檢查
> 2026-12-26（第一次，作為之後比對的基準）。

## 可以寫成筆記

四個條件都通過：是新問題、有證據、站得住、接得上。

| 主題 | 要回答的問題 | 證據 | 放哪裡 |
|---|---|---|---|
| MCP | 工具怎麼用同一種介面接給不同 agent？ | 2026-07-28 版改成無狀態，拿掉連線初始化與 session；Roots、Sampling、Logging 列為棄用。Anthropic 宣布 Claude 產品會陸續支援 | [[agent/index\|Agent]]，接在 [[agent/agent-loop\|Agent loop]] 之後 |
| A2A | 不同廠商的 agent 怎麼互相委派工作？ | 2026-03 發布 1.0 穩定版，2026-08 加入 Agentic AI Foundation；Google 等多家廠商採用 | [[agent/index\|Agent]]，和 MCP 對照著寫 |

## 更新既有筆記就好

| 變化 | 更新哪一篇 |
|---|---|
| Agent 沙箱在 Technology Radar 第 35 期（2026-11）列為 Adopt | [[agent/permissions-and-sandbox\|權限與沙箱]] |
| 依風險分級的人工審核列為 Trial；流於形式的人工審核列為 Caution | [[agent/roadmap\|Agent 學習 Roadmap]] 的「控制」階段 |
| 小型語言模型列為 Trial | [[model/local-model-benchmark\|本地模型實測比較]] |

## 繼續觀察

| 主題 | 為什麼還不寫 | 什麼時候再判定 | 開始觀察 |
|---|---|---|---|
| OpenTelemetry GenAI 規範 | 規範搬到獨立的 repo，還沒確認穩定程度 | 官方標示為穩定，或 2027-04 | 2026-12 |
| vLLM 與 SGLang：多人同時使用時怎麼選 | 兩者持續發版（vLLM 0.36.0，2026-12-25；SGLang 1.0.1，2026-12-19），還缺獨立的效能比較。之後放 [[infra/index\|Infra]]，接在 [[model/local-llm-serving\|地端 LLM 部署]] 之後 | 找到不同單位的實測 | 2026-12 |
| 漸進揭露 context、用 subagent 管理 context | 分別列為 Adopt 與 Trial，但目前只有一個二級來源 | 找到官方文件與實測數據 | 2026-12 |
| 自我改進的 harness | 列為 Trial，做法還在變；和 [[agent/roadmap\|自我更新]] 階段重疊 | 有可重現的評估結果 | 2026-12 |
| 用程式呼叫工具（programmatic tool calling） | 列為 Assess，還在早期 | 2027-04 的季檢視 | 2026-12 |

Adopt、Trial、Assess、Caution 是 Technology Radar 的四個分級，依序是建議採用、可以試用、值得了解、要小心。

## 檢查紀錄

| 日期 | 看了什麼 | 結果 |
|---|---|---|
| 2026-12-26 | MCP 與 A2A 官方頁、OpenTelemetry 文件、Technology Radar 第 35 期的技術類、PyPI 版本。roadmap.sh 只讀到 AI Engineer 的 PDF 版，AI Agents 頁讀不到主題 | 2 個可寫、3 處待更新、5 個觀察中 |
