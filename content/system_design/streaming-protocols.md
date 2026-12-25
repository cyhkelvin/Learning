---
title: 串流協定選擇
track: system_design
stage: 通訊
type: concept
prereq: [data/media/formats-and-ingest]
status: draft
tags: [hls, dash, rtsp, webrtc, rtmp, srt, drm]
sources:
  - https://www.tencentcloud.com/techpedia/143814
  - https://www.avixa.org/explore/articles/choosing-the-right-protocol-rtmp-vs-webrtc-vs-rtsp-for-conference-live-streaming-and-surveillance
  - https://machinefi.com/blog/rtsp-vs-webrtc-vs-hls
  - https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide
---

選協定時先問兩件事：**能接受多久的延遲、有多少人要看**。容器、編碼與軌道的觀念見 [[data/media/formats-and-ingest|影音格式與收錄]]。

## 情境：三類傳輸方式

| 類別 | 運作方式 | 優點 | 限制 |
|---|---|---|---|
| HTTP 切片 | 影片切成小檔，播放器依清單逐一下載 | 可用 CDN 服務大量觀眾 | 延遲較高 |
| RTP 即時封包 | 邊編碼邊送，不產生檔案 | 延遲低 | 較難服務大量觀眾 |
| 推流 | 把一路影音持續送到伺服器 | 適合從現場送到平台 | 一般不直接給觀眾看 |

## 選項

| 協定 | 底層 | 怎麼描述內容 | 封裝 | 加密 | 瀏覽器原生播放 |
| --- | --- | --- | --- | --- | --- |
| HLS | HTTP | `.m3u8` | `.ts` 或 fMP4（`.m4s`） | HTTPS、AES-128、DRM | Safari 可；其他瀏覽器常搭配 hls.js |
| DASH | HTTP | `.mpd` | 多為 fMP4 | HTTPS、DRM | 需 dash.js 等播放器 |
| RTSP＋RTP | 控制走 TCP，影音走 UDP 或 TCP | SDP | RTP 封包 | 選用 RTSPS／SRTP | 不可 |
| WebRTC | UDP 為主 | SDP | RTP 封包 | 強制 DTLS＋SRTP | 可 |
| RTMP | TCP | 協定內的中繼資料 | FLV | 選用 RTMPS | 不可 |
| SRT | UDP＋重傳 | 由所載內容決定 | 常用 MPEG-TS | 選用 AES | 不可 |

### 延遲範圍

| 協定 | 常見延遲 | 來源 |
| --- | --- | --- |
| WebRTC | 0.3–0.8 秒 | [Tencent Cloud](https://www.tencentcloud.com/techpedia/143814) |
| SRT | 0.5–2 秒 | [Tencent Cloud](https://www.tencentcloud.com/techpedia/143814) |
| RTSP | 0.5–3 秒，區網可更低 | [AVIXA](https://www.avixa.org/explore/articles/choosing-the-right-protocol-rtmp-vs-webrtc-vs-rtsp-for-conference-live-streaming-and-surveillance) |
| RTMP | 1–3 秒 | [Tencent Cloud](https://www.tencentcloud.com/techpedia/143814) |
| LL-HLS | 2–5 秒 | [MachineFi](https://machinefi.com/blog/rtsp-vs-webrtc-vs-hls) |
| HLS | 6–30 秒 | [Tencent Cloud](https://www.tencentcloud.com/techpedia/143814) |

各家量測條件不同，數字只適合比較量級。實際延遲取決於切片長度、緩衝和網路。

### 六種常見場景

| 場景 | 類別 | 協定 | 常見編碼 | 保護重點 |
| --- | --- | --- | --- | --- |
| 一般 HLS 網站 | HTTP 切片 | HLS | H.264＋AAC | 防盜連：Referer、簽章網址、AES-128 |
| YouTube | HTTP 切片 | DASH、HLS、自家的 SABR | H.264、VP9、AV1＋AAC、Opus | 防自動下載：簽章、PO Token |
| Netflix／Disney+ | HTTP 切片 | DASH／HLS 類 | H.264、H.265、AV1＋AAC、杜比音訊 | 防盜版：DRM |
| 攝影機 | RTP 即時封包 | RTSP＋RTP | H.264、H.265 | 帳密、網路隔離、RTSPS |
| 視訊會議 | RTP 即時封包 | WebRTC | VP8、VP9、H.264、AV1＋Opus | 強制加密傳輸 |
| 直播推流 | 推流 | RTMP、SRT | H.264＋AAC；SRT 也常載 H.265 | 串流金鑰、RTMPS、SRT AES |

YouTube 的 SABR 由伺服器主導畫質與資料分配。[yt-dlp 文件](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)記載，其一般網頁版用戶端只提供 SABR 格式。

## 取捨：上下游是搭配，不是二選一

```mermaid
flowchart LR
  OBS["主播"] -->|"RTMP／SRT"| LS["直播伺服器<br/>轉碼、切片"] -->|"HLS／DASH，經 CDN"| V["大量觀眾"]
  CAM["攝影機"] -->|"RTSP"| MS["媒體伺服器<br/>轉換協定"] -->|"WebRTC 或 HLS"| WEB["監看網頁"]
  P["發言者"] -->|"WebRTC"| SFU["會議伺服器 SFU<br/>轉發，不合成"] -->|"WebRTC"| Q["其他與會者"]
```

上游協定負責把影音收進來，下游協定負責送給觀眾，所以 RTSP 和 HLS 通常一起使用。

## 何時選

- **雙向互動：** WebRTC
- **觀眾多、可接受延遲：** HLS 或 DASH
- **觀眾多、延遲要短：** LL-HLS
- **接攝影機：** RTSP；要在網頁看，再轉 WebRTC 或 HLS
- **從現場推到平台：** 網路穩定用 RTMP，網路不穩用 SRT
- **付費版權內容：** HLS 或 DASH，加上 DRM

### 其他類型

- **漸進式下載：** 直接播放一個 MP4，用 HTTP Range 跳轉；簡單，但不會自動切換畫質。
- **IPTV：** 電信商以群播（multicast）送到機上盒。
- **NDI、SMPTE ST 2110：** 用於攝影棚與製播內網，頻寬需求高、延遲極低。
- **Media over QUIC：** 發展中的標準，目標是兼顧低延遲與大規模分發。

## 內容保護的選擇

保護強度由低到高，依內容價值選擇，不必一律上 DRM。

| 方式 | 能擋什麼 | 擋不了什麼 |
|---|---|---|
| Referer 檢查 | 其他網站直接嵌入 | 偽造標頭 |
| 有時效的簽章網址 | 連結外流後長期使用 | 有效期內的下載 |
| HLS AES-128 | 只拿到切片的人 | 能取得金鑰的觀眾 |
| DRM（Widevine、FairPlay、PlayReady） | 一般下載與直接解密 | 無法完全防止翻錄 |

架設方式見 [[infra/media-server|媒體伺服器]]；把攝影機畫面放上網頁的組合見 [[app_design/camera-web-monitoring|攝影機畫面上網頁]]。
