---
name: concept-diagram
description: 把一個技術概念畫成一張看得懂的 SVG 圖解（流程、前後對比、組成、機制）。使用者要「概念圖」「圖解」「像 ByteByteGo 那樣的圖」，或筆記裡有一段抽象機制需要圖時使用。數據圖表與單純的節點連線圖不適用。
---

# 概念圖

一張圖只回答一個問題。讀者看 10 秒，要能說出答案。

## 步驟

### 1. 先判斷要不要畫 SVG

| 內容 | 用什麼 |
|---|---|
| 只有「誰連到誰」、先後順序、狀態轉換 | Mermaid，不要用這個 skill |
| 逐項比較的文字 | 表格 |
| 數字的趨勢或分布 | 圖表 |
| 大小、數量、位置、前後差異**本身就是重點** | 這個 skill |

### 2. 寫下三句話，再動筆

- **問題**：這張圖回答什麼？（一句，寫不出來就先不要畫）
- **答案**：讀者看完要記得什麼？（一句，會成為標題）
- **看得見的差別**：什麼東西變多、變少、變大、換位置？（這決定構圖）

事實與數字先查證。算得出來的數字要自己算一次；示意的大小要在圖上註明「示意」。

### 3. 選一種構圖

| 答案的形狀 | 構圖 | 例子 |
|---|---|---|
| A 比 B 好在哪 | 左右並排，兩邊畫同樣的東西，只有一處不同 | 串接 3 × 4 變成 3 ＋ 4 |
| 先做什麼、再做什麼 | 由左到右，步驟編號 ①②③ | 一個請求的旅程 |
| 裡面有什麼、誰最大 | 一條或一塊，依比例切開 | Context 的組成 |
| 為什麼會這樣 | 兩個階段共用中間的一樣東西 | Prefill 與 decode 共用 KV cache |

不要混用兩種以上。放不進去就拆成兩張。

### 4. 畫

**內容**
- 標題寫結論或問題，不要只寫名詞：「MCP 把 3 × 4 個串接變成 3 ＋ 4 個」，而不是「MCP 架構」
- 主要方塊 3–7 個（重複的小格不算），每個方塊最多兩行字
- 用具體的例子（「今天天氣真好」），不要用 Token A、Token B
- 編號只用在真的有先後的步驟，最多 6 個
- 圖的下方最多一句話：代價或限制

**版面**
- `viewBox="0 0 960 高"`，高 380–500；橫的，不要長條
- 邊界 32px，方塊間隔至少 16px，箭頭至少 24px 長
- 線不穿過文字與方塊；轉彎用直角；箭頭指向資料流動的方向

**文字**
- 最小 17px，內文 18、小標 20、標題 26。放進 720px 寬的網頁後會縮成四分之三
- 字型 `"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif`。每台電腦字寬不同，方塊左右各留 8px 以上
- 不用外部字型，網頁以圖片載入 SVG 時讀不到

**顏色**：顏色代表意思，同一張圖裡不能換意思

| 角色 | 線 | 底 |
|---|---|---|
| 輸入、原本就有的 | `#2f6fde` | `#e8f0fe` |
| 這張圖的重點、會變動的 | `#c9620a` | `#fdeedd` |
| 保存下來的、改善後的 | `#0f7f74` | `#e0f4f1` |
| 中性 | `#8a97a8` | `#f1f4f8` |

- 文字 `#1f2a37`，次要文字 `#5b6776`
- 底層放不透明的白色圓角矩形，深色模式才看得清楚
- 不能只靠顏色分辨：配合文字、實線與虛線
- 不用漸層、陰影、裝飾圖示

**檔案**
- 一張圖一個 `.svg`，放在該篇筆記同一層的 `images/`
- 要有 `<title>` 與 `<desc>`；嵌入時寫完整的替代文字，看不到圖的人也能懂
- 圖都由自己畫。可以參考別人怎麼**安排資訊**，不可以描圖、照抄版面或使用對方的圖示與標誌

### 5. 檢查

把下面存成 `check.js`，用 `node check.js 圖.svg` 執行（需要 Playwright）。它會找出超出畫布、超出外框、重疊與太小的文字，並截圖。

```js
const { chromium } = require('playwright')
const fs = require('fs')
;(async () => {
  const browser = await chromium.launch()
  let bad = 0
  for (const file of process.argv.slice(2)) {
    const page = await browser.newPage({ viewport: { width: 960, height: 520 } })
    await page.setContent('<body style="margin:0;background:#161618">' + fs.readFileSync(file, 'utf8'))
    const problems = await page.evaluate(() => {
      const out = []
      const canvas = document.querySelector('svg').viewBox.baseVal
      const texts = [...document.querySelectorAll('text')].map((el) => {
        const b = el.getBBox()
        // 去掉行高的空白，只留字的範圍
        return { s: el.textContent, size: parseFloat(getComputedStyle(el).fontSize),
          x: b.x, r: b.x + b.width, y: b.y + b.height * 0.2, b: b.y + b.height * 0.85 }
      })
      const boxes = [...document.querySelectorAll('rect')].map((el) => el.getBBox())
      texts.forEach((t, i) => {
        if (t.size < 17) out.push('字太小：' + t.s)
        if (t.x < 8 || t.r > canvas.width - 8 || t.b > canvas.height - 8) out.push('超出畫布：' + t.s)
        const cx = (t.x + t.r) / 2, cy = (t.y + t.b) / 2
        const box = boxes
          .filter((b) => cx > b.x && cx < b.x + b.width && cy > b.y && cy < b.y + b.height)
          .sort((a, b) => a.width * a.height - b.width * b.height)[0]
        if (box && (t.x < box.x + 4 || t.r > box.x + box.width - 4)) out.push('超出外框：' + t.s)
        for (const u of texts.slice(i + 1))
          if (t.x < u.r && u.x < t.r && t.y < u.b && u.y < t.b) out.push('文字重疊：' + t.s + '／' + u.s)
      })
      return out
    })
    console.log(file, problems.length ? problems : 'OK')
    bad += problems.length
    await page.locator('svg').screenshot({ path: file.replace(/\.svg$/, '.check.png') })
    await page.close()
  }
  await browser.close()
  process.exit(bad ? 1 : 0)
})()
```

程式檢查不到線有沒有穿過文字、箭頭方向對不對，所以**一定要打開截圖看**：

- 遮住標題，還看得出重點嗎？
- 第一眼看到的，是不是重點色的那一塊？
- 圖上的數字、步驟和內文一致嗎？
- 刪掉任何一個方塊，意思會不會少？不會就刪掉

修好再看一次。看完刪掉 `.check.png`，不要提交。

### 6. 交付

附上圖，用一句話說明它回答什麼問題，並列出圖中簡化或省略的地方。
