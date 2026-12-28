# CLAUDE.md

這個 repo 是 AI Engineer 學習 roadmap 加知識圖譜網站。筆記在 `content/`，由 Quartz v5.6.0 轉成網站，合併到 `main` 後自動發佈到 https://cyhkelvin.github.io/Learning/ 。架構與決策的背景見 [docs/HANDOVER.md](docs/HANDOVER.md)。

## 工作規則

1. **PR 不要零散**：一個 epic 子項目只開一個 PR，後續修正推到同一個 PR。
2. **開 issue、開 PR、建 label、在 GitHub 留言之前**，先在對話裡列出要做什麼，等擁有者同意。擁有者已經明確指示的動作例外。
3. **動手前說清楚**：要改哪些檔案、會觸發什麼。
4. **不改 `.github/workflows/`**，除非擁有者要求。
5. **不在 GitHub 上呼叫其他 AI**（例如 `@gemini-cli`），除非擁有者要求。
6. **PR 說明寫給非工程師看**，依序寫：這個 PR 做什麼 → 上線後會看到什麼 → 合併前要做的設定（寫出點哪裡）→ 怎麼確認成功 → 技術細節。
7. GitHub 上的留言、PR、issue 不加 Claude 署名（平台自動加的那一行除外）。
8. **隱私**：這是公開 repo。個人資訊、求職與職缺內容、個人經歷、公司或客戶名稱、居住地一律不進 repo、issue 與留言，去識別化的版本也不行。
9. 用**繁體中文**回覆。

## 檔案放哪裡

| 資料夾 | 放什麼 |
|---|---|
| `content/foundations/` | 先修：程式語言、統計、演算法、開發工具 |
| `content/system_design/` | 概念層：**為什麼選** |
| `content/data/` → `model/` → `agent/` → `app_design/` | 主線：比較、成本、驗證。`app_design/` 只寫依場景組合元件 |
| `content/infra/` | 平台層：**怎麼跑** |
| `content/lab/` | 研究中、結論未定的內容；成熟後把結論移到主線 |
| `content/cases/` | 實際案例，連回用到的節點 |
| `content/resources/` | 外部連結書籤 |
| `buffer/` | 每月技術月報與觀察清單，不會出現在網站上 |
| `templates/` | 四種筆記模板，不會出現在網站上 |

左側選單的順序在 `quartz.config.yaml`，分組標題在 `quartz/styles/custom.scss`；新增第一層資料夾時兩邊都要改。

概念層、主線、平台層不要合併。一份內容混了好幾層時，拆成多篇再互相連結。

## 寫筆記

1. 依類型複製 `templates/` 裡的模板：`concept`（情境、選項、取捨、何時選）、`tech`（比較、成本、驗證）、`scene`（限制、元件組合、設定）、`case`（案例）。
2. 一個節點一篇筆記，檔名用小寫英文與 `-`。
3. frontmatter 八個欄位都要有：`title`、`track`、`stage`、`type`、`prereq`、`status`、`tags`、`sources`。
   - `track` 等於 `content/` 底下第一層的資料夾名稱
   - `status`：`draft`（剛整理、未驗證）、`learning`（讀過、持續補充）、`mastered`（能獨立使用）
   - `prereq` 寫從 `content/` 起算的路徑，例如 `[system_design/databases, foundations/sql]`
4. 站內連結寫完整路徑：`[[system_design/caching|快取策略]]`。放在表格裡時，直線要寫成 `\|`。
5. 標題寫成 `名稱: 說明`，半形冒號加一個空格，frontmatter 裡要加引號，例如 `title: "quizkit: 把題庫變成離線刷題網頁"`。
   - 名稱放前面，用名詞；工具與專案用原名。說明用一句話講這篇的重點
   - 案例與單一工具一定要有說明；名稱已經夠清楚的概念可以省略，例如「快取策略」
   - 每層的 `index.md` 用「英文名稱: 中文」，例如「Cases: 案例」
   - 該層 `index.md` 的筆記表寫完整標題，其他地方的連結與圖只寫名稱
   - `##` 以下的小標題用中文，冒號用同樣的寫法；技術名詞保留英文
   - 自己電腦上跑的模型一律寫「本地」；「地端」只用來和雲端對比
6. 內文從 `##` 開始，標題由 frontmatter 產生。圖用 Mermaid，節點文字用雙引號包住。
7. 每篇至少在內文連到一篇相關筆記，否則圖譜上會是孤立的點。
8. 新增、改名或刪除筆記時，同步更新該層的 `index.md`（學習順序圖與筆記表）。
9. 不要預設用表格。依內容選版型（卡片、步驟、時間軸、重點數字、互動頁），選法與寫法見 [docs/LAYOUTS.md](docs/LAYOUTS.md)。
10. 技術比較要寫出整理時間、測試條件與來源。
11. 新主題要不要寫成筆記、加進架構圖，依 [docs/UPDATE.md](docs/UPDATE.md) 判定。每月檢查找到的資訊先放 `buffer/`，擁有者在月報 issue 決定後才寫進 `content/`。

## 送出前檢查

- 用 [README.md](README.md) 的指令在本機建置，確認沒有錯誤
- `prereq` 與 `[[連結]]` 指到的檔案都存在
- 再看一次有沒有個人、公司或客戶資訊
