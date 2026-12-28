---
title: "Learning 網站重構: 過程與學到的事"
track: lab
stage: 研究中
type: case
prereq: [foundations/tools/git, foundations/tools/markdown]
status: draft
tags: [quartz, ai-collaboration, github-pages, knowledge-graph]
sources:
  - https://quartz.jzhao.xyz/
  - https://github.com/cyhkelvin/Learning/issues/6
---

這個網站原本是零散的學習筆記與連結清單，後來重構成 roadmap 加知識圖譜。這篇記錄過程與學到的事，會持續補充。

## 分工

| 角色 | 負責 |
|---|---|
| 擁有者 | 決定方向、審核、合併 |
| Claude | 規劃、寫程式與筆記、開 PR |
| Gemini | 在 GitHub 上審查與留意見（目前暫停） |

## 時間線（2026 年 12 月）

1. 先討論架構，把結論寫在 issue，再寫一份交接文件，讓另一個 AI 不必重看整段對話
2. 建立網站：repo 只放筆記與設定，網站工具在建置時才下載
3. 測試讓 Gemini 自動審查 PR
4. 搬移舊筆記、匯入整理好的初稿、補上連結

## 學到的事

| 主題 | 發生什麼事 | 之後的做法 |
|---|---|---|
| PR 拆太細 | 一個小步驟就開一個 PR，審核的人很難看出全貌 | 一個子項目一個 PR，後續修正推到同一個 |
| PR 說明 | 一開始寫給工程師看，看不出合併後會怎樣 | 先寫「做什麼、上線後看到什麼、怎麼確認」，技術細節放最後 |
| 自動審查的額度 | 免費方案每分鐘只能呼叫幾次，完整審查容易失敗 | 改成在留言呼叫時才執行 |
| 動手前的確認 | AI 做了沒預期的動作 | 先列出要改什麼、會觸發什麼；規則寫進 repo，換一個 AI 也適用 |
| 隱私 | 公開 repo 混有個人資料 | 規則寫明不收，每次提交前都檢查 |
| 內容格式 | 整理好的網頁直接放進來，搜尋不到也不進圖譜 | 一律改寫成 Markdown，圖用 Mermaid |

## 架構的取捨

- **概念和平台分開**：[[system_design/index|System design]] 只講為什麼選，[[infra/index|Infra]] 講怎麼跑
- **一個節點一篇筆記**：一份整理若混了好幾層，就拆開再互相連結。例如影音串流拆成 [[system_design/streaming-protocols|協定選擇]]、[[data/media/formats-and-ingest|格式與收錄]]、[[infra/media-server|伺服器架設]]、[[app_design/camera-web-monitoring|應用場景]]
- **研究中的內容另外放**：避免讀者把未定的結論當成答案

## 待討論

- [ ] 筆記的狀態（draft、learning、mastered）由誰、依什麼標準更新
- [ ] 多個 AI 互相審查，比一個 AI 自己檢查多找到多少問題
- [ ] 尋找能改善外觀與知識架構的 skill，見 [[lab/skill-selection|Skill 選用]]
