# Learning

AI Engineer 的學習 roadmap 與知識圖譜。

## 內容

| 資料夾 | 內容 |
|---|---|
| [`content/foundations/`](content/foundations/index.md) | 先修：程式語言、統計、演算法、開發工具 |
| [`content/system_design/`](content/system_design/index.md) | 概念層：為什麼選，決策與取捨 |
| [`content/data/`](content/data/index.md) → [`model/`](content/model/index.md) → [`agent/`](content/agent/index.md) → [`app_design/`](content/app_design/index.md) | 主線：技術比較、成本、結果驗證 |
| [`content/infra/`](content/infra/index.md) | 平台層：怎麼跑起來 |
| [`content/lab/`](content/lab/index.md) | 研究中、結論未定 |
| [`content/cases/`](content/cases/index.md) | 實際案例 |
| [`content/resources/`](content/resources/index.md) | 外部連結書籤 |
| [`buffer/`](buffer/README.md) | 每月技術月報，讀過並決定後才納入網站 |

新增筆記時，複製 [`templates/`](templates) 裡的模板；寫法與協作規則見 [CLAUDE.md](CLAUDE.md)。

## 網站與部署

網站：https://cyhkelvin.github.io/Learning/

這個 repo 只放筆記和設定，由開源工具 [Quartz](https://quartz.jzhao.xyz/)（v5.6.0）把筆記轉成網站：

| 檔案 | 用途 |
|---|---|
| `content/` | 筆記（Markdown），每篇是網站的一頁 |
| `templates/` | 筆記模板，不會出現在網站上 |
| `quartz.config.yaml` | 網站設定（標題、語系、網址、左側選單順序） |
| `quartz/styles/custom.scss` | 自訂樣式（左側選單的分組標題、版面、表格、圖、筆記版型） |
| `quartz/static/pages/` | 直接用 HTML 寫的互動頁，用法見 [docs/LAYOUTS.md](docs/LAYOUTS.md) |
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
cp quartz/styles/custom.scss .quartz-build/quartz/styles/custom.scss
cp -r quartz/static/. .quartz-build/quartz/static/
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
