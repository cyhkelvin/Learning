---
title: 呼叫 LLM API：prompt、context 與成本
track: model
stage: 應用基礎
type: concept
prereq: [foundations/software-engineering]
status: draft
tags: [llm, api, prompt, context, prompt-caching, structured-output]
sources:
  - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
  - https://developers.openai.com/api/docs/guides/prompt-caching/index.html
  - https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
---

LLM API 本身**不記得上一次說過什麼**，每次請求都要把需要的內容整包送過去。寫好一個 LLM 功能，重點在決定送什麼、怎麼排、怎麼確認回來的格式。

```mermaid
flowchart LR
  T["工具定義"] --> S["System prompt<br/>角色、規則"] --> D["參考資料<br/>範例、文件"] --> H["對話紀錄"] --> Q["這次的問題"]
```

上圖是一次請求送出的內容，由左到右、從固定到變動。這個順序會影響費用，後面會說明。

## 情境

把模型接進程式後，常見的問題是：輸出格式不穩定、費用比預期高、偶爾逾時、對話一長就開始忘東忘西。

## 選項：怎麼寫 prompt

| 做法 | 適合 | 例子 |
|---|---|---|
| 直接說明任務與標準 | 先從這裡開始 | 「列出 3 點，每點 20 字以內，不確定就寫不知道」 |
| 給範例（few-shot） | 說不清楚的格式或語氣 | 附 3 組輸入與理想輸出，包含一個例外情況 |
| 附上資料，要求引用 | 答案要有依據 | 見 [[app_design/rag\|RAG 架構入門]] |
| 拆成多次呼叫 | 一次要做太多事 | 先分類，再依類別處理 |
| 開啟思考模式 | 多步推理、數學、規劃 | 提高 thinking／reasoning effort，代價是時間與費用 |

說明**為什麼**有這條規則，通常比只下禁令有效。使用者的輸入與外部文件要用標籤和指令分開，但標籤不是安全邊界，防護見 [[agent/permissions-and-sandbox|權限與沙箱]]。

## 選項：怎麼拿到固定格式

| 做法 | 保證什麼 | 注意 |
|---|---|---|
| 在 prompt 要求 JSON | 沒有保證 | 只適合試驗 |
| 結構化輸出（JSON schema） | 欄位與型別正確 | **內容**仍可能是錯的，數值與日期要另外檢查 |
| 工具呼叫 | 參數符合 schema（要開 strict） | 模型需要採取行動時用，見 [[agent/tool-calling\|Tool calling]] |

## 取捨：成本

費用＝輸入 token ＋ 輸出 token，輸出單價通常比輸入高好幾倍。對話每多一輪，前面的內容就再送一次。

**Prompt caching** 讓重複的開頭只付一小部分費用。整理於 2026-12：

| | Claude API | OpenAI API（GPT-5.6 以後） |
|---|---|---|
| 怎麼開 | 標記 `cache_control` | 預設開啟，也可自己標記 |
| 寫入 | 輸入價的 1.25 倍（5 分鐘）或 2 倍（1 小時） | 1.25 倍（30 分鐘）或 2.5 倍（12 小時） |
| 讀取 | 0.1 倍，較新的模型更低 | 0.1 倍，部分模型 0.05 倍 |
| 最短長度 | 512–4,096 token，依模型 | 1,024 token |

例如固定內容 10,000 token、有效時間內呼叫 20 次：不用快取是 200,000 token 的費用；用快取是 12,500 ＋ 19 × 1,000 ＝ 31,500，省約 84%。

快取比對的是**開頭完全相同**的部分，所以：

- 固定的放前面，時間、使用者名稱等會變的放最後
- 對話中途不要增減工具或改 system prompt，否則後面全部重算
- 看回應裡的 cache 用量欄位，確認真的有命中

## 上線前要處理的事

| 狀況 | 做法 |
|---|---|
| 429、5xx、逾時 | 指數退避重試，設定次數上限 |
| 輸出被截斷 | 檢查停止原因，不要只看有沒有內容 |
| 使用者等太久 | 用串流先顯示已產生的部分 |
| 不急的大量工作 | 用批次 API，通常有折扣 |
| 模型改版 | 固定模型版本；換版前重跑評估 |
| 金鑰 | 只放在伺服器端，設定花費上限 |

## 何時選

- **還在試**：直接用 API 加清楚的 prompt，先不要裝框架
- **輸出要給程式用**：一開始就用 JSON schema
- **回答不夠好**：先建題目量出問題在哪，見 [[model/llm-eval|LLM 評估]]，再決定改 prompt、加檢索或[[model/fine-tuning|微調]]
- **資料不能離開公司或要離線**：改跑本地模型，見 [[model/local-llm-serving|地端 LLM 部署]]；多數本地伺服器相容 OpenAI 格式，程式改動不大
