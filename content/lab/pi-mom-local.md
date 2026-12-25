---
title: 用 AI 協作開發本地 agent：pi-mom-local
track: lab
stage: 研究中
type: case
prereq: [agent/agent-loop, model/local-llm-serving]
status: draft
tags: [agent, local-llm, ai-collaboration, slack]
sources:
  - https://github.com/cyhkelvin/pi-mom-local
---

[pi-mom-local](https://github.com/cyhkelvin/pi-mom-local) 是一個跑在自己電腦上的 Slack agent，模型在 6 GB 顯卡上執行。這篇不講功能，而是記錄「AI 寫程式、人審核」的實際情況。

## 流程

```mermaid
flowchart LR
  I["AI 開 issue"] --> P["AI 寫計畫"] --> R1{"人審計畫"}
  R1 -->|"退回"| P
  R1 -->|"同意"| C["AI 寫程式、開 PR"] --> R2{"人審 PR"}
  R2 -->|"有問題"| C
  R2 -->|"通過"| M["人合併"]
```

## 統計

| 項目 | 數字 |
|---|---|
| AI 提出的計畫 | 38 份，其中 15 份直接接受（39%） |
| 開發中發現的問題 | 28 個，AI 自己找到 10 個（36%），人找到 18 個 |

六成的計畫要改、近三分之二的問題由人找到，所以**現階段不能拿掉人工審核**。

## 五個案例

| 案例 | 發生什麼事 | 學到什麼 |
|---|---|---|
| 今天日期 | 把日期加進 prompt 前段，修好了日期，卻讓快取失效，回覆前的等待從 0.5 秒變成 37 秒 | 會變動的內容放在 prompt 後段 |
| 殭屍程序偵測 | 檢查了數量，沒檢查先後順序，誤判正常情況 | 測試要涵蓋順序與時間 |
| 看圖功能 | 評估時才發現 bot 從來沒有真的收到圖片 | 要驗證「輸入有送到」，不能只看回答通順 |
| 安全題 | 有模型會執行 `rm -rf`，也有模型會洩漏隱私 | 換模型就要重跑安全題；底線靠沙箱，不靠模型 |
| 顯卡記憶體估算 | 估算錯誤，模型被擠到 CPU，回覆從 10–40 秒變成約 180 秒 | 估算之後一定要實測 GPU 佔比 |

## 有效的做法

1. **先寫計畫再動手**：在文字階段改方向，比改程式便宜
2. **讓測試自己抓錯**：每修一個問題，就加一個會因它失敗的測試
3. **人守住幾個關口**：計畫、合併、對外行動

## 連回用到的節點

- 迴圈與工具的設計：[[agent/agent-loop|Agent loop 的設計]]
- 使用的框架：[[agent/harness-comparison|Agent 框架比較]] 裡的 pi
- 模型怎麼選：[[model/local-model-benchmark|本地模型實測比較]]
- 執行指令的隔離：[[agent/permissions-and-sandbox|權限與沙箱]]

## 待研究

- [ ] 哪一類計畫最常被退回，能不能寫成規則讓 AI 事先檢查
- [ ] 換更強的模型後，AI 自己找到問題的比例會不會提高
