---
title: "量化: 用較少的位元存模型"
track: model
stage: 部署
type: tech
prereq: [model/llm-inference]
status: draft
tags: [llm, quantization, gguf, awq, fp8, mlx]
sources:
  - https://arxiv.org/html/2601.14277v1
  - https://mintlify.com/ggml-org/llama.cpp/concepts/quantization
  - https://huggingface.co/docs/transformers/main/en/quantization/overview
---

量化把每個權重從 16 位元縮成 8 或 4 位元，模型檔變小、輸出變快，代價是準確度略降。個人電腦從 4 位元的 Q4_K_M 開始；降到 3 位元以下，要先用自己的題目測過。

> [!info] 時間與條件
> 整理於 2026-12。下表是 Llama 3.1 8B 的 GGUF 格式：速度由 llama.cpp 文件在 Apple M2 Ultra 上測得，分數是論文中五項測驗的平均。兩個來源的測試環境不同，只能分開看趨勢。

## 比較: 位元數

| 格式 | 大小（GiB） | 產生速度（token/s） | 測驗平均（越高越好） | Perplexity（越低越好） |
|---|---|---|---|---|
| F16 | 14.96 | 9 | 69.47 | 7.32 |
| Q8_0 | 7.95 | 51 | 69.41 | 7.33 |
| Q6_K | 6.14 | 59 | 69.23 | 7.35 |
| Q5_K_M | 5.33 | 67 | 69.36 | 7.40 |
| Q4_K_M | 4.58 | 72 | 69.15 | 7.56 |
| Q3_K_M | 3.74 | 72 | 68.07 | 7.96 |

- 4 位元以上和原版差距很小，論文認為部分差異可能只是雜訊
- 平均會蓋掉單項的退步：最小的 3 位元格式 Q3_K_S，數學題 GSM8K 從 77.63 掉到 68.31
- 從 Q4 再往下，速度幾乎沒有變快，只剩省空間的好處

輸出變快是因為 decode 受記憶體頻寬限制，檔案越小讀得越快，原理見 [[model/llm-inference|LLM 推論原理]]。

## 比較: 格式

| 格式 | 怎麼產生 | 主要在哪裡用 |
|---|---|---|
| GGUF（Q4_K_M 等） | 用 llama.cpp 轉檔 | Ollama、LM Studio、llama.cpp |
| AWQ、GPTQ | 用校正資料找出重要的權重，事先轉好 | GPU 伺服器，例如 vLLM |
| FP8 | 8 位元浮點數，誤差小 | 較新的資料中心 GPU |
| bitsandbytes | 載入時即時轉換，不必先轉檔 | 實驗、QLoRA 微調 |
| MLX | 用 `mlx-lm` 轉檔 | Apple Silicon |

KV cache 也能量化，和權重是分開的設定，見 [[model/local-llm-serving|本地 LLM 部署]]的效能調校參數。

## 成本

- **省下的**：Q4_K_M 約是 F16 的三成大小，8B 模型可以放進 6 GB 顯示卡，但留給 KV cache 的空間很少
- **付出的**：每換一個格式都要重測；伺服器格式與桌面格式不通用，要各準備一份

## 怎麼選

| 情境 | 選 | 原因 |
|---|---|---|
| 個人電腦、第一次試 | Q4_K_M | 大小、速度、品質最平衡 |
| 記憶體還有剩 | Q5_K_M 或 Q6_K | 用空間換回一點品質 |
| 放不下 Q4 | 先換小一號的模型 | 大模型壓到 2–3 位元，不一定比小模型的 Q4 好，兩者都測 |
| GPU 伺服器 | FP8，或 AWQ／GPTQ 的 4 位元 | 推論伺服器支援完整 |
| Mac | MLX 或 GGUF | 兩者都能用 GPU，選工具支援的那個 |

## 驗證方式

1. 同一組題目，分別用原版（或 Q8）與量化版各跑一次，做法見 [[model/llm-eval|LLM 評估]]
2. 特別測容易退步的項目：數學、長輸出、工具呼叫的 JSON 格式、中文
3. 確認整個模型都在 GPU 上，否則速度數字沒有意義
