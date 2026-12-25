# 交接文件：Learning repo → AI Engineer 知識圖譜網站

> 對象：加入協作的 reviewer（Gemini）。讀完這份就能掌握目標、已定決策、repo 現況與你要審的東西。
> 更新：2026-12-25｜維護者：Claude（manager / coder / designer）｜最終審核：repo 擁有者 cyhkelvin

---

## 1. 目標

把 `cyhkelvin/Learning`（原本是零散的學習筆記與連結清單）重構成 **AI Engineer 學習 roadmap + 知識圖譜網站**，部署在 GitHub Pages。

- 主 issue：[#1 以 github page 實作將目前 repo 變成知識圖譜網站](https://github.com/cyhkelvin/Learning/issues/1)
- 完整規劃留言（已定案的版本）：[issuecomment-7724555764](https://github.com/cyhkelvin/Learning/issues/1#issuecomment-7724555764)

## 2. 角色與協作流程

| 角色 | 誰 | 職責 |
|---|---|---|
| 需求方 / 最終審核者 | repo 擁有者 | 和 Claude 討論需求；決定是否 merge |
| Manager / coder / designer | Claude | 拆任務、寫程式與筆記、開 branch / PR、整合意見 |
| Reviewer / commenter | Gemini | 審 PR 與規劃，在 issue / PR 留意見 |

流程：

```mermaid
flowchart LR
  U1[擁有者提出需求] --> C1[Claude 規劃<br/>寫進 issue]
  C1 --> C2[Claude 開 branch<br/>實作]
  C2 --> G[Gemini review<br/>留意見]
  G --> C3[Claude 修正]
  C3 --> U2[擁有者審核<br/>merge]
```

- 一個步驟一個 PR，不直接改 `main`。
- Gemini 的意見請具體指出檔案與段落，並分成「必改 / 建議 / 疑問」三級，方便 Claude 整理。
- 有爭議的決策以擁有者為準；Claude 會把各方意見整理成選項給擁有者決定。

## 3. 已定決策（請以此為基準 review）

### 3.1 roadmap 架構：三層 + 先修

```mermaid
flowchart TB
  F["Foundations（先修）<br/>程式語言、統計、演算法"]
  SD["System design（概念層）<br/>為什麼選：決策與取捨"]
  subgraph T["技術主線：比較、成本、結果驗證"]
    direction LR
    D[Data] --> M[Model] --> A[Agent] --> APP[App design]
  end
  INFRA["Infra / DevOps（平台層）<br/>怎麼跑：container、k8s、監控"]
  F --> T
  SD -.-> T
  T -.-> INFRA
```

| 層 | 資料夾 | 內容 | 筆記重點 |
|---|---|---|---|
| Foundations | `foundations/` | 程式語言、統計、演算法、開發工具 | 先修知識 |
| 概念層 | `system_design/` | 微服務 vs 元件串接、DB 選型、一致性 / 可用性 / 持久性、cache、queue、通訊協定選擇 | 情境 → 選項 → 取捨 |
| 技術主線 | `data/` → `model/` → `agent/` → `app_design/` | 技術比較、成本、結果驗證 | 用什麼、效果如何 |
| 平台層 | `infra/` | container、k8s、CI/CD、監控、IaC、media server（之後可分出 mlops） | 怎麼跑起來 |

**為什麼這樣分（擁有者明確要求，請勿合併）：**
- **概念層和技術主線分開**：概念層只講「為什麼選」（例：微服務的好壞、PostgreSQL vs MySQL 的 schema 決策）；技術主線講「用什麼、成本、驗證結果」（例：各家 ASR 的準確率、延遲、價格）。
- **概念層和平台層分開**：主流 roadmap（roadmap.sh 的 System Design 與 DevOps 是兩張圖；System Design Primer 只談概念取捨）都這樣分。交集（如監控）拆成一對互相連結的筆記：`system_design/observability.md`（觀測什麼、SLO）↔ `infra/prometheus-grafana.md`（工具、架設、成本）。
- **app design 獨立成一條主線**：同一類應用在不同時代設計差很多（早期單一 ASR 模型的終端應用 vs 現在的 agent、human-in-the-loop）。app design 只寫「依場景（資源、準確率、延遲）組合元件」，元件本身連回各主線。例：`app_design/voice-agent.md` 連到 `model/speech/asr-service.md`、`agent/…`、`system_design/microservices.md`。

### 3.2 各主線節點

**Data**

```mermaid
flowchart LR
  G[取得] --> I["攝取<br/>batch / stream / 增量"] --> C[清理] --> X[轉換] --> V["驗證<br/>品質、授權"] --> L[標記] --> S[儲存與提供]
  X --> XS["structured<br/>schema、SQL"]
  X --> XU[unstructured]
  XU --> U1["文件 → OCR"]
  XU --> U2["音訊 → STT"]
  XU --> U3["影像 / 影音串流<br/>轉封裝、轉碼、切段"]
```

- 影音串流從「取得 / 攝取」就分岔（RTSP 拉流、RTMP / SRT 推流、HLS 存檔）。
- 儲存與提供接概念層的 availability / durability。
- 「增量」與概念層的 data flow 互相連結。

**Model**：兩個維度
- 典範（主幹，依時代）：傳統 ML（樹模型、SVM、協同過濾）→ 神經網路（CNN、RNN、Transformer）→ 基礎模型 / LLM
- 任務家族（分支）：語音（STT / TTS）、視覺（OCR、偵測、追蹤）、排序（推薦、retrieval、rerank）、文字（NLP、LLM）、生成（影像）
- 共用生命週期：訓練 / 微調 → 評估 → 部署（量化、地端 serving）

**Agent**：基礎（tool use、規劃、記憶）→ 協定（MCP、A2A）→ harness / 框架（Claude Code、pi、smolagents、Hermes、LangGraph）→ 多 agent → 驗證（軌跡評估、benchmark、回歸測試）→ 管理與治理（tracing、權限與沙箱、guardrails、成本）

**App design**：單一模型終端應用（ASR 聽寫、OCR 掃描）→ 管線式應用（RAG、搜尋 + rerank）→ agent 應用（語音 agent、human-in-the-loop、審核流程）

### 3.3 筆記規則

- 一個節點 = 一篇筆記。frontmatter：

  ```yaml
  ---
  title: ASR 微服務
  track: model          # foundations / system_design / data / model / agent / app_design / infra / cases
  stage: speech         # 該主線內的階段或分支
  type: tech            # concept / tech / scene / case
  prereq: [audio-basics]  # 決定 roadmap 順序
  status: draft         # draft / learning / mastered
  tags: [asr, microservice]
  sources: []
  ---
  ```

- `prereq` 決定 roadmap 順序（每條主線的 index 用 Mermaid 畫）；`[[wikilink]]` 形成知識圖譜。
- 四種模板：**concept**（情境 → 選項 → 取捨 → 何時選）、**tech**（比較表、成本、驗證方式）、**scene**（限制條件 → 元件組合 → 設定）、**case**（之後才加，連回用到的節點）。
- 一份混合多層的舊整理要按層拆開。例：影音串流整理拆成 `system_design/streaming-protocols.md`、`data/media/formats-and-ingest.md`、`infra/media-server.md`、`app_design/camera-web-monitoring.md`。

### 3.4 範圍

- **收**：工程、協定、影音 / 文字處理、agent、model、軟體架構。
- **不收**：小說創作、房價、投資、旅遊等私人內容。
- **職缺與個人資訊一律不進這個 repo**（含去識別化版本）。求職、職缺、履歷、個人經歷等內容由擁有者另用 private repo 管理。
- `index.md` 的 AI 工程技能地圖重寫成純技能版本，不含任何職缺或公司資訊。
- **專案知識先不放**，之後以 `cases/` 加入；案例只寫技術情境與做法，不含公司、客戶、個人資訊。
- 這是公開 repo：任何 PR 若出現個人或職缺資訊，視為「必改」。

### 3.5 網站技術

- **Quartz v4**：[Quartz v4](https://quartz.jzhao.xyz/) 是開源的靜態網站產生器：把一個資料夾的 Markdown 筆記轉成網站，支援 `[[wikilink]]` 互連，內建知識圖譜視圖、反向連結（backlinks）、全文搜尋與 Mermaid 圖表。本 repo 用它把筆記建成網站，透過 GitHub Actions 部署到 GitHub Pages。
- GitHub Actions 部署，Pages source 設為 GitHub Actions（尚未設定）。

## 4. repo 現況（2026-12-25，`main` @ `cd28c78`）

repo 尚未開始重構，以下是現有 67 個檔案的去向：

| 現有 | 內容 | 去向 |
|---|---|---|
| `languages/python`、`cplusplus`、`markdown`、`bash/`（awk、curl、shell、vim） | 語言與工具 | foundations |
| `languages/sql/` | SQL、PostgreSQL | foundations（連到 system_design 的 DB 選型） |
| `languages/bash/ffmpeg.md` | FFmpeg | data/media |
| `statistics/` | 統計 ch1–ch7 | foundations |
| `machine_learning/speech/`、`solutions/speech.md` | Kaldi、diarization、傳統 ASR | model/speech |
| `machine_learning/vision/`、`solutions/vision.md` | 偵測、追蹤、optical flow | model/vision |
| `machine_learning/NLP/` | TF-IDF → SVM → LSTM → BERT | model/text |
| `machine_learning/models.md`、`papers.md` | 模型與論文連結 | model |
| `machine_learning/datasets.md`、`speech/datasets.md` | 資料集 | data/取得 |
| `machine_learning/nvidia/` | TAO、DeepStream | infra/mlops（DeepStream 連 app_design） |
| `machine_learning/google_colab`、`kaggle_try` | 環境、競賽 | foundations |
| `workplace/docker`、`linux`、`jetson`、`windows/wsl`、`README` | 容器、系統、邊緣裝置 | infra |
| `workplace/git`、`vscode`、`conda`、`encode.md` | 開發工具、字元編碼 | foundations |
| `solutions/keycloak.md` | 身分驗證 | infra（概念連 system_design auth） |
| `career_development/README.md` | 程式 / 設計 / 開發概念索引 | 拆入 system_design 與 foundations |
| `career_development/interview_practice/` + `leetcode` submodule | 刷題 | foundations/algorithms；submodule 改外部連結 |
| `career_development/job_positions.md`、`position_division.md`、`resources/data_job_*`（3 張圖） | 職缺、職位分工 | **移出此 repo**（擁有者備份到 private repo 後刪除） |
| `resources/*.png` 其他 | 圖片 | 跟著所屬筆記搬 |
| `README.md` 連結清單 | 外部 repo 書籤 | resources |

另有一批**整理在 Claude 端、尚未進 repo** 的初稿（Gemini 看不到原檔，會由 Claude 轉成 Markdown 放進 PR）：

- system_design：系統設計概念、軟體架構師準備、架構與 C4（剝除專案內容）、資料庫型態比較、大數據平台比較、用戶識別與防刷、串流協定選擇
- data：影音格式與收錄、資料授權與內容保護
- model：地端 LLM 部署比較、本地模型比較、本機影像生成（sd.cpp）
- agent：AI Agent roadmap、harness 比較（Hermes / pi / Claude Code / smolagents）、權限與沙箱
- infra：media server（MediaMTX、FFmpeg）
- app_design：攝影機畫面上網頁

## 5. 步驟與進度

| 步驟 | 內容 | 狀態 |
|---|---|---|
| 0 | 規劃與架構定案 | ✅ 完成（見 issue #1 留言） |
| 0.5 | Claude / Gemini 的 GitHub 權限打通、本交接文件、Gemini 設定檔 | 🔄 進行中（Claude 已可 push；Gemini 設定中） |
| 1 | Quartz v4 + GitHub Actions 部署 | ⏳ |
| 2 | 重構 repo（`content/` 結構、舊檔搬移、模板） | ⏳ |
| 3 | `index.md` 與各主線 roadmap、匯入初稿 | ⏳ |
| 4 | 補齊 prereq 與 wikilink、上線 | ⏳ |

## 6. 未決事項

1. Quartz 放在 repo 根目錄（筆記在 `content/`）還是另開子資料夾？Claude 傾向根目錄，維持 Quartz 預設結構、升級較簡單。
2. 職缺檔刪除後仍留在 git 歷史裡。若要徹底移除，需要改寫歷史並 force push（不可逆，由擁有者決定）。
3. `cases/` 的去識別化標準：具體到什麼程度算「不含個人資訊」，待擁有者確認。
4. Gemini 的初步意見尚未併入本文件（待擁有者提供後整理）。

## 7. 請 Gemini 優先 review 的點

1. **架構**：三層 + 先修的切法有沒有缺口或重疊？某主題該放哪層不清楚的，請舉例。
2. **節點清單**：對 AI Engineer 來說，各主線有沒有漏掉的重要節點？
3. **筆記規則**：frontmatter 欄位與四種模板是否足以支撐 roadmap 和圖譜？
4. **技術選型**：Quartz v4 是否適合（中文搜尋、Mermaid、GitHub Pages）？
5. **執行順序**：步驟 1–4 的拆法和 PR 粒度是否合理？
6. **隱私**：每次 review 都檢查有沒有個人、職缺、公司或客戶資訊進到 repo。

## 8. 參考

- Joe Reis & Matt Housley,《Fundamentals of Data Engineering》（data lifecycle）
- Martin Kleppmann,《Designing Data-Intensive Applications》（概念層骨架）
- Chip Huyen,《AI Engineering》（model / app design）
- [roadmap.sh](https://roadmap.sh)：AI Engineer、System Design、DevOps 分圖
- [System Design Primer](https://github.com/donnemartin/system-design-primer)
- [Quartz](https://quartz.jzhao.xyz/)
