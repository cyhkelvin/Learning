# Review style guide

這個 repo 主要是 Markdown 筆記與 Quartz 網站設定。請依下列重點 review，並使用繁體中文留言。

> [Quartz v5](https://quartz.jzhao.xyz/) 是開源的靜態網站產生器：把一個資料夾的 Markdown 筆記轉成網站，支援 `[[wikilink]]` 互連，內建知識圖譜視圖、反向連結（backlinks）、全文搜尋與 Mermaid 圖表。本 repo 用它把筆記建成網站，透過 GitHub Actions 部署到 GitHub Pages。

## 隱私（最高優先）
- 公開 repo：任何個人資訊、求職或職缺內容、履歷、公司或客戶名稱，一律標為 Critical。

## 筆記結構
- 檔案放在正確的層：`foundations/`、`system_design/`（為什麼選：情境 → 選項 → 取捨）、`data/`、`model/`、`agent/`、`app_design/`（技術比較、成本、驗證；app_design 只寫依場景組合元件）、`infra/`（怎麼建置與維運）、`lab/`（研究中、結論未定）、`cases/`、`resources/`（書籤）。以上都在 `content/` 底下。
- frontmatter 必須有 `title`、`track`、`stage`、`type`、`prereq`、`status`、`tags`、`sources`，且 `track` 與所在資料夾一致。
- `prereq` 與 `[[wikilink]]` 使用從 `content/` 起算的完整路徑，指向的筆記要存在；找不到的請標出。
- 一篇只講一個節點；混合多層的內容請建議拆開。

## 內容品質
- 技術比較要寫清楚比較條件與來源；數字沒有來源要標出。
- 引用外部內容請改寫，不要大段複製。
- Mermaid 語法要能在 GitHub 與 Quartz 正確渲染。

## 網站與部署
- Quartz 設定、GitHub Actions workflow 的變更請特別檢查權限與 secret 的使用方式。
