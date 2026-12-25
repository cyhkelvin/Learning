---
title: 影音格式與收錄
track: data
stage: 影音
type: tech
prereq: []
status: draft
tags: [video, codec, container, ffmpeg]
sources:
  - https://ffmpeg.org/documentation.html
---

影音資料從「取得」開始就和一般資料不同：有容器、編碼、軌道之分，也常以串流方式進來。要選哪種傳輸協定，見 [[system_design/streaming-protocols|串流協定選擇]]。

## 五層分工

| 層 | 回答的問題 | 常見例子 |
| --- | --- | --- |
| 傳輸協定 | 怎麼送過來？ | HLS、DASH、RTSP、WebRTC、RTMP、SRT |
| 播放清單 | 有哪些版本、切片在哪？ | `.m3u8`（HLS）、`.mpd`（DASH） |
| 容器 | 影音怎麼打包？ | `.mp4`、`.ts`、`.m4s`、`.mkv`、`.webm` |
| 軌道 | 裡面有哪幾條內容？ | 影像軌、各語言音軌、字幕軌 |
| 編碼 | 每條軌道怎麼壓縮？ | H.264、H.265、VP9、AV1；AAC、Opus、AC-3 |

- **`.mp4` 不是編碼。** 它是容器，裡面可能是 H.264、H.265 或 AV1，所以同樣是 `.mp4`，有的裝置能播，有的不能。
- **`.m3u8` 不是影片。** 它是純文字清單，真正的影音在 `.ts` 或 `.m4s` 切片裡。
- **即時協定沒有檔案層。** RTSP 和 WebRTC 把編碼後的影音直接裝進 RTP 封包，沒有播放清單，也沒有容器檔。

### 畫質由什麼決定

畫質是編碼設定的結果，不是獨立的一層。1080p 若位元率太低，看起來可能比 720p 更糊。

| 因素 | 意義 | 例子 |
| --- | --- | --- |
| 解析度 | 每格畫面的像素數 | 720p、1080p、4K |
| 位元率 | 每秒使用的資料量 | 5 Mbps |
| 幀率 | 每秒的畫面數 | 30、60 fps |
| 編碼效率 | 同樣位元率能保留多少細節 | H.265、AV1 通常優於 H.264 |

## 收錄：錄影與存檔

存檔通常在伺服器端完成，因為播放端會受網路卡頓、當下畫質和中途離線影響。

| 場景 | 常見錄製位置 | 做法 |
| --- | --- | --- |
| 直播 | 平台伺服器 | 保留 HLS／DASH 切片，補上完整播放清單，即可隨選播放 |
| 會議雲端錄影 | 會議伺服器 | 接收各人的 RTP 影音，合成畫面後輸出 MP4 |
| 會議本機錄影 | 與會者電腦 | 把該電腦收到的影音存檔 |
| 攝影機 | NVR、SD 卡或雲端 | 用 RTSP 拉流，通常不重新壓縮，分段存檔 |
| 主播自行留檔 | 主播電腦 | OBS 同時推流和存本機，本機畫質可設得更高 |

攝影機每 10 分鐘存一個檔（切段功能已用本機檔測試，RTSP 連線需換成自己的攝影機網址驗證）：

```bash
ffmpeg -rtsp_transport tcp -i "rtsp://USER:PASS@CAMERA_IP:554/STREAM" \
  -map 0:v -c copy \
  -f segment -segment_time 600 -segment_format mp4 \
  -reset_timestamps 1 -strftime 1 "cam_%Y%m%d_%H%M%S.mp4"
```

`-c copy` 不重新壓縮，所以只能在關鍵影格切段，實際長度會有些誤差。

把自有或已授權的 HLS 存成單一 MP4（已測試）：

```bash
ffmpeg -i master.m3u8 -c copy archive.mp4
```

## 比較：轉封裝與轉碼

只換容器時用轉封裝，需要改編碼、解析度或位元率時才轉碼。

|  | 轉封裝（remux） | 轉碼（transcode） |
| --- | --- | --- |
| 改變什麼 | 容器 | 編碼、解析度、位元率 |
| 速度 | 快 | 慢，耗 CPU 或 GPU |
| 畫質 | 不變 | 會有損失 |
| 例子 | `.ts` → `.mp4` | H.264 → H.265 |

```bash
# 轉封裝（已測試）
ffmpeg -i input.ts -map 0 -c copy output.mp4

# 轉碼（已測試）
ffmpeg -i input.mp4 -c:v libx265 -crf 26 -c:a copy output_h265.mp4
```

更多指令見 [[data/media/ffmpeg|FFmpeg 常用指令]]；多畫質輸出與加密見 [[infra/media-server|媒體伺服器]]。

## 成本

- 轉封裝幾乎不耗運算；轉碼吃 CPU 或 GPU，畫質也會有損失，能不轉就不轉
- 儲存量＝位元率 × 時間。5 Mbps 錄一天約 54 GB，每多一種畫質就再加一份
- 原始檔放物件儲存並設定過期或轉冷，見 [[data/storage-layers|資料分類與儲存]]

## 驗證方式

- 用 `ffprobe 檔名` 確認容器、編碼、解析度與音軌
- 抽查開頭、中間、結尾是否能播放，影音是否同步
- 確認來源的授權：只收錄自有或已授權的內容
