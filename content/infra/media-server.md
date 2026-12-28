---
title: 媒體伺服器
track: infra
stage: 影音服務
type: tech
prereq: [infra/docker, system_design/streaming-protocols]
status: draft
tags: [mediamtx, ffmpeg, hls, webrtc]
sources:
  - https://github.com/bluenviron/mediamtx
  - https://ffmpeg.org/ffmpeg-formats.html
---

瀏覽器不能直接播放 RTSP，中間要有伺服器轉換協定。這篇講怎麼架設與輸出；為什麼選某個協定，見 [[system_design/streaming-protocols|串流協定比較]]。標示「已測試」的指令以 FFmpeg 6.1.1 和合成影片執行成功。

## MediaMTX: 轉換協定

設定檔只需指定來源（未測試，需換成自己的攝影機）：

```yaml
# mediamtx.yml
paths:
  cam1:
    source: rtsp://USER:PASS@CAMERA_IP:554/STREAM
```

| 輸出 | 網址 | 適合 |
|---|---|---|
| WebRTC | `http://SERVER:8889/cam1` | 延遲低，即時監看 |
| HLS | `http://SERVER:8888/cam1` | 延遲較高，較多人觀看 |

- 攝影機輸出 H.265 時，部分瀏覽器無法播放，可改用 H.264 子碼流或轉碼
- 帳密只留在伺服器端，不要放進前端網頁

## FFmpeg: 多畫質與多音軌

多畫質（ABR）是先編好多個版本，再由播放器依網速切換。音軌獨立切片後，換語言只需換音訊，不必為每種畫質和語言的組合各存一份。

以下指令把一個含兩條音軌的影片，輸出成 1080p、720p 和中英雙音軌的 HLS（已測試）：

```bash
mkdir -p hls
ffmpeg -i input.mp4 \
  -filter_complex "[0:v]split=2[a][b];[a]scale=-2:1080[v1];[b]scale=-2:720[v2]" \
  -map "[v1]" -map "[v2]" -map 0:a:0 -map 0:a:1 \
  -c:v libx264 -b:v:0 5M -b:v:1 2500k \
  -force_key_frames "expr:gte(t,n_forced*6)" \
  -c:a aac -b:a 128k \
  -f hls -hls_time 6 -hls_playlist_type vod -hls_segment_type fmp4 \
  -master_pl_name master.m3u8 \
  -var_stream_map "v:0,agroup:aud,name:1080p v:1,agroup:aud,name:720p a:0,agroup:aud,language:zh,name:zh,default:yes a:1,agroup:aud,language:en,name:en" \
  "hls/%v.m3u8"
```

產生的主播放清單重點如下：

```text
#EXTM3U
#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="group_aud",DEFAULT=YES,LANGUAGE="zh",URI="zh.m3u8",...
#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="group_aud",DEFAULT=NO,LANGUAGE="en",URI="en.m3u8",...
#EXT-X-STREAM-INF:BANDWIDTH=5640800,RESOLUTION=1920x1080,AUDIO="group_aud",...
1080p.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=2890800,RESOLUTION=1280x720,AUDIO="group_aud",...
720p.m3u8
```

- 各畫質的關鍵影格必須對齊，切換時才會順暢；`-force_key_frames` 就是讓它們都落在每 6 秒。
- 不要輸出高於來源的解析度，只會浪費頻寬，不會更清楚。

## 加密: HLS AES-128

`.m3u8` 裡放的是金鑰網址，不是金鑰本身，所以**金鑰伺服器必須驗證使用者身分**。建立方式（已測試）：

```bash
openssl rand 16 > enc.key
# 第一行：播放器取金鑰的網址；第二行：本機金鑰路徑
printf 'https://example.com/enc.key\nenc.key\n' > key_info.txt

ffmpeg -i input.mp4 -c copy -hls_time 6 -hls_playlist_type vod \
  -hls_key_info_file key_info.txt enc.m3u8
```

DRM 不一定依賴硬體：Widevine L3 以軟體處理，L1 在硬體安全區處理，高畫質內容通常要求 L1。

## 成本

- 只轉換協定時負擔小；轉碼才是主要的 CPU／GPU 成本
- 觀眾多時頻寬是主要支出，HLS 可以交給 CDN 分擔，WebRTC 不行

## 驗證方式

1. 用播放器開啟輸出網址，確認有畫面與聲音
2. 把時鐘放在鏡頭前，比較畫面與實際時間，量出延遲
3. 拔掉攝影機網路再接回，確認會自動重連

影音檔的觀念見 [[data/media/formats-and-ingest|影音格式與收錄]]，在容器裡執行見 [[infra/docker|Docker]]。
