---
name: check-notes
description: 檢查 content/ 的筆記有沒有壞連結、漏欄位、孤立頁面與不該公開的資訊。新增、修改、改名或刪除筆記後，以及開 PR 之前使用。
---

# 檢查筆記

1. 在 repo 根目錄執行：

   ```bash
   python3 .claude/skills/check-notes/check_notes.py
   ```

2. 修好這次改動造成的問題，再跑一次。原本就有的問題只回報，不順手改。
3. 程式看不懂語意，所以自己讀一遍這次的 diff，確認沒有個人經歷、求職、公司或客戶名稱、居住地。有疑慮就停下來問，不要在 PR 或 issue 寫出那段內容。
4. 回報一行：檢查幾篇、修了什麼、還剩什麼。

規則的依據是 `CLAUDE.md` 的「寫筆記」。規則改了，`check_notes.py` 要一起改。
