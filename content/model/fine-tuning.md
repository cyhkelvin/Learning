---
title: "微調: SFT、LoRA 與何時不該做"
track: model
stage: 訓練與調整
type: tech
prereq: [model/llm-inference, model/llm-eval]
status: draft
tags: [llm, fine-tuning, sft, lora, qlora, dpo]
sources:
  - https://arxiv.org/abs/2106.09685
  - https://arxiv.org/abs/2305.14314
  - https://thinkingmachines.ai/blog/lora/
  - https://unsloth.ai/docs/get-started/fine-tuning-for-beginners/unsloth-requirements.md
  - https://huggingface.co/docs/peft/index
---

微調改的是模型的**行為**（格式、語氣、固定的判斷方式），不適合用來塞新知識。先試 prompt 與 RAG，題目證明不夠再微調；要做時從 LoRA 開始。

> [!info] 時間
> 整理於 2026-12，尚未自己實作。記憶體數字來自 Unsloth 文件的最低需求。

## 先確認需不需要

| 問題 | 先做 | 原因 |
|---|---|---|
| 不知道公司的規定、最新的資料 | [[app_design/rag\|RAG]] | 資料會變，檢索可以隨時更新，也能附來源 |
| 格式偶爾跑掉 | JSON schema、範例，見 [[model/llm-api\|LLM API]] | 不必訓練就能解決 |
| Prompt 已經很長，還是常做錯同一類判斷 | 微調 | 把範例變成模型的習慣 |
| 大模型做得好，但太貴、太慢 | 用大模型的輸出微調小模型（蒸餾） | 降低每次呼叫的成本；要先看大模型的使用條款是否允許 |

## 比較: 訓練方式

![Full fine-tuning 更新整個權重矩陣；LoRA 凍結原本的權重，只訓練旁邊兩個小矩陣](images/lora.svg)

| | Full fine-tuning | LoRA | QLoRA |
|---|---|---|---|
| 更新什麼 | 全部權重 | 每層旁邊加的兩個小矩陣 | 同 LoRA，底下的模型用 4 位元載入 |
| 要訓練的參數（4096 × 4096 的一層，rank 16） | 約 1,678 萬 | 約 13 萬（0.8%） | 約 13 萬 |
| 產出 | 整份新模型 | 一個小的 adapter 檔 | 一個小的 adapter 檔 |
| 7B 模型的最低顯示記憶體 | 遠高於 LoRA | 19 GB | 5 GB |
| 同時服務多個版本 | 每個版本一份模型 | 共用底模，切換 adapter | 同 LoRA |

「LoRA Without Regret」的實驗指出，在中小型資料集上，LoRA 可以達到和 full fine-tuning 相同的效果，條件是：

- 套用到所有層，特別是 MLP 層；只套 attention 會比較差
- 資料量沒有超過 LoRA 的容量，太多時要加大 rank
- 學習率約為 full fine-tuning 的 10 倍，批次不要太大

## 比較: 訓練目標

| 方法 | 資料長什麼樣 | 教什麼 |
|---|---|---|
| SFT | 輸入＋理想的輸出 | 照著範例做 |
| DPO | 輸入＋較好與較差的兩個輸出 | 偏好哪一種 |
| GRPO 等強化學習 | 輸入＋能自動評分的規則 | 自己找出得分高的做法，例如數學、寫程式 |

先做 SFT。後兩種要在 SFT 已經大致正確後才有意義。

## 成本

- **資料最貴**：先準備幾百筆品質一致的範例，比幾萬筆雜亂的有用
- **訓練**：小模型的 QLoRA 可以在單張消費級顯示卡完成
- **之後每次底模更新都要重做**，評估題目與訓練資料要保存好
- 訓練資料可能被模型記住並吐出來，放進去之前先去除個人資料

| 模型大小 | QLoRA 最低 | LoRA（16 位元）最低 |
|---|---|---|
| 3B | 3.5 GB | 8 GB |
| 7B | 5 GB | 19 GB |
| 14B | 8.5 GB | 33 GB |
| 32B | 26 GB | 76 GB |

## 怎麼選

| 情境 | 選 | 原因 |
|---|---|---|
| 第一次做、只有一張顯示卡 | QLoRA＋SFT，3B 左右的模型 | 半天內能跑完一輪，先熟悉流程 |
| 記憶體足夠 | LoRA（16 位元） | 少一個量化誤差的變因 |
| 多個客群各要一種風格 | LoRA | 共用底模，只換 adapter |
| 資料量很大、要大幅改變模型 | Full fine-tuning | LoRA 的容量不夠 |

## 驗證方式

1. 訓練**前**先用同一組題目量底模與「底模＋好的 prompt」，這才是要贏的對象
2. 測試題不能出現在訓練資料裡，近似的改寫也算
3. 驗證集的 loss 開始上升就停，代表在背答案
4. 另外測一組一般題目，確認原本會的沒有忘記
5. 合併 adapter 或[[model/quantization|量化]]之後再測一次，部署的是那一版
