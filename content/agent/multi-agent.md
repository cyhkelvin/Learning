---
title: "多 agent: 什麼時候值得拆"
track: agent
stage: 架構
type: concept
prereq: [agent/agent-loop, agent/memory-and-context]
status: draft
tags: [agent, multi-agent, subagent, orchestration]
sources:
  - https://www.anthropic.com/engineering/multi-agent-research-system
  - https://docs.claude.com/en/docs/claude-code/sub-agents
---

拆成多個 agent 的主要好處是**各自有乾淨的 context**，以及可以同時進行。代價是 token 用量與協調的麻煩。先把一個 agent 做好，遇到明確的瓶頸再拆。

## 情境

- 要看的資料超過一個 context 放得下的量
- 有好幾個互不相關的方向可以同時查
- 寫的人和檢查的人需要分開，避免自己認可自己

## 選項: 常見的組合方式

```mermaid
flowchart LR
  subgraph S1["主管與工人"]
    direction LR
    L["主 agent"] --> W1["查 A"] & W2["查 B"] & W3["查 C"]
  end
  subgraph S2["生產線"]
    direction LR
    P1["整理"] --> P2["撰寫"] --> P3["檢查"]
  end
  subgraph S3["作者與評審"]
    direction LR
    G["產生"] --> E["評審"]
    E -.->|"退回修改"| G
  end
```

| 組合 | 適合 | 注意 |
|---|---|---|
| 主管與工人 | 研究、搜尋、大量檔案 | 子 agent 只回傳摘要，通常 1,000–2,000 token |
| 生產線 | 步驟固定的流程 | 前面的錯會一路傳下去；其實多半用一般程式就好 |
| 作者與評審 | 有清楚的標準可以檢查 | 評審用乾淨的 context，只看成品與標準；設定來回次數上限 |

## 取捨

| 選項 | 得到什麼 | 付出什麼 |
|---|---|---|
| 一個 agent | 前後一致、容易除錯 | 受限於一個 context，只能一步一步來 |
| 多個 agent | 能處理更多資料、可以同時進行 | 費用高，彼此不知道對方的決定 |

Anthropic 公開的研究系統數據（2025 年 6 月，內部評估）：

- 主管加工人的組合，比單一 agent 的成績高 90.2%
- 一般 agent 的 token 用量約是聊天的 4 倍，多 agent 約是 **15 倍**
- 在 BrowseComp 測驗中，光是 token 用量就解釋了約 80% 的成績差異

所以有一部分的進步，來自花了更多 token。比較時要給單一 agent 相同的預算，才看得出拆開有沒有用。

## 怎麼交代工作

子 agent 看不到主 agent 知道的事。只說「查一下半導體短缺」，結果就是各查各的、內容重複。每次委派要寫：

1. **目標**：要回答什麼問題，為什麼需要
2. **範圍**：查什麼、不查什麼，別人負責哪一塊
3. **工具與來源**：優先用哪些
4. **回傳格式**：幾點、多長、要不要附出處
5. **何時停**：最多幾步，找不到就回報找不到

## 會出事的地方

- **同時修改同一份檔案**：各自用獨立的工作目錄，或規定只有一個能寫
- **權限變大**：子 agent 的權限不能超過主 agent，要測能不能靠開子 agent 繞過限制，見 [[agent/permissions-and-sandbox|權限與沙箱]]
- **無限開下去**：限制數量、層數與總花費
- **看不出哪裡錯**：每個子 agent 的紀錄要能連回同一個任務，見 [[agent/observability|追蹤與成本]]

## 何時選

- **寫程式、寫一篇前後連貫的文章**：一個 agent 為主，各部分互相依賴
- **讀很多、結論很短**：主管與工人
- **需要客觀的檢查**：另開一個評審
- **只是角色名稱不同**（「你是產品經理」「你是工程師」）：不用拆，寫在同一個 prompt 裡
