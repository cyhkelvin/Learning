---
title: NVIDIA 平台與工具
track: infra
stage: GPU 與邊緣
type: tech
prereq: [infra/docker]
status: learning
tags: [nvidia, gpu]
sources: []
---

NVIDIA 的資料中心軟體與 Metropolis 視覺平台。語音方面的 NeMo、Riva 見 [[model/speech/speech-tools|語音工具與資源]]，視覺模型見 [[model/vision/object-detection|物件偵測]]。

## cloud and data center
 - [reference](https://www.nvidia.com/zh-tw/data-center/software/)
 - survey of NGC

## metropolis
 - [reference](https://www.nvidia.com/zh-tw/autonomous-machines/intelligent-video-analytics-platform/)

### end-to-end vision ai development
 - [reference](https://developer.nvidia.com/metropolis)
   ![NVIDIA 端到端視覺 AI 開發流程](images/nvidia_e2e_vision_ai_development.jpg)
 - [introduction article](https://blogs.nvidia.com.tw/2023/03/23/metropolis-ecosystem-growth-accelerates-vision-ai/)

## DeepStream

- [官方範例](https://github.com/NVIDIA-AI-IOT/deepstream_reference_apps)：把多路攝影機串流組成一批，一起推論
- 攝影機的收錄與協定見 [[data/media/formats-and-ingest|影音格式與收錄]]
