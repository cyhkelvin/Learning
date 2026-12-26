---
title: 推論伺服器比較：vLLM、SGLang 與桌面工具
track: model
stage: 部署
type: tech
prereq: [model/llm-inference, model/local-llm-serving]
status: draft
tags: [llm, vllm, sglang, serving, throughput]
sources:
  - https://docs.vllm.ai/
  - https://docs.sglang.io/
  - https://github.com/vllm-project/vllm/releases
  - https://developers.redhat.com/articles/2026/10/14/vllm-vs-sglang-choosing-the-right-inference-engine-for-your-workload
---

一個人用，Ollama 或 llama.cpp 就夠；很多人同時用，才需要 vLLM 或 SGLang。這兩者在一般負載下速度接近，先選功能與硬體支援符合的，再用自己的流量測。

> [!info] 時間與條件
> 整理於 2026-12，當時查到的最新 vLLM 是 v0.33.0（2026-11）。兩個專案更新都很快，數字與支援清單請以官方文件為準。

## 比較

| | vLLM | SGLang | Ollama／llama.cpp |
|---|---|---|---|
| 定位 | 通用的 GPU 推論伺服器 | 通用的 GPU 推論伺服器，強項是共用開頭 | 個人電腦 |
| 代表技術 | PagedAttention：KV cache 分頁，減少浪費 | RadixAttention：用樹狀結構找出共用的開頭 | 量化、CPU 與 GPU 混合執行 |
| 多人同時使用 | continuous batching | continuous batching | 可以，但不是主要目標 |
| 硬體 | NVIDIA、AMD、CPU；TPU、Gaudi、昇騰、Apple 等靠外掛 | NVIDIA、AMD、Intel Xeon、TPU、昇騰等 | 幾乎所有個人電腦 |
| API | 相容 OpenAI、Anthropic Messages | 相容 OpenAI | 相容 OpenAI |
| 模型格式 | Hugging Face 權重、FP8、AWQ、GPTQ | Hugging Face 權重與常見量化格式 | GGUF |

兩者都支援 prefix caching。名詞的意思見 [[model/llm-inference|LLM 推論原理]]。

### 公開測試

單張 H100、Llama 3.1 8B、預設參數。數字是 95% 的請求在 1 秒內看到第一個字的前提下，每秒能處理的請求數：

| 輸入／輸出 token | 類似的用途 | vLLM | SGLang |
|---|---|---|---|
| 1024 / 128 | RAG、摘要 | 17.08 | 16.88 |
| 128 / 1024 | 寫程式 | 5.34 | 6.50 |
| 2048 / 2048 | 長對話 | 1.23 | 1.25 |

這組測試（Modal 測，Red Hat 引用）的輸入是隨機的小說段落，幾乎沒有共用開頭，所以**測不出** prefix caching 的效果；文章也沒有寫出軟體版本。

## 成本

- **硬體**：以常駐 GPU 計費，沒有人用也要付錢；流量不穩定時，按量計費的 API 常常更便宜
- **記憶體**：兩者啟動時會先占住大部分顯示記憶體來放 KV cache，同一張卡不容易再跑別的程式
- **維護**：更新頻繁，常有不相容的變動。版本要固定，升級前重測

用使用率估算是否划算：`每小時 GPU 費用 ÷ 每小時實際產生的 token` 和 API 單價相比，要用**平均**流量算，不要用尖峰。

## 怎麼選

| 情境 | 選 | 原因 |
|---|---|---|
| 自己用、開發測試 | [[model/local-llm-serving\|Ollama 等桌面工具]] | 安裝簡單，吃得下小顯示卡 |
| 團隊共用、一般聊天或 RAG | vLLM | 模型與硬體支援最廣，資料最多 |
| Agent、多輪對話，開頭大量重複 | SGLang 與 vLLM 都測 | RadixAttention 為此設計，但 vLLM 也有 prefix caching |
| 要用剛發表的模型 | 看哪個先支援 | 查模型頁面寫的啟動指令 |
| 流量少或不固定 | 雲端 API | 不必養 GPU |

## 起手指令

```bash
# vLLM，端點 http://localhost:8000/v1
vllm serve Qwen/Qwen3-8B --max-model-len 8192 --gpu-memory-utilization 0.9

# SGLang，端點 http://localhost:30000/v1
python -m sglang.launch_server --model-path Qwen/Qwen3-8B --context-length 8192
```

指令未在本機測試。記憶體不足時，先縮短最大 context，再換量化版，見 [[model/quantization|量化]]。容器的跑法見 [[infra/docker|Docker 映像與指令]]。

## 驗證方式

1. 用**自己的** prompt 長度與重複程度測，不要用隨機文字
2. 從 1 人逐步加到預期人數，記錄 TTFT、TPOT 與每秒請求數
3. 設定可接受的延遲，找出在這個延遲內的最大人數
4. 跑一次[[model/llm-eval|評估題目]]，確認換伺服器或量化後，答案品質沒有變差
