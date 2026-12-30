# 版型：什麼內容用什麼呈現

表格只適合「多個項目 × 多個相同欄位，而且每格很短」。其他內容先看下表。

| 內容 | 用什麼 | 實例 |
|---|---|---|
| 幾個選項、入口，各自要說幾句話 | 卡片 `cards` | [快取策略](../content/system_design/caching.md)、[首頁](../content/index.md) |
| 有先後順序的做法 | 步驟 `steps` | [RAG](../content/app_design/rag.md) 的設定順序 |
| 依日期排列的事件 | 時間軸 `timeline` | [Agent roadmap](../content/agent/roadmap.md) 的附錄 |
| 三到五個最該記得的數字 | 重點數字 `stats` | [Agent 框架比較](../content/agent/harness-comparison.md) 的實測 |
| 誰連到誰、流程 | Mermaid | 各層的 `index.md` |
| 大小、數量、前後差異是重點 | SVG 概念圖 | skill `concept-diagram` |
| 表格大到要左右捲，或讀者需要自己挑選、切換 | 互動頁（HTML） | RAG 八種架構、框架能力對照 |

一篇不必用滿。同一段內容只用一種呈現。

## 寫在筆記裡的版型

把一般的 Markdown 清單包在外框裡，外框前後與內側都要**空一行**，否則清單不會被解析。裡面照常使用 `[[連結]]`，直線不用跳脫。樣式在 `quartz/styles/custom.scss` 的「筆記版型」。

**卡片**：第一層粗體是卡片標題，第二層粗體是小標。只有一兩句話時，可以在標題後用 `<br>` 換行，不寫第二層。

```markdown
<div class="cards">

- **Cache-aside**（最常用）
  - **優點** 簡單，快取掛了系統仍可運作
  - **缺點** 第一次讀一定 miss
- **Write-back**
  - **優點** 寫入最快
  - **缺點** 可能遺失資料

</div>
```

**步驟**：編號清單。

```markdown
<div class="steps">

1. 先做最簡單的版本
2. 量測，找出最弱的一段

</div>
```

**時間軸**：開頭的粗體是日期，`<br>` 之後是說明。

```markdown
<div class="timeline">

- **11/9** [事件名稱](https://example.com)<br>重點一句話

</div>
```

**重點數字**：開頭的粗體是數字，後面直接接說明。

```markdown
<div class="stats">

- **62.5%**最高平均通過率

</div>
```

## 互動頁（直接寫 HTML）

檔案放 `quartz/static/pages/`，網址是 `/Learning/static/pages/檔名`。不要放在 `content/`：Quartz 會去掉 `.html`，瀏覽器會變成下載檔案。

1. 複製 `rag-explorer.html` 開始改。共用的 `page.css` 提供和網站一致的顏色與深色模式，`page.js` 處理深淺色同步、嵌入高度與讀取筆記。
2. **資料留在筆記裡**：互動頁用 `readNote()` 讀筆記的表格，不要在 HTML 再抄一份。改內容只改筆記，站內搜尋也找得到。表格收進可展開的提示框。
3. 嵌入筆記，並提供放大連結：

   ```markdown
   <iframe class="page" src="../static/pages/檔名.html" title="這頁是什麼"></iframe>

   <a href="../static/pages/檔名.html" target="_blank" data-no-popover="true">在新分頁放大看</a>
   ```

   `../` 的數量依筆記所在的層數調整。`target="_blank"` 不能省，否則網站的換頁機制會把互動頁塞進目前的版面。
4. 改筆記表格的欄名、等級寫法（`強：說明`）或元件名稱時，要一起確認互動頁。讀不到資料時，頁面會顯示原因並請讀者看完整表格。

建置時會出現 `static/pages/… not on the site` 的提示。那是因為互動頁不是筆記，可以忽略。

不需要資料的獨立頁面（例如小工具或展示頁）也放這裡，可以不使用 `page.css` 與 `page.js`。

## 送出前檢查

- 電腦、手機寬度與深色模式各看一次，手機不能出現整頁左右捲動
- 互動元素用 `<button>` 或 `<details>`，鍵盤才能操作
- 顏色之外要有文字，不能只靠顏色分辨
