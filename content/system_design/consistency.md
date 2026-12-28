---
title: "一致性與可用性: ACID、BASE、CAP"
track: system_design
stage: 資料
type: concept
prereq: [system_design/databases]
status: draft
tags: [acid, cap, transaction, isolation]
sources: []
---

資料錯一筆的代價有多高，決定要不要為一致性付出延遲與可用性。各資料庫的實際支援程度見 [[system_design/databases|資料庫型態比較]]。

## 概念

| 概念 | 一句話 | 例子 |
| --- | --- | --- |
| ACID | 交易的四個保證：原子性、一致性、隔離性、持久性 | 轉帳的扣款和入帳全成或全敗 |
| BASE | 基本可用、軟狀態、最終一致，許多分散式 NoSQL 的取向 | 按讚數晚幾秒更新沒關係 |
| CAP | 發生網路分割（P）時，只能在一致性（C）與可用性（A）之間擇一 | 帳戶餘額選 C；購物車選 A |
| PACELC | 沒有分割時，也要在延遲（L）與一致性（C）之間取捨 | 讀副本快但可能讀到舊資料 |

**常見誤解**：CAP 不是「三選二」。分散式系統一定要容忍網路分割，所以真正的選擇只在分割發生時：拒絕請求保一致，或照常回應但可能不一致。

## 選項: HBase 與 Cassandra 的不同取向

兩者都是寬欄式資料庫，適合大量寫入，但在 CAP 上選了不同邊。

| 面向 | HBase | Cassandra |
|---|---|---|
| 出身 | 仿 Google Bigtable，建在 HDFS 上 | Facebook 開源，融合 Dynamo 的分散式設計與 Bigtable 的資料模型 |
| 架構 | 主從：HMaster 管理，RegionServer 服務資料；依賴 ZooKeeper | 無主節點：所有節點對等，用一致性雜湊分配資料 |
| CAP 傾向 | 偏 CP：強一致 | 偏 AP：可調一致性（ONE、QUORUM、ALL） |
| 適合 | 已有 Hadoop、需要對海量資料隨機讀寫 | 寫入量極大、跨資料中心、不能停機 |
| 建模重點 | row key 決定效能，避免熱點 | 依查詢建表，partition key 決定分散 |

## 跨服務的一致性

- 多數業務用**最終一致**就夠；畫面上標示資料更新時間
- 跨服務流程用 **Saga**：每一步都有對應的補償動作
- **Outbox**：把「要發的事件」和業務資料寫在同一個交易，再由另一個程式送出，避免資料寫了、訊息沒送
- 寫入操作帶**冪等 key**，重試不會重複執行；訊息重複的處理見 [[system_design/message-queue|訊息佇列]]

## 何時選

| 情況 | 選擇 |
|---|---|
| 金額、庫存、權限 | 強一致，放關聯式資料庫的交易裡 |
| 按讚數、瀏覽數、推薦 | 最終一致，換取延遲與可用性 |
| 使用者剛寫入就要看到 | 該頁面讀主節點，其他頁面讀副本 |

## 概念自測

> [!question]- 什麼是 ACID？各舉一個例子。
> Atomicity：轉帳的扣款和入帳全成或全敗，靠 WAL／undo log 與回滾。Consistency：交易前後都滿足約束（外鍵、CHECK、餘額不為負）。Isolation：並行交易互不干擾，靠 MVCC、鎖與隔離等級。Durability：commit 之後斷電也不遺失，靠 WAL／redo log 寫入磁碟。

> [!question]- CAP 定理是什麼？實務上怎麼取捨？
> 分散式系統發生網路分割時，只能在一致性（拒絕請求，避免讀到舊資料）和可用性（照常回應，但可能是舊資料）之間擇一。帳戶餘額偏 CP；購物車、按讚數偏 AP。PACELC 補充：沒有分割時也要在延遲與一致性之間取捨，例如讀副本延遲較低但可能讀到舊值。

> [!question]- 交易隔離等級有哪些？分別解決什麼問題？
> 髒讀：讀到別人未 commit 的資料。不可重複讀：同一列讀兩次結果不同。幻讀：同條件查詢多出新列。Read Uncommitted → Read Committed → Repeatable Read → Serializable 逐級排除。PostgreSQL 預設 Read Committed；MySQL InnoDB 預設 Repeatable Read，並用 next-key lock 在鎖定讀取時防幻讀。兩者都用 MVCC 讓一般讀取不擋寫入。

> [!question]- 樂觀鎖和悲觀鎖怎麼選？
> 悲觀鎖：先鎖再改，例如 SELECT … FOR UPDATE，適合衝突頻繁的情境（搶票），代價是等待與死鎖風險。樂觀鎖：不先鎖，更新時檢查版本號，例如 UPDATE … SET …, version=version+1 WHERE id=? AND version=?，影響 0 列就重試，適合衝突少的情境。扣庫存也可以用 UPDATE … SET stock=stock-1 WHERE id=? AND stock>0 一步完成。
