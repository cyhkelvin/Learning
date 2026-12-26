---
title: AI Engineer 學習地圖
---

這裡整理 AI Engineer 需要的知識。**roadmap** 安排學習順序，**知識圖譜**呈現概念之間的關係。

## 從哪裡開始

| 你想做的事 | 從這裡看 |
|---|---|
| 從頭學起 | [[foundations/index\|Foundations]] → [[data/index\|Data]] → [[model/index\|Model]] → [[agent/index\|Agent]] → [[app_design/index\|App design]] |
| 在自己的電腦跑語言模型 | [[model/local-llm-serving\|地端 LLM 部署]]、[[model/local-model-benchmark\|本地模型實測比較]] |
| 做一個能查資料的問答系統 | [[data/retrieval-index\|檢索索引]] → [[app_design/rag\|RAG 架構入門]] |
| 做 agent，或挑一個框架 | [[agent/agent-loop\|Agent loop 的設計]] → [[agent/harness-comparison\|Agent 框架比較]] |
| 把攝影機畫面放上網頁 | [[app_design/camera-web-monitoring\|攝影機畫面上網頁]] |
| 準備系統設計 | [[system_design/architecture-process\|架構設計的思考步驟]] → [[system_design/databases\|資料庫型態比較]] |

## 架構

```mermaid
flowchart TB
  F["Foundations<br/>先修：語言、統計、演算法"]
  SD["System design<br/>概念層：為什麼選"]
  subgraph T["技術主線：比較、成本、結果驗證"]
    direction LR
    D["Data"] --> M["Model"] --> A["Agent"] --> APP["App design"]
  end
  LAB["Lab<br/>研究中：結論未定"]
  INFRA["Infra / DevOps<br/>平台層：怎麼跑"]
  F --> T
  SD -.-> T
  T -.-> LAB
  T -.-> INFRA
```

主線由左到右依序學習。Lab 的題目主要來自 Agent 與 App design。

| 層 | 回答什麼問題 | 目前有的內容 |
|---|---|---|
| [[foundations/index\|Foundations]] | 開始前要會什麼？ | 程式語言、開發工具、統計、演算法、軟體工程 |
| [[system_design/index\|System design]] | 為什麼這樣選？ | 架構方法、資料庫、一致性、快取、佇列、串流協定 |
| [[data/index\|Data]] | 資料怎麼來、怎麼存？ | 資料集、影音格式、Spark 與湖倉、檢索索引 |
| [[model/index\|Model]] | 用哪個模型？效果如何？ | 語音、視覺、文字、影像生成、地端部署與評估 |
| [[agent/index\|Agent]] | 怎麼讓模型動手做事？ | 迴圈設計、框架比較、權限與沙箱、學習路線 |
| [[app_design/index\|App design]] | 怎麼依場景組合元件？ | RAG、攝影機畫面上網頁 |
| [[infra/index\|Infra]] | 怎麼跑起來？ | Linux、Docker、NVIDIA、媒體伺服器、Keycloak |
| [[lab/index\|Lab]] | 還在研究什麼？ | skill 選用、AI 協作開發、RAG 構想 |
| [[cases/index\|Cases]] | 實際怎麼用？ | quizkit |

外部工具與學習資源放在 [[resources/index|資源連結]]。

## 技能地圖

有筆記的技能會連到站內筆記，其他連到官方文件。

### 基礎

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 語言與工具 | [[foundations/python/concepts\|Python]]、[[foundations/sql\|SQL]]、[[foundations/shell/bash\|Linux / Bash]]、[[foundations/tools/git\|Git]]、[[infra/docker\|Docker]] | — | [TypeScript](https://www.typescriptlang.org/docs/) |
| 軟體工程 | [[foundations/algorithms\|資料結構與演算法]]、[[system_design/index\|系統設計]]、[[foundations/software-engineering\|API 設計]] | [FastAPI](https://fastapi.tiangolo.com/) | [資安基礎](https://owasp.org/www-project-top-ten/) |

### LLM 應用

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 呼叫模型 | [Prompt / Context](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview)、[LLM API](https://docs.claude.com/)、[Tool calling](https://platform.openai.com/docs/guides/function-calling) | — | — |
| 檢索 RAG | [[app_design/rag\|RAG pipeline]]、[[data/retrieval-index\|Chunking]]、[[data/retrieval-index\|Embedding]]、[[data/retrieval-index\|Hybrid search / BM25]]、[[app_design/rag\|Rerank]] | [[data/retrieval-index\|向量資料庫]] | — |
| 品質 | [LLM Eval](https://www.promptfoo.dev/docs/intro/)、[[agent/permissions-and-sandbox\|Prompt injection 防護]] | — | — |
| 框架與工作流 | — | [LangGraph / LangChain](https://langchain-ai.github.io/langgraph/)、[Agent SDK](https://docs.claude.com/en/docs/agent-sdk/overview) | [Dify](https://docs.dify.ai/)、[n8n](https://docs.n8n.io/) |

### Agent

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 使用 | [[agent/harness-comparison\|Claude Code / Codex]]、[[lab/skill-selection\|Agent Skills]]、[MCP](https://modelcontextprotocol.io/) | — | — |
| 架構 | [[agent/agent-loop\|Agent loop / Harness]]、記憶與 context 管理 | [Subagent / 多 agent](https://docs.claude.com/en/docs/claude-code/sub-agents) | [[agent/roadmap\|自我更新]] |
| 治理 | [[agent/permissions-and-sandbox\|Sandbox / 權限]]、[[agent/roadmap\|Trace / Observability]] | — | — |

### 推論與模型

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 推論服務 | [[model/local-llm-serving\|Ollama]]、[vLLM](https://docs.vllm.ai/) | [[model/local-llm-serving\|llama.cpp]]、[SGLang](https://docs.sglang.ai/) | — |
| 效能 | [[model/local-llm-serving\|KV cache]]、[[model/local-llm-serving\|量化]] | [[infra/nvidia\|邊緣推論（Jetson 等）]] | [MLX](https://ml-explore.github.io/mlx/) |
| 訓練與調整 | [模型訓練（聲學／CV）](https://github.com/espnet/espnet) | [LLM SFT / LoRA](https://huggingface.co/docs/peft/index) | — |

### 多模態

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 語音 | [[model/speech/traditional-asr\|ASR / STT]] | [TTS / 聲音複製](https://github.com/CorentinJ/Real-Time-Voice-Cloning) | [KWS / 喚醒詞](https://github.com/alphacep/vosk-api) |
| 視覺與文件 | [OCR / 文件理解](https://github.com/PaddlePaddle/PaddleOCR)、[[model/vision/object-detection\|物件偵測／追蹤]] | [VLM / CLIP](https://github.com/openai/CLIP) | [[infra/nvidia\|DeepStream / GStreamer]]、[Computer Use](https://docs.claude.com/en/docs/agents-and-tools/tool-use/computer-use-tool) |

### 雲與 MLOps

| 分組 | 必備 | 擇一或常見替代 | 選修 |
|---|---|---|---|
| 雲 | [AWS（EC2/S3/RDS）](https://docs.aws.amazon.com/) | [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/)、[Azure / Power Platform](https://learn.microsoft.com/power-automate/) | [[infra/keycloak\|Keycloak / SSO]] |
| 交付 | [ECS / Kubernetes](https://kubernetes.io/docs/home/)、[Terraform / IaC](https://developer.hashicorp.com/terraform/docs)、[CI/CD](https://docs.github.com/en/actions) | — | — |
| 營運 | [監控與告警](https://prometheus.io/docs/) | [MLflow](https://mlflow.org/docs/latest/) | [Ray](https://docs.ray.io/) |

## 怎麼讀這個網站

- **頁面右側的圖譜**：點選節點可以跳到相關筆記；下方的反向連結列出哪些筆記提到這一篇
- **狀態**：草稿是剛整理、還沒驗證；學習中是讀過並持續補充；已掌握是能獨立使用
- **搜尋**：左上角的搜尋支援中文
