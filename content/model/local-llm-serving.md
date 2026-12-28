---
title: "本地 LLM 部署: Ollama、LM Studio、llama.cpp"
track: model
stage: 部署
type: tech
prereq: [foundations/shell/bash]
status: draft
tags: [llm, ollama, lm-studio, llama-cpp, gguf]
sources:
  - https://lmstudio.ai/blog/0.4.0
  - https://lmstudio.ai/changelog/lmstudio-v0.4.26
  - https://releases.sh/ollama/ollama.md
  - https://aiweekly.co/alerts/ollama-drops-custom-ggml-fork-for-llamacpp
  - https://glukhov.org/llm-hosting/comparisons/llama-cpp-vs-ollama/
  - https://docs.liquid.ai/deployment/on-device/llama-cpp/function-calling
  - https://mintlify.com/ggml-org/llama.cpp/advanced/function-calling
---

三者在個人電腦上都跑 GGUF 量化模型，推論核心都來自 llama.cpp／ggml 生態，差別主要在**包裝方式**：Ollama 是可用指令拉取模型的服務，LM Studio 是桌面工作站，llama.cpp 是引擎本體。同一個模型檔的生成品質基本一樣，要選的是管理方式、調校深度與整合介面。

> [!info] 時間
> 整理於 2026-11，版本以 2026 年 10 月的公開資料為準。實際跑模型的數據見 [[model/local-model-benchmark|本地模型實測]]。

## 比較

| 項目 | Ollama | LM Studio | llama.cpp（llama-server） |
| --- | --- | --- | --- |
| 開發者 | Ollama（公司） | Element Labs | ggml-org 社群（ggml.ai 團隊 2026/02 加入 Hugging Face） |
| 授權 | MIT，開源 | 閉源，個人和工作使用皆免費 | MIT，開源 |
| 近期版本 | v0.40.x（2026/10） | 0.4.26（2026/10/13） | 持續滾動發佈（build 編號） |
| 形式 | 背景服務＋CLI＋桌面 App | GUI 桌面 App＋`lms` CLI＋headless 的 llmster | 單一執行檔：CLI、`llama-server`、內建 Web UI |
| 推論引擎 | llama.cpp（v0.30 起直接依賴）；Mac 另有 MLX | llama.cpp＋Apple MLX | 本身就是引擎 |
| 預設 API 埠 | `11434` | `1234` | `8080` |
| 定位 | 「模型版的套件管理器」 | 「本機 AI 工作站」 | 「引擎與工具箱」 |
| 招牌特色 | `ollama run` 一行執行、模型 registry、`ollama launch` 一鍵接 coding 工具 | App 內搜尋 HF 模型、GPU offload 滑桿、LM Link 遠端連線 | 最早支援新模型和新量化、每個參數都能調、router 模式支援多模型 |
| 從哪裡讀起 | docs.ollama.com、Modelfile 說明 | lmstudio.ai/docs、changelog | repo 的 `tools/server/README.md`、`docs/function-calling.md` |

三者共用同一套推論核心，所以同一個 GGUF 模型的生成品質基本一樣，要選的是「管理方式、調校深度、整合介面」。

### 三者的關係

| 關係 | 說明 |
| --- | --- |
| llama.cpp → Ollama | Ollama 一開始包 llama.cpp，2025 年改用自己在 ggml 上寫的引擎跑新模型；據報導 v0.30（2026/05）又改回直接依賴 llama.cpp，以縮短新模型支援的延遲。 |
| llama.cpp → LM Studio | LM Studio 把 llama.cpp 當成可以獨立更新的 runtime，在 Mac 上另外提供 MLX 引擎。 |
| 模型檔互通 | 都用 GGUF。Ollama 可以用 Modelfile 的 `FROM /path/model.gguf` 匯入現有的檔案；LM Studio 和 llama.cpp 都能直接讀 GGUF。 |

註：Ollama 引擎的變動來自第三方報導，以官方 release notes 為準。

### 設計取向

<div class="cards">

- **服務化包裝**
  - **代表** Ollama
  - **能力放在哪** registry＋背景 daemon＋自動排程，參數藏在 Modelfile 和環境變數
  - **換來什麼** 一行指令就能用，API 穩定，容易接程式
  - **代價** 細部參數不好調；新模型和新功能要等它更新
- **桌面工作站**
  - **代表** LM Studio
  - **能力放在哪** GUI 把載入參數做成表單，內建聊天、RAG、模型搜尋
  - **換來什麼** 試模型、比較回答最快，調參數看得到
  - **代價** 閉源；伺服器化和自動化比較弱（雖然有 llmster）
- **引擎工具箱**
  - **代表** llama.cpp
  - **能力放在哪** 所有功能都是 CLI 參數，核心最先拿到新功能
  - **換來什麼** 控制最細，新模型最快支援，overhead 最低
  - **代價** 要自己管模型檔、參數、程序；tool calling 要記得加 `--jinja`

</div>

### Agent 與 tool calling

| 面向 | Ollama | LM Studio | llama.cpp | 設計建議 |
| --- | --- | --- | --- | --- |
| OpenAI 相容 | `/v1/chat/completions` 等 | OpenAI 相容端點 | chat/completions、completions、embeddings、models、Responses | agent 程式統一用 OpenAI SDK，只換 `base_url` |
| Anthropic 相容 | 有（2026/01 起，可接 Claude Code） | 有（2026/01 起） | 有 Anthropic 相容端點 | 要測 Claude Code 這類工具接本地模型，三者都行 |
| tool calling 開啟方式 | 預設支援，依模型模板 | API 支援 tool calling | 啟動時必須加 `--jinja` | llama.cpp 忘了 `--jinja` 是最常見的坑 |
| 模板問題處理 | 改 Modelfile 的 TEMPLATE | GUI 可改 prompt template | `--chat-template-file` 覆寫 | 模型不呼叫工具時，先檢查 chat template |
| 結構化輸出 | `format` 參數（JSON schema） | structured output（JSON schema） | json\_schema 或 GBNF grammar | 小模型容易輸出格式錯，用 schema 或 grammar 約束 |
| 穩定度訊號 | 2026 年多數版本都有 tool-calling 修正 | — | 2026 年仍有 tool call 解析 500 錯誤的 issue | 測 agent 時固定版本，換版本要重測 |

三者都能當 agent 後端。要快速串接選 Ollama；想對照不同 chat template 對工具呼叫的影響，llama.cpp 最好控制。

接到 agent 的框架選擇見 [[agent/harness-comparison|Agent 框架比較]]。

### 模型管理

| 面向 | Ollama | LM Studio | llama.cpp | 設計建議 |
| --- | --- | --- | --- | --- |
| 下載 | `ollama pull qwen3:4b`，也能拉 HF 上的 GGUF | App 內搜尋 HF，或 `lms get` | `llama-server -hf 使用者/repo:Q4_K_M` | 要比較同一模型的不同量化，HF 路線較方便 |
| 多模型切換 | 依請求的 model 自動載入／卸載（keep\_alive） | JIT 載入＋閒置自動卸載 | router 模式：不指定模型就啟動，依請求載入，LRU 淘汰 | 測多個小模型時，避免同時常駐超出 VRAM |
| 參數保存 | Modelfile → `ollama create` 建新模型 | 每個模型的預設載入設定 | INI preset 或啟動腳本 | 把實驗參數存成檔案，結果才能重現 |

### 效能調校參數

| 參數 | Ollama | LM Studio | llama.cpp | 用途 |
| --- | --- | --- | --- | --- |
| GPU offload 層數 | 自動估算（`num_gpu`） | 滑桿 | `-ngl` | VRAM 不夠時把部分層放 CPU |
| Context 長度 | `num_ctx` / `OLLAMA_CONTEXT_LENGTH` | 載入設定 | `-c` | 直接影響 KV cache 大小 |
| Flash Attention | `OLLAMA_FLASH_ATTENTION=1` | 載入設定勾選 | `-fa on` | 省記憶體、長 context 加速 |
| KV cache 量化 | `OLLAMA_KV_CACHE_TYPE=q8_0`（全域） | 載入設定（K／V 可分開） | `--cache-type-k / -v` | KV cache 記憶體約減半 |
| 投機解碼 | 部分模型支援 | 有，含 MTP（0.4.14 起） | draft model、MTP 等多種模式 | 加快生成速度 |

要在小 VRAM 上擠出更大的模型或更長的 context，llama.cpp 和 LM Studio 能分開控制的項目比較多；Ollama 有些設定只能全域設定。

## 成本: VRAM 估算

以 6 GB 顯示卡為例，數字為估算，依模型架構而不同，另外要預留 0.3–0.5 GB：

| 模型大小 | Q4_K_M 權重約 | 8K context 的 KV cache（fp16）約 | 結論 |
|---|---|---|---|
| 1–2B | 1–1.5 GB | < 0.5 GB | 很寬裕，可以開長 context |
| 3–4B | 2–2.6 GB | 0.5–1.2 GB | 全部放 GPU，最適合 |
| 7–8B | 4.5–5 GB | 約 1.1 GB | 勉強：縮短 context、量化 KV cache，或部分層放 CPU |
| 12B 以上 | > 7 GB | — | 要大量放到 CPU，明顯變慢 |

- 筆電有雙顯卡時，確認程式跑在獨立顯卡上；插電並使用高效能模式，否則會降頻
- 舊驅動可能讓模型悄悄改用 CPU，用 `ollama ps` 檢查 GPU 佔比

## 怎麼選

<div class="cards">

- **第一次在筆電跑 LLM**
  - **首選** LM Studio
  - **原因** 全程 GUI，看得到 VRAM 用量和速度
- **寫程式串 agent、跑自動化測試**
  - **首選** Ollama
  - **原因** 背景服務常駐、API 穩定、範例最多
- **剛發佈的新模型、新量化格式**
  - **首選** llama.cpp
  - **原因** 新架構最先在這裡支援
- **VRAM 很緊，要細調**
  - **首選** llama.cpp
  - **原因** offload、KV cache、batch 都能個別控制
- **用手機遠端連到電腦上的模型**
  - **首選** LM Studio
  - **原因** LM Link＋Locally App
- **接 Claude Code、Codex 等 coding 工具**
  - **首選** Ollama
  - **原因** `ollama launch` 自動設定

</div>

用問題反推：

| 問題 | 如果是… | 傾向 |
| --- | --- | --- |
| 我需要 GUI 嗎？ | 是 | LM Studio |
| 要開源、能稽核嗎？ | 是 | Ollama 或 llama.cpp |
| 會常換模型、常比較量化版本嗎？ | 是 | LM Studio 或 llama.cpp |
| 要長時間當背景服務嗎？ | 是 | Ollama |
| 願意記 CLI 參數嗎？ | 否 | Ollama 或 LM Studio |

多人同時使用時改用 vLLM 這類伺服器框架，把多個請求合成一批推論，見 [[model/inference-servers|推論伺服器比較]]。

## 起手指令

```bash
# Ollama，端點 http://localhost:11434/v1
ollama pull qwen3:4b && ollama run qwen3:4b

# LM Studio，端點 http://localhost:1234/v1
lms get qwen3-4b && lms load qwen3-4b --gpu max --context-length 8192 && lms server start

# llama.cpp，端點 http://localhost:8080/v1
llama-server -hf ggml-org/Qwen3-8B-GGUF:Q4_K_M --jinja -ngl 99 -c 4096 -fa on \
  --cache-type-k q8_0 --cache-type-v q8_0
```

模型名稱為範例，挑選時以實際提供的版本為準。

## 驗證方式

| 類別 | 要回答的問題 | 常見做法 | 對應層 |
| --- | --- | --- | --- |
| 硬體 | VRAM 夠放模型＋KV cache 嗎？ | 先算模型大小＋context，見上方 VRAM 估算 | 資源管理 |
| 驅動 | GPU 驅動夠新嗎？ | 更新到最新的 NVIDIA 驅動 | 安裝與平台 |
| 可重現 | 參數和版本有記下來嗎？ | Modelfile、preset、固定工具版本 | 模型管理 |
| Agent | tool calling 有開嗎？ | 見「Agent 與 tool calling」 | Agent |
| 安全 | API 只聽 localhost 嗎？ | 不要把埠開到外網；llama-server 可設 `--api-key` | 部署與維運 |
