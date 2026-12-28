// 互動頁共用：同步深淺色、嵌入時自動調整高度、從筆記讀表格。
const root = document.documentElement
const framed = window.parent !== window
if (framed) root.classList.add("framed")

function syncTheme() {
  const site = framed
    ? parent.document.documentElement.getAttribute("saved-theme")
    : localStorage.getItem("theme")
  root.dataset.theme = site ?? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
}
syncTheme()

if (framed) {
  new MutationObserver(syncTheme).observe(parent.document.documentElement, {
    attributeFilter: ["saved-theme"],
  })
  new ResizeObserver(() => {
    frameElement.style.height = `${document.body.offsetHeight}px`
  }).observe(document.body)
}

/** 把字串裡的 HTML 特殊字元跳脫。 */
export const esc = (s) =>
  s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c])

/**
 * 讀取一篇筆記，讓資料只寫在筆記裡、不用在 HTML 再抄一份。
 * tables(名稱) 傳回第一欄標題是該名稱的所有表格，每列是以欄名為鍵的儲存格元素。
 */
export async function readNote(path) {
  const url = new URL(`../../${path}`, location.href)
  const res = await fetch(url)
  if (!res.ok) throw new Error(`讀不到筆記 ${path}（${res.status}）`)
  const doc = new DOMParser().parseFromString(await res.text(), "text/html")
  const article = doc.querySelector("article")
  for (const a of article.querySelectorAll("a[href]")) {
    a.href = new URL(a.getAttribute("href"), url).href
    a.target = "_top"
  }
  const text = (el) => el.textContent.trim()
  return {
    article,
    tables(name) {
      const found = [...article.querySelectorAll("table")].filter(
        (t) => text(t.querySelector("th")) === name,
      )
      if (!found.length) throw new Error(`筆記 ${path} 裡找不到第一欄是「${name}」的表格`)
      return found.map((t) => {
        const heads = [...t.querySelectorAll("thead th")].map(text)
        const rows = [...t.querySelectorAll("tbody tr")].map((tr) =>
          Object.fromEntries([...tr.children].map((td, i) => [heads[i], td])),
        )
        return { heads, rows }
      })
    },
  }
}

/** 執行頁面；失敗時顯示原因，並請讀者看筆記裡的表格。 */
export async function run(main) {
  try {
    await main()
  } catch (err) {
    const box = document.createElement("p")
    box.className = "error"
    box.textContent = `互動內容載入失敗，請看筆記裡的完整表格。（${err.message}）`
    document.querySelector("main").replaceChildren(box)
    throw err
  }
}
