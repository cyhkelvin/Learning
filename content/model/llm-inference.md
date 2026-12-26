---
title: LLM 推論原理：prefill、decode 與 KV cache
track: model
stage: 原理
type: concept
prereq: []
status: draft
tags: [llm, inference, transformer, attention, kv-cache]
sources:
  - https://arxiv.org/abs/1706.03762
  - https://arxiv.org/abs/2309.06180
  - https://arxiv.org/abs/2211.17192
---

為什麼第一個字要等很久，後面卻一個接一個出來？為什麼對話越長越吃顯示記憶體？兩個問題的答案都在 prefill、decode 與 KV cache。

![LLM 推論的兩個階段：prefill 一次讀完輸入並寫入 KV cache，decode 每次讀 cache 產生一個 token](images/llm-inference.svg)

## 情境

這些時候需要懂推論原理：

- 估算一張顯示卡能放多大的模型、多長的對話、多少人同時用
- 回應太慢，要判斷慢在讀輸入還是產生輸出
- 看懂推論伺服器的參數，見 [[model/inference-servers|推論伺服器比較]]

## 一個 token 是怎麼產生的

1. **切成 token**：文字先切成模型認得的小單位，中文大約一到兩個字一個 token，依模型而不同
2. **Attention**：每個 token 產生 Q（我要找什麼）、K（我是什麼）、V（我的內容）。用自己的 Q 去比對前面所有 token 的 K，越相關的就取越多 V
3. **預測下一個**：經過很多層之後，輸出下一個 token 的機率，挑一個接到後面，再重複

第 2 步要用到前面所有 token 的 K 和 V。它們算過一次就不會變，所以存起來重複使用，這就是 **KV cache**。

| | Prefill（讀輸入） | Decode（產生輸出） |
|---|---|---|
| 做什麼 | 一次處理全部輸入，把 K、V 寫進 cache | 每次讀 cache，產生一個 token |
| 主要瓶頸 | 運算速度 | 記憶體頻寬：每個 token 都要讀過整個模型 |
| 使用者的感受 | 第一個字等多久（TTFT） | 後面每個字的間隔（TPOT） |
| 什麼時候變慢 | 輸入很長 | 模型大、記憶體頻寬低 |

單一使用者的輸出速度上限可以粗估：**記憶體頻寬 ÷ 模型檔案大小**。例如頻寬 100 GB/s、模型 5 GB，每秒最多約 20 個 token。MoE 模型每次只讀一部分權重，不適用這個算法。

## KV cache 有多大

```
每個 token 的大小 = 2（K 和 V）× 層數 × KV head 數 × 每個 head 的維度 × 每個數字的位元組
```

以 Llama 3.1 8B 為例：2 × 32 × 8 × 128 × 2 位元組（fp16）＝ 128 KiB。

| 對話長度 | 一個人 | 十個人同時用 |
|---|---|---|
| 8K token | 1 GiB | 10 GiB |
| 128K token | 16 GiB | 160 GiB |

模型權重只要放一份，KV cache 卻是**每個對話各一份**。同時使用的人數，多半是被它限制住的。

## 選項：常見的加速方法

| 方法 | 做法 | 改善什麼 |
|---|---|---|
| 量化 | 用較少的位元存權重或 KV cache | 記憶體、decode 速度，見 [[model/quantization\|量化]] |
| Prefix caching | 開頭相同的請求共用 KV cache | TTFT、輸入成本 |
| Continuous batching | 每產生一個 token 就重新排班，有人做完立刻補下一個 | 總吞吐量 |
| PagedAttention | 把 KV cache 切成小頁分配，減少浪費 | 能同時服務的人數 |
| 投機解碼 | 小模型先猜幾個 token，大模型一次驗證 | decode 速度 |

## 取捨

| 選項 | 得到什麼 | 付出什麼 |
|---|---|---|
| 批次開大 | 每張卡服務更多人 | 每個人的輸出變慢 |
| Context 開長 | 放得下更多資料 | KV cache 變大、TTFT 變長 |
| 投機解碼 | 單人回應更快 | 多占記憶體；猜不準或滿載時可能沒有好處 |

## 何時選

- **第一個字太慢**：縮短輸入，或讓固定內容放在最前面以命中 prefix cache
- **輸出太慢**：換小一點的模型、量化，或換記憶體頻寬更高的硬體
- **人一多就排隊**：改用有 continuous batching 的伺服器，並限制 context 長度

固定內容放前面為什麼能省錢，見 [[model/llm-api|呼叫 LLM API]]。實際量到的 prefill 時間見 [[model/local-model-benchmark|本地模型實測比較]]。
