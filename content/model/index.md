---
title: Model
track: model
stage: 總覽
type: concept
prereq: []
status: learning
tags: [roadmap]
sources: []
---

兩個方向一起看：**典範**從傳統機器學習走到基礎模型，**任務**分成語音、視覺、文字與生成。

## 學習順序

箭頭表示先修關係，沒有箭頭相連的可以依興趣挑選。想做 LLM 應用的人，從呼叫 LLM API 開始；想在自己電腦跑模型的人，從地端 LLM 部署開始；想了解原理的人，看 LLM 推論原理，或從各任務的傳統作法看到現在的模型。

```mermaid
flowchart LR
  subgraph s0["典範演進"]
    n0["模型與論文清單"]
  end
  subgraph s7["語言模型原理與應用"]
    n12["LLM 推論原理"]
    n13["呼叫 LLM API"]
  end
  subgraph s1["語音"]
    n1["傳統語音辨識流程"]
    n2["Kaldi 工具筆記"]
    n3["語音工具與資源"]
  end
  subgraph s2["視覺"]
    n4["物件偵測"]
    n5["物件追蹤"]
    n6["光流"]
    n7["PyTracking LTR 訓練框架"]
  end
  subgraph s3["文字"]
    n8["文本分類"]
  end
  subgraph s4["生成"]
    n10["本機影像生成與模型挑選"]
  end
  subgraph s5["部署"]
    n9["地端 LLM 部署"]
    n14["量化"]
    n15["推論伺服器比較"]
  end
  subgraph s6["評估"]
    n11["本地模型實測比較"]
    n16["LLM 評估"]
  end
  subgraph s8["訓練與調整"]
    n17["微調"]
  end
  n1 --> n2
  n1 --> n3
  n4 --> n5
  n5 --> n7
  n9 --> n10
  n9 --> n11
  n12 --> n14
  n12 --> n15
  n9 --> n15
  n13 --> n16
  n16 --> n17
  n12 --> n17
```

## 筆記

| 階段 | 筆記 | 類型 | 先修 | 狀態 |
|---|---|---|---|---|
| 典範演進 | [[model/papers\|模型與論文清單]] | 技術 | — | 學習中 |
| 原理 | [[model/llm-inference\|LLM 推論原理：prefill、decode 與 KV cache]] | 概念 | — | 草稿 |
| 應用基礎 | [[model/llm-api\|呼叫 LLM API：prompt、context 與成本]] | 概念 | [[foundations/software-engineering\|軟體工程基礎]] | 草稿 |
| 語音 | [[model/speech/traditional-asr\|傳統語音辨識流程]] | 概念 | [[foundations/statistics/probability\|排列組合與機率]] | 學習中 |
| 語音 | [[model/speech/kaldi\|Kaldi 工具筆記]] | 技術 | [[model/speech/traditional-asr\|傳統語音辨識流程]] | 學習中 |
| 語音 | [[model/speech/speech-tools\|語音工具與資源]] | 技術 | [[model/speech/traditional-asr\|傳統語音辨識流程]] | 學習中 |
| 視覺 | [[model/vision/object-detection\|物件偵測]] | 技術 | [[data/datasets\|公開資料集]] | 學習中 |
| 視覺 | [[model/vision/object-tracking\|物件追蹤]] | 技術 | [[model/vision/object-detection\|物件偵測]] | 學習中 |
| 視覺 | [[model/vision/optical-flow\|光流]] | 概念 | — | 學習中 |
| 視覺 | [[model/vision/pytracking-ltr\|PyTracking LTR 訓練框架]] | 技術 | [[model/vision/object-tracking\|物件追蹤]] | 學習中 |
| 文字 | [[model/text/text-classification\|文本分類：從 TF-IDF 到 BERT]] | 概念 | [[foundations/statistics/probability\|排列組合與機率]] | 學習中 |
| 生成 | [[model/image-generation\|本機影像生成與模型挑選]] | 技術 | [[model/local-llm-serving\|地端 LLM 部署]] | 草稿 |
| 部署 | [[model/local-llm-serving\|地端 LLM 部署：Ollama、LM Studio、llama.cpp]] | 技術 | [[foundations/shell/bash\|Bash 與常用指令]] | 草稿 |
| 部署 | [[model/quantization\|量化：用較少的位元存模型]] | 技術 | [[model/llm-inference\|LLM 推論原理]] | 草稿 |
| 部署 | [[model/inference-servers\|推論伺服器比較：vLLM、SGLang 與桌面工具]] | 技術 | [[model/llm-inference\|LLM 推論原理]]、[[model/local-llm-serving\|地端 LLM 部署]] | 草稿 |
| 評估 | [[model/llm-eval\|LLM 評估：從 20 題開始]] | 概念 | [[model/llm-api\|呼叫 LLM API]] | 草稿 |
| 評估 | [[model/local-model-benchmark\|本地模型實測比較（6 GB 顯卡）]] | 技術 | [[model/local-llm-serving\|地端 LLM 部署]] | 草稿 |
| 訓練與調整 | [[model/fine-tuning\|微調：SFT、LoRA 與何時不該做]] | 技術 | [[model/llm-inference\|LLM 推論原理]]、[[model/llm-eval\|LLM 評估]] | 草稿 |

## 還沒寫的主題

- Transformer 架構細節（目前只在推論原理簡單帶過）
- 現代語音辨識服務比較
- OCR 與文件理解
- 排序與推薦
