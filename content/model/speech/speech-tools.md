---
title: 語音工具與資源
track: model
stage: 語音
type: tech
prereq: [model/speech/traditional-asr]
status: learning
tags: [speech, nemo, diarization]
sources: []
---

訓練框架、語者分離與雜訊製作的入口。傳統流程見 [[model/speech/traditional-asr|傳統語音辨識流程]]，GPU 環境見 [[infra/nvidia|NVIDIA 平台]]。

## NVIDIA NeMo 與 Riva
 - data explorer(visualize)
    https://docs.nvidia.com/deeplearning/nemo/user-guide/docs/en/stable/tools/speech_data_explorer.html
 - gpu 加速語音應用 https://developer.nvidia.com/riva
 - https://github.com/NVIDIA/NeMo/blob/main/tutorials/asr/ASR_with_NeMo.ipynb
https://blogs.nvidia.com.tw/2021/08/31/accelerating-conversational-ai-research-with-new-cutting-edge-neural-networks-and-features-from-nemo-1-0/

## 語者分離（speaker diarization）

- 資料統整參考 [awesome-diarization](https://github.com/wq2012/awesome-diarization)

## 製作雜訊音檔

- Adobe Audition：effect → generate → noise → pink／grey／white／brown noise
