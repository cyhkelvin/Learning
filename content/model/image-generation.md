---
title: "本地影像生成: 檔案類型與模型挑選"
track: model
stage: 生成
type: tech
prereq: [model/local-llm-serving]
status: draft
tags: [image-generation, lora, civitai, stable-diffusion-cpp]
sources:
  - https://civitai.com/
  - https://github.com/leejet/stable-diffusion.cpp
  - https://huggingface.co/docs/safetensors
---

在自己的電腦產生圖片時，會從 Civitai 或 Hugging Face 下載模型。這篇講怎麼看懂模型頁、選對檔案、避開風險。

## 比較: 檔案類型

| 類型 | 是什麼 | 怎麼用 |
|---|---|---|
| Checkpoint | 完整的基礎模型 | 單獨使用，檔案最大 |
| LoRA | 小型的風格或角色調整 | 必須搭配相同的基礎模型 |
| Embedding | 一個新的提示詞概念 | 在 prompt 裡用名稱呼叫 |
| VAE | 負責把結果解碼成圖片 | 影響色彩與細節 |
| Workflow | 節點工具的流程檔 | 給 ComfyUI 這類工具載入 |

## 怎麼選

1. **先看 Base Model**：LoRA 只能搭配同一個基礎模型，例如 FLUX.3 Klein 的 LoRA 只能用在 FLUX.3 Klein。不符時可能報錯，也可能出現雜亂的圖
2. **看觸發詞**（trigger words）：沒寫進 prompt 就沒有效果
3. **調整權重**：從 0.6–1.0 開始試
4. **看授權**：能不能商用、能不能修改後散布
5. **原始模型從 Hugging Face 的官方頁面下載**，社群調整版再去 Civitai 找

## 安全

- 只下載 `.safetensors`。`.ckpt`、`.pt`、`.bin` 使用 pickle 格式，載入時可能執行任意程式碼
- API key 用 `read -s` 輸入，不要寫進指令歷史，也不要提交到 git
- 不要用來製作真人的不實影像

執行來路不明檔案的隔離方式見 [[agent/permissions-and-sandbox|權限與沙箱]]。

## 用 sd-server 套用 LoRA

stable-diffusion.cpp 的伺服器可以在每張圖的請求裡指定 LoRA：

```json
{
  "prompt": "a lighthouse at dusk, <觸發詞>",
  "lora": [{ "path": "my-style.safetensors", "multiplier": 0.8 }]
}
```

LoRA 資料夾在伺服器啟動時掃描，**新增檔案後要重新啟動**。

## 成本

- 基礎模型常有數 GB，LoRA 多在數十到數百 MB
- 和語言模型共用同一張顯卡時，兩者會互相擠記憶體，切換要重新載入；估算方式見 [[model/local-llm-serving|本地 LLM 部署]]

## 驗證方式

1. 固定 seed 與 prompt，先不套 LoRA 產一張
2. 同樣條件套上 LoRA 再產一張，比較差異
3. 沒有差異時，依序檢查：基礎模型是否相符、觸發詞是否寫入、伺服器是否重啟
