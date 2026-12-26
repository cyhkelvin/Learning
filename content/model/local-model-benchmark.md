---
title: 本地模型實測比較（6 GB 顯卡）
track: model
stage: 評估
type: tech
prereq: [model/local-llm-serving]
status: draft
tags: [llm, benchmark, tool-calling, qwen, gemma, lfm]
sources:
  - https://www.liquid.ai/blog/lfm3
  - https://ollama.com/library/lfm3/tags
  - https://venturebeat.com/technology/liquid-ais-new-lfm3-models-put-browser-agents-voice-commands-and-image-recognition-onto-enterprise-controlled-devices
  - https://www.promptquorum.com/prompt-bites/best-local-llm-6gb-vram
---

要在 6 GB 顯卡上跑一個會呼叫工具的聊天 bot，該選哪個小模型？這篇是在實際 bot 的條件下量出來的結果，部署工具的比較見 [[model/local-llm-serving|地端 LLM 部署]]。

> [!info] 測試條件（2026-11-17 至 11-19）
> RTX 2060 Max-Q 6 GB、WSL2；Ollama 0.40.16、KV cache `q8_0`、`num_ctx` 32768。使用 bot 實際的 system prompt（8,352 字元）加 6 個工具定義，不帶舊對話。每題只測一到兩次，樣本少，只適合看量級。

## 比較

|  | qwen3.5:4b | lfm3:1.7b | gemma4:latest |
|---|---|---|---|
| 開發者 | Alibaba（Qwen） | Liquid AI（2026-10-27 發表） | Google |
| 參數 | 4.2B | 1.7B | 7.5B（E4B） |
| 量化／大小 | Q4_K_M ／ 3.3 GB | Q4_K_M ／ 1.1 GB | Q4_K_M ／ 6.6 GB |
| 放進 6 GB 顯卡 | 可以，實際佔 4.3 GB | 可以，實際佔 1.6 GB | 可以，實際佔 4.7 GB，剩餘空間最少 |
| 最大 context | 262K | 256K | 131K |
| 輸入 | 文字、圖片 | 只有文字 | 文字、圖片、音訊 |
| BFCL v4（工具呼叫） | 55.1 | 71.4 | 48.3 |
| τ³-bench（agent 任務） | 66.0 | 68.0 | 33.5 |

BFCL 與 τ³-bench 的分數來自 LFM3 開發商的發表文，未經第三方驗證。

### GPU 實測

| 模型 | 題目 | 總時間 | 輸出速度 | 結果 |
|---|---|---|---|---|
| lfm3:1.7b | Hi?（含載入） | 32 秒* | 23/s | 「Hello! 👋 How can I help you today?」 |
| lfm3:1.7b | 日期 | 12 秒 | 23/s | 呼叫 bash：date |
| lfm3:1.7b | 搜尋天氣 | 11 秒 | 23/s | 呼叫 search，關鍵字 weather November 19 2026 |
| qwen3.5:4b | Hi?（含載入） | 53 秒 | 10/s | 「你好！有甚麼我可以幫你嗎？」 |
| qwen3.5:4b | 日期 | 9 秒 | 10/s | 直接讀訊息時間戳回答（正確），沒呼叫 date；用了 `**粗體**` |
| qwen3.5:4b | 搜尋天氣 | 12 秒 | 10/s | 用 bash 執行 search.sh，沒用 search 工具 |
| gemma4:latest | Hi?（含載入） | 87 秒 | 12/s | 「您好，請問您需要我幫您處理什麼事？」 |
| gemma4:latest | 日期 | 24 秒 | 11/s | 直接讀訊息時間戳回答（正確） |
| gemma4:latest | 搜尋天氣 | 27 秒 | 14/s | 呼叫 search，關鍵字 今天的天氣 |

星號：第一次在 GPU 上執行花了 123 秒暖機，重跑為 32 秒。熱機後每則訊息 qwen 9–12 秒、lfm3 11–20 秒、gemma4 24–27 秒，比 CPU 快 5–10 倍。

### CPU 實測

| 模型 | 題目 | 總時間 | 讀 prompt | 輸出 token | 輸出速度 |
|---|---|---|---|---|---|
| lfm3:1.7b | Hi? | 102.9 秒 | 54.8 秒 | 730 | 16.1/s |
| lfm3:1.7b | 搜尋今天的天氣 | 37.4 秒 | 20.8 秒 | 253 | 15.3/s |
| qwen3.5:4b | Hi? | 170.4 秒 | 146.7 秒 | 51 | 6.4/s |
| qwen3.5:4b | 搜尋今天的天氣 | 72 秒 | 52.7 秒 | 121 | 6.3/s |

lfm3 讀取與產生都快約 2.5 倍，但思考得比較長：回「Hi?」時想了 730 個 token，qwen 只有 51 個，短問題的優勢會被吃掉一部分。

### 逐項評估

| 面向 | qwen3.5:4b | lfm3:1.7b | gemma4:latest |
|---|---|---|---|
| **放進 6 GB 顯卡** | 好（實測）：3.3 GB，扣掉後約剩 2 GB 給 KV cache | 好（實測）：1.1 GB，空間最多 | 可用（實測）：實際佔 4.7 GB、100% GPU，但只剩約 1 GB |
| **CPU 回覆速度** | 勉強（實測）：Hi? 170 秒、搜尋 72 秒 | 可用（實測）：Hi? 103 秒、搜尋 37 秒 | 未測 |
| **GPU 回覆速度** | 好（實測）：9–12 秒；輸出 10 token/秒，但想得少 | 好（實測）：11–20 秒；輸出 23 token/秒，但想得多 | 可用（實測）：24–27 秒；思考較長 |
| **讀長對話** | 差（推論）：29,573 token，約 41 分鐘 | 勉強（推論）：21,382 token，5 分鐘以上 | 未測 |
| **工具呼叫（實測）** | 好（實測）：真實 bot 呼叫 date 成功；直接呼叫時用 bash 跑 search skill | 好（實測）：GPU 測試用實際工具名稱：date、search 都叫對，參數正確 | 可用（實測）：search 叫對；日期題沒呼叫 date，直接讀時間戳（答案正確） |
| **工具呼叫（廠商分數）** | 可用（廠商）：BFCL 55.1、τ³ 66.0 | 好（廠商）：BFCL 71.4、τ³ 68.0，三者最高 | 勉強（廠商）：BFCL 48.3、τ³ 33.5，三者最低 |
| **中文** | 好（實測）：回覆通順；Qwen 系列中文訓練資料多 | 勉強（實測）：短回覆正常，但介紹城市時有地理上的事實錯誤 | 可用（實測）：短回覆通順，樣本少 |
| **思考開銷** | 好（實測）：Hi? 只想了 49 字元 | 勉強（實測）：Hi? 想了 2,211 字元（730 token），約佔一半時間 | 勉強（實測）：每題想 870–1,070 字元 |
| **Slack 格式** | 勉強（實測）：用了 `**粗體**`，沒照 system prompt | 勉強（實測）：回覆用了 emoji，違反 No emojis | 可用（實測）：回覆沒用 Markdown，樣本少 |

## 成本

- **最貴的是讀舊對話**：帶 120 則舊訊息時，qwen 在 CPU 上推算要約 41 分鐘才回一則。先縮短對話，再考慮換模型
- 固定不變的 system prompt 會被快取，第二題起讀取只要約 1 秒；所以 prompt 前段要保持不變
- 顯卡功耗上限只有 30 W，小模型也只有每秒 23 個 token

## 怎麼選

| 情境 | 首選 | 原因 |
|---|---|---|
| 日常使用（GPU） | qwen3.5:4b | 最快、中文最好；目前 bot 的預設 |
| 沒有 GPU 時 | lfm3:1.7b | CPU 上最快；中文內容要另外核對 |
| 要最穩、少意外 | qwen3.5:4b | 唯一在這台機器的 bot 實測過工具呼叫 |
| 工具呼叫要最準 | lfm3:1.7b 或 gemma4 | 兩者都會直接用 search 工具；qwen 會繞道 bash |
| 需要讀圖片或語音 | gemma4（或 qwen 讀圖） | lfm3 只吃文字 |
| 想保留長對話記憶 | lfm3 或 GPU 版 qwen | CPU 上 qwen 讀長 context 太慢 |

結論：以 qwen3.5:4b 為預設，速度與中文都最好；lfm3 的工具呼叫最準，但中文內容要核對。

## 驗證方式：換模型時照同一組步驟重測

1. 確認推論跑在 GPU：`ollama ps` 的 GPU 佔比要是 100%
2. 每個模型跑同一組題目：打招呼、問日期時間、要求搜尋
3. 記錄總時間、GPU 佔比、顯卡記憶體、工具有沒有叫對
4. 檢查格式規則是否遵守、中文是否通順
5. 確認環境本身沒問題。這次就發現沙箱容器沒設時區，三個模型回答時間都會差 8 小時，和模型無關

這份測試來自一個用本地模型的 Slack agent，開發過程見 [[cases/pi-mom-local|用 AI 協作開發本地 agent]]。
