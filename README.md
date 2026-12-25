# Learning
learning notes

## 網站與部署

網站：https://cyhkelvin.github.io/Learning/

這個 repo 只放筆記和設定，由開源工具 [Quartz](https://quartz.jzhao.xyz/)（v5.6.0）把筆記轉成網站：

| 檔案 | 用途 |
|---|---|
| `content/` | 筆記（Markdown），每篇是網站的一頁 |
| `quartz.config.yaml` | 網站設定（標題、語系、網址） |
| `.github/workflows/deploy.yml` | GitHub 上的自動建置與發佈流程（只有這個檔案綁定 GitHub） |

### 目前做法：GitHub Pages
- 開 PR 時自動檢查網站能否正常產生；合併到 `main` 後自動發佈，幾分鐘內更新
- 前提：Settings → Pages → Source 設為 **GitHub Actions**（已設定）
- 發佈紀錄在 Actions 頁面的「Deploy Quartz site to GitHub Pages」

### 在其他環境建置
需要 Node.js 22.22 以上。以下指令下載 Quartz、放入本 repo 的筆記與設定，產生網站檔案：

```bash
git clone --depth 1 --branch v5.6.0 https://github.com/jackyzha0/quartz.git .quartz-build
rm -rf .quartz-build/content && cp -r content .quartz-build/content
cp quartz.config.yaml .quartz-build/quartz.config.yaml
cd .quartz-build
npm ci
npx quartz plugin install
npx quartz build --serve   # 本機預覽：http://localhost:8080
npx quartz build           # 產生網站檔案到 .quartz-build/public/
```

`public/` 就是完整的網站（靜態檔案），可以放到：

| 平台 | 做法 |
|---|---|
| Cloudflare Pages／Netlify／Vercel | 連結 repo，建置指令填上面的指令，輸出資料夾填 `.quartz-build/public` |
| GitLab Pages | 把上面的指令寫進 `.gitlab-ci.yml` |
| 自己的伺服器（Nginx／Caddy／Apache） | 上傳 `public/`；Quartz 的連結不含 `.html`，伺服器要設定自動補上，設定範例見 [Quartz Hosting 說明](https://quartz.jzhao.xyz/hosting#self-hosting) |

自己架伺服器時，網域、HTTPS 憑證、系統更新與備份都需要自行處理。

## githubs
### system or framework
 - https://github.com/srcmesh-workshop/kubernetes-adoption-hands-on
 - https://github.com/microsoft/nni
 - https://github.com/NVIDIA-AI-IOT/deepstream_reference_apps
 - https://github.com/jchanvfx/NodeGraphQt
 - https://github.com/google/mediapipe
### ML or NN
 - https://github.com/openai/CLIP
 - https://github.com/heartexlabs/labelImg
 - https://github.com/Ryoyo-NV/People-Flow-Analysis-System
 - https://github.com/luxonis/depthai-python
 - https://github.com/spotify/annoy
### speech
 - https://github.com/kaldi-asr/kaldi
 - https://github.com/wenet-e2e/WenetSpeech  (https://github.com/wenet-e2e/wenet)
 - https://github.com/alphacep/vosk-api  (https://github.com/alphacep/vosk)
 - https://github.com/NVIDIA/NeMo
 - https://github.com/kakaobrain/g2pm
 - https://github.com/CorentinJ/Real-Time-Voice-Cloning
 - https://github.com/espnet/espnet
 - https://github.com/monikaUPF/modularProsodyTagger
 - https://github.com/YannickJadoul/Parselmouth
 - https://github.com/rishikksh20/SoundStorm-pytorch (https://google-research.github.io/seanet/soundstorm/examples/)
### small tools
 - https://github.com/gongzhang/procbridge
 - https://github.com/conwnet/github1s
 - https://github.com/google/sentencepiece
