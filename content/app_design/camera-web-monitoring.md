---
title: "攝影機監看: 把攝影機畫面放上網頁"
track: app_design
stage: 管線式應用
type: scene
prereq: [system_design/streaming-protocols, infra/media-server]
status: draft
tags: [camera, webrtc, hls, monitoring]
sources:
  - https://github.com/bluenviron/mediamtx
---

把辦公室或場地的攝影機畫面放到內部網頁，讓有權限的人即時查看。這篇只寫怎麼組合元件，細節連回各自的筆記。

## 限制條件

| 條件 | 這個場景的假設 |
|---|---|
| 延遲 | 即時監看要在 1 秒左右；回放不要求 |
| 觀看人數 | 同時數人到數十人 |
| 來源 | IP 攝影機，輸出 RTSP |
| 安全 | 攝影機不可直接暴露在外網，帳密不可出現在前端 |

## 元件組合

```mermaid
flowchart LR
  CAM["IP 攝影機"] -->|"RTSP"| MS["媒體伺服器"]
  MS -->|"WebRTC"| WEB["監看網頁"]
  MS -->|"HLS"| MANY["較多觀眾"]
  CAM -->|"RTSP，分段存檔"| REC[("錄影儲存")]
  CAM -->|"RTSP"| INF["物件偵測（選配）"]
  INF -->|"事件"| WEB
  AUTH["登入驗證"] --> WEB
```

| 需求 | 選擇 | 為什麼 | 筆記 |
|---|---|---|---|
| 低延遲監看 | WebRTC | 瀏覽器原生支援，延遲低於 1 秒 | [[system_design/streaming-protocols\|串流協定比較]] |
| 協定轉換 | MediaMTX | 一個設定檔就能把 RTSP 轉成 WebRTC 與 HLS | [[infra/media-server\|媒體伺服器]] |
| 錄影 | FFmpeg `-c copy` 分段 | 不重新壓縮，幾乎不耗運算 | [[data/media/formats-and-ingest\|影音格式與收錄]] |
| 登入 | SSO | 和其他內部系統共用帳號 | [[infra/keycloak\|Keycloak]] |
| 自動通知（選配） | 偵測＋追蹤 | 有人出現才通知，不必一直盯著 | [[model/vision/object-detection\|物件偵測]]、[[model/vision/object-tracking\|物件追蹤]] |

## 設定重點

1. 攝影機放在獨立網段，只有媒體伺服器連得到
2. 攝影機改用 H.264 子碼流給網頁看，主碼流留給錄影
3. 網頁先通過登入，再取得播放網址
4. 錄影設定保存天數，過期自動刪除，並告知被拍攝的人

## 什麼時候要換設計

- 觀看人數上百：改以 HLS 為主，前面加 CDN，接受較高延遲
- 攝影機上百台：在現場就地推論，只傳事件與片段，見 [[system_design/architecture-process|架構設計]] 的範例

## 驗證方式

- 量測從鏡頭到網頁的延遲
- 未登入時直接貼播放網址，應該被拒絕
- 斷網再恢復後，畫面與錄影都會自動接回
