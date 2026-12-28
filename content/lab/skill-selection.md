---
title: "Skill 選用: 抽象概念要用哪種方式呈現"
track: lab
stage: 研究中
type: concept
prereq: [agent/harness-comparison]
status: draft
tags: [agent-skills, diagram, mermaid, excalidraw, evaluation]
sources:
  - https://mermaid.js.org/
  - https://excalidraw.com/
  - https://jsoncanvas.org/
  - https://github.com/anthropics/skills/tree/main/skills/frontend-design
  - https://github.com/pbakaus/impeccable
  - https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines
---

想讓 AI 把一段抽象內容變成好懂的圖，網路上有很多 skill 可以裝。直接裝來試很容易被漂亮的範例誤導，所以先定義「要什麼」，再比較。

## 步驟

1. **先決定目標長相**：找一張理想的成品，或自己描述
2. **拆成特徵**：例如「有分層」「有因果箭頭」「一眼看出重點」，每個都能判斷有或沒有
3. **分清楚問題在哪一層**

```mermaid
flowchart LR
  I["輸入<br/>原始內容"] --> S["結構<br/>抽出概念與關係"] --> A["論點<br/>這張圖要說什麼"] --> V["視覺<br/>怎麼畫"]
```

4. **用同一份輸入試做**，不看品牌、只看成品
5. **逐項評分**：✓ 有、△ 部分、✗ 沒有
6. **通過後才做安全檢查**，見 [[agent/permissions-and-sandbox|權限與沙箱]]

## 目前的發現

| 比較 | 結果 | 學到什麼 |
|---|---|---|
| 三個「萃取重點」類 skill | 8 個特徵都是 0 個 ✓ | 它們解決的是結構層，不是視覺層；選錯層再好也沒用 |
| 兩個作圖 skill 的盲測 | baoyu-diagram 4 ✓ 4 △；diagram-design 2 ✓ 5 △ 1 ✗ | 差距沒有宣傳圖看起來那麼大 |
| 更早的一輪評分 | 8/8 與 7/8，**作廢** | 測試時把標準答案放進了輸入，分數沒有意義 |

最重要的教訓是**盲測**：產圖的那一方不能看到評分標準與目標圖。每組只試了一次，結果還不能當定論。

## 改善網站外觀的 skill

2026-12-26 調整這個網站的版面時，讀過三個候選 skill 的內容。做法是把規則當檢查清單對照截圖，沒有安裝，也沒有執行它們的程式；沒有做盲測，所以只能說明「哪些規則用得上」，不能比較誰做得比較好。

| skill | 授權 | 適合這個網站嗎 | 用上的規則 |
|---|---|---|---|
| impeccable | Apache-2.0 | 較適合：有專門給閱讀型網站的規則 | 標題上方的空白要比下方大、字重要分得出層級、文字對比至少 4.5:1 |
| frontend-design | Apache-2.0 | 部分適合：重點是做出有特色的新頁面 | 裝飾要克制；分隔線要用來表達結構 |
| web-design-guidelines | MIT | 部分適合：多數規則針對表單與互動 | 長內容要有處理方式，例如寬表格左右滑動 |

結論：目前不需要安裝。網站的外觀由 Quartz 產生，要改的只有一個樣式檔，對照清單就夠了。中文行距、標題斷行這類問題，三個 skill 都沒有具體的規則（impeccable 只提醒要用中日韓文字測試），要自己看截圖判斷。

## 三種圖的格式

| 格式 | 優點 | 缺點 | 適合 |
|---|---|---|---|
| Mermaid | 純文字、可版本控管、GitHub 與 Obsidian 直接顯示 | 排版不能細調 | 筆記、文件、這個網站 |
| Excalidraw | 手動排版、手繪風格 | 改動不容易看出差異 | 簡報、討論 |
| JSON Canvas | 自由擺放筆記與圖片 | 主要在 Obsidian 使用 | 個人整理、發想 |

這個網站選 Mermaid，因為圖和文字放在同一個檔案，改了什麼一目了然。

## 人在流程中的位置

- **第一階段**：每一步都由人看過（human in the loop）
- **第二階段**：評分標準穩定後，AI 自己產圖、自己初評，人只看有爭議的
- **第三階段**：人定目標與抽查，不逐張看（human on the loop）

能不能往下一階段走，看評分標準是否可靠，而不是看 AI 產圖的速度。

## 待研究

- [ ] 自己寫的[[lab/concept-diagram-skill|概念圖 skill]]也用同一套方法盲測
- [ ] 每組至少試三次，看結果穩不穩定
- [ ] 換一份不同類型的內容，確認結論仍然成立
- [ ] 找整理知識架構與維運用的 skill，見 [issue #18](https://github.com/cyhkelvin/Learning/issues/18)

架構圖的畫法原則見 [[system_design/c4-model|C4 模型]]。
