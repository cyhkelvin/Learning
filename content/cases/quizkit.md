---
title: quizkit：把題庫變成離線刷題網頁
track: cases
stage: 工具
type: case
prereq: [foundations/software-engineering]
status: draft
tags: [cli, react, json-schema, offline, testing]
sources:
  - https://github.com/cyhkelvin/quizkit
---

[quizkit](https://github.com/cyhkelvin/quizkit) 是一個開源小工具：輸入題庫 JSON，輸出手機也能用的刷題網頁。這篇依公開的程式碼整理它的設計。

## 情境與限制

- 題庫會一直增加，不同人想放不同的題庫
- 要能離線使用，不想架伺服器或資料庫
- 有些題庫有著作權，不能放在公開 repo

## 做法

```mermaid
flowchart LR
  CSV["CSV 試算表"] -->|"import-csv"| J["題庫 JSON"]
  S["JSON Schema"] --> V{"validate"}
  J --> V
  V -->|"通過"| B["build"]
  P["私有題庫資料夾<br/>不進版控"] -.-> V
  A["React 網頁程式"] --> B
  B --> H["單一 HTML<br/>題庫與圖片都在裡面"]
  H <-->|"匯出／匯入"| PG["進度 JSON"]
```

| 需求 | 選擇 | 好處 | 代價 |
|---|---|---|---|
| 內容與程式分開 | 一份題庫一個 JSON | 加題庫不用改程式 | 要自己維護格式 |
| 避免格式寫錯 | JSON Schema，不允許未定義的欄位 | 欄位打錯字時馬上報錯 | 新增欄位要先改規格 |
| 離線使用 | 用 esbuild 打包成單一 HTML | 一個檔案就能傳給別人 | 題庫與圖片越多，檔案越大 |
| 不架後端 | 進度存在瀏覽器，用 JSON 匯出與匯入 | 沒有帳號與伺服器成本 | 換裝置要手動搬 |
| 私有內容 | 放在 `banks/private-*/`，由 `.gitignore` 排除 | 公開與私有題庫可一起建置 | 建置出來的 HTML 含私有題目，不能公開分享 |

## 驗證方式

- 命令列工具與進度處理各有測試，用 Node.js 內建的測試功能執行
- `validate` 在建置前檢查所有題庫

## 學到的事

1. **把資料格式當成介面**：格式先定好，匯入工具、檢查工具與網頁可以各自修改
2. **題號不能重編**：進度依題號記錄，改版時重新編號會讓舊進度對錯題目
3. **先問需不需要後端**：單人使用、資料量小時，靜態檔案就夠

## 連回用到的節點

- [[foundations/software-engineering|軟體工程基礎]]：模組切分與測試
- [[foundations/tools/git|Git 與 GitHub]]：用 `.gitignore` 排除私有內容
- [[system_design/architecture-process|架構設計的思考步驟]]：從限制條件推出選擇
- [[data/storage-layers|資料分類與儲存]]：檔案與資料庫的取捨
