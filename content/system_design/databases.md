---
title: 資料庫型態比較
track: system_design
stage: 資料
type: concept
prereq: [foundations/sql]
status: draft
tags: [database, postgresql, mysql, mongodb, redis, elasticsearch]
sources:
  - https://www.postgresql.org/about/news/postgresql-18-released-3142/
  - https://blogs.oracle.com/mysql/mysql-9-7-lts-is-here-upgrade-and-modernize-on-a-stronger-community-edition
  - https://mongodb.com/licensing/server-side-public-license/faq
  - https://redis.io/blog/redis-8-ga/
  - https://www.elastic.co/blog/elasticsearch-is-open-source-again
---

回答「這份資料該放哪一種資料庫、為什麼」。比較五個對象，涵蓋四種型態：PostgreSQL 與 MySQL 是關聯式、MongoDB 是文件式、Redis 是記憶體鍵值、Elasticsearch 是搜尋引擎。操作指令見 [[foundations/sql|SQL 與 PostgreSQL 指令]]。

> [!info] 時間與評分
> 整理於 2026-11，版本與授權為當時的資訊。分層表的「無／弱、基本、完整、強」是定性評估，不是 benchmark。

## 一覽

|  | PostgreSQL | MySQL | MongoDB | Redis | Elasticsearch |
| --- | --- | --- | --- | --- | --- |
| **型態** | 關聯式（物件關聯式） | 關聯式 | 文件式 NoSQL | 記憶體鍵值／資料結構伺服器 | 分散式搜尋與分析引擎（基於 Lucene） |
| **維護者** | PostgreSQL Global Development Group（社群） | Oracle | MongoDB Inc. | Redis Ltd. | Elastic |
| **授權** | PostgreSQL License（寬鬆） | GPLv2 或商業授權 | SSPL（非 OSI 認可）或商業授權 | Redis 8 起可選 AGPLv3，另有 RSALv2／SSPLv1 | 2024 年起可選 AGPLv3，另有 SSPL／ELv2 |
| **主要語言** | C | C、C++ | C++ | C | Java |
| **近期版本** | 18（2025-09） | LTS：9.7（2026-04）、8.4；Innovation 改用年月版號 | 8.0 為目前主版本；8.3 快速版（2026-05） | 8.x（8.0 於 2025-05 GA） | 9.x |
| **分支／替代** | — | MariaDB | — | Valkey | OpenSearch |
| **招牌特色** | 完整 SQL、ACID、JSONB、擴充套件（pgvector、PostGIS） | 生態最廣、主從複寫成熟、簡單讀寫快 | 彈性 schema、巢狀文件、內建 sharding | 次毫秒延遲、豐富資料結構 | 全文搜尋、相關性排序、聚合、kNN 向量檢索 |
| **典型角色** | 主資料庫（system of record） | Web 應用主資料庫 | 內容、型錄、事件、使用者設定檔 | 快取、session、計數、排行榜、鎖 | 站內搜尋、log 分析（ELK）、RAG 檢索 |

**重點**：五個多半組合使用：PostgreSQL 或 MySQL 當主庫、Redis 做快取、Elasticsearch 做搜尋；MongoDB 是在資料天生是「一整包文件」時取代關聯式主庫。Redis 與 Elasticsearch 通常不是唯一資料來源。

### PostgreSQL 與 MySQL 怎麼分

| 面向 | PostgreSQL | MySQL | 設計建議 |
| --- | --- | --- | --- |
| 功能範圍 | 型別與擴充套件多（JSONB、陣列、GIS、pgvector） | 核心功能精簡，JSON、視窗函數 8.0 起支援 | 需要進階型別或擴充就選 Postgres |
| 預設隔離等級 | Read Committed | Repeatable Read（InnoDB） | 不同預設值會遇到不同的並行異常 |
| 儲存結構 | heap 表＋獨立索引；更新產生新版本，需 VACUUM | 聚簇索引：資料依主鍵排序存放 | MySQL 主鍵選擇影響大，避免隨機 UUID 主鍵 |
| 複雜查詢 | planner 強，複雜 JOIN、CTE、分析查詢表現好 | 簡單主鍵查詢與高併發讀取表現好 | 報表多 → Postgres；讀多寫少的 Web → 兩者皆可 |
| 生態與人才 | 新創、資料團隊常用 | LAMP、WordPress、大型網路公司歷史包袱多 | 沿用團隊熟悉的那個，成本最低 |

**結論**：兩者都是成熟的關聯式資料庫，多數 Web 應用選哪個都可以。功能豐富度與複雜查詢選 Postgres；既有生態、簡單高併發讀取、團隊經驗選 MySQL。

### 授權

MongoDB 在 2018 年從 AGPL 改為 SSPL，OSI 不認可它是開源授權。Elasticsearch 在 2021 年從 Apache 2.0 改成 SSPL／Elastic License，AWS 因此分出 OpenSearch，2024 年 Elastic 又加入 AGPL 選項。Redis 在 2024 年改成 RSALv2／SSPLv1，社群分出 Valkey，2025 年 Redis 8 加入 AGPLv3。MySQL 社群版是 GPLv2，Postgres 授權最寬鬆。這也是 AWS 提供 OpenSearch 與 Valkey 的背景。

## 分層比較

| 層 | PostgreSQL | MySQL | MongoDB | Redis | Elasticsearch |
|---|---|---|---|---|---|
| **延遲與吞吐**<br>單次存取多快？流量上來撐不撐得住？ | 完整：磁碟為主，毫秒級；PG18 新增非同步 I/O 改善循序掃描等操作 | 完整：磁碟為主，毫秒級；InnoDB buffer pool 快取熱資料，主鍵讀寫很快 | 完整：磁碟為主，毫秒級；依 _id 或索引讀取單一文件很快 | 強：記憶體操作，次毫秒級；慢指令或大 key 會阻塞其他請求 | 完整：近即時：寫入後 refresh（預設約 1 秒）才搜得到；搜尋與聚合快 |
| **擴展與高可用**<br>資料或流量變大怎麼辦？節點掛掉怎麼辦？ | 完整：串流複寫做讀取副本；自動容錯需 Patroni 等工具；水平分片需 Citus | 完整：主從複寫成熟；Group Replication／InnoDB Cluster；分片靠 Vitess 等中介層 | 強：replica set 自動選主；內建 sharding | 完整：Sentinel 高可用；Redis Cluster 依 hash slot 分片 | 強：index 切成 shard 與 replica，原生分散；shard 數、JVM heap 調校負擔高 |
| **持久化**<br>斷電或當機後，資料還在嗎？ | 強：WAL＋checkpoint；PG18 新叢集預設開啟 data checksums | 強：InnoDB redo log＋doublewrite buffer；binlog 供複寫與時間點還原 | 強：WiredTiger＋journal；write concern 決定確認層級 | 完整：主要在記憶體；RDB 快照、AOF 日誌可選，可能遺失最近寫入 | 完整：translog 保護尚未落盤的寫入；以 snapshot 備份，索引可由主庫重建 |
| **索引**<br>怎麼讓查詢變快？支援哪些索引？ | 強：B-tree、Hash、GIN、GiST、BRIN；pgvector 提供 HNSW／IVFFlat | 完整：InnoDB 聚簇索引（依主鍵存放）＋二級索引；FULLTEXT 較陽春 | 強：單欄、複合、多鍵（陣列）、文字、地理、TTL 索引 | 基本：資料結構本身即索引（hash O(1)、sorted set O(log n)）；Query Engine 提供二級索引 | 強：倒排索引＋BM25 相關性；doc values 做聚合；dense_vector 支援 kNN |
| **交易與一致性**<br>多筆寫入能不能全成功或全失敗？ | 強：完整 ACID、MVCC；預設 Read Committed | 強：InnoDB 完整 ACID、MVCC；預設 Repeatable Read | 完整：單文件原子；4.0 起支援多文件 ACID 交易，成本較高 | 基本：單指令原子；MULTI/EXEC、Lua 批次執行，但不回滾 | 基本：單文件寫入原子；無多文件交易；用 seq_no 做樂觀並行控制 |
| **查詢能力**<br>能問多複雜的問題？ | 強：完整 SQL：JOIN、子查詢、視窗函數、CTE；擴充套件豐富 | 完整：標準 SQL、JOIN；視窗函數、CTE 8.0 起支援；進階功能比 Postgres 少 | 完整：find＋aggregation pipeline；$lookup 可跨集合但較弱 | 基本：依 key 存取為主；Query Engine 可做搜尋與聚合 | 完整：Query DSL：全文、模糊、過濾、聚合；也有 ES\|QL；JOIN 很弱 |
| **Schema 與約束**<br>誰保證資料格式正確？ | 強：型別、NOT NULL、外鍵、CHECK、UNIQUE 由資料庫強制；改 schema 需 migration | 強：型別、外鍵、UNIQUE、CHECK（8.0.16 起）；大表改欄位需 online DDL 或工具 | 基本：預設無 schema；可用 JSON Schema validation 選擇性約束 | 無／弱：無 schema，結構由應用程式約定（key 命名規則） | 基本：mapping 定義欄位型別，可 dynamic mapping；已建立欄位改型別需 reindex |
| **資料模型**<br>資料以什麼形狀儲存？ | 強：表格＋關聯；也支援 JSONB、陣列、範圍型別 | 強：表格＋關聯；支援 JSON 型別 | 強：BSON 文件，可巢狀與陣列；一個文件即一個聚合 | 完整：key → string、hash、list、set、sorted set、stream、JSON、vector set | 完整：JSON 文件存入 index，每個欄位依型別建索引 |

每一層的重點：

- **延遲與吞吐**：Redis 快一個數量級，代價是容量與耐久性；ES 寫入後約 1 秒才搜得到。
- **擴展與高可用**：需要原生水平擴展時 MongoDB、Elasticsearch 較輕鬆；關聯式多數情況讀副本就夠。
- **持久化**：Redis 與 Elasticsearch 通常不當唯一資料來源。
- **索引**：每種資料庫的索引服務它擅長的查詢：B-tree 找精確值與範圍，倒排索引找文字。
- **交易與一致性**：需要跨多筆一致（轉帳、庫存）時，用關聯式資料庫最省心。
- **查詢能力**：查詢需求越不可預測（報表、臨時分析），越需要 SQL；「找文字」則需要搜尋引擎。
- **Schema 與約束**：約束放在資料庫，錯誤資料進不來；放在應用程式，彈性高但要靠紀律。
- **資料模型**：資料形狀決定選型：有關聯→表格；自成一包→文件；只按 key 取→鍵值；要被搜尋→倒排索引。

## 選項：四種設計取向

| 原型 | 代表 | 把能力放在哪 | 換來 | 代價 |
| --- | --- | --- | --- | --- |
| **正確性優先** | PostgreSQL、MySQL | 資料庫強制 schema、約束、交易 | 資料不會亂、SQL 查詢彈性高 | 改 schema 要 migration；原生水平擴展較弱 |
| **彈性與擴展優先** | MongoDB | 以文件為單位，約束交給應用程式 | 開發快、聚合一次讀完、易分片 | 跨文件關聯與交易較貴；資料重複需自行同步 |
| **速度優先** | Redis | 全部放記憶體、單執行緒執行指令 | 次毫秒延遲、原子計數 | 容量受記憶體限制、耐久性需設定、查詢能力有限 |
| **檢索優先** | Elasticsearch | 倒排索引、相關性排序、分散式 shard | 全文搜尋、模糊比對、大量 log 聚合 | 無交易、寫入近即時、叢集調校成本高，需與主庫同步 |

## 取捨

| 一邊 | 另一邊 | 建議 |
| --- | --- | --- |
| 嚴格 schema | 彈性 schema | 核心交易資料用嚴格 schema；少數變動頻繁的欄位放 JSONB／JSON 欄位，不必為此換資料庫 |
| 正規化（JOIN） | 嵌入（一次讀完） | 寫入正確性重要就正規化；讀取模式固定且一起讀就嵌入 |
| 記憶體速度 | 磁碟容量與耐久 | Redis 放可重建的熱資料，唯一副本留在磁碟型資料庫 |
| 用資料庫 LIKE 搜尋 | 另建搜尋引擎 | 資料量小、條件簡單用 Postgres 全文檢索；需要相關性排序、中文斷詞、模糊比對再加 Elasticsearch |
| 一個資料庫做全部 | 多個專用資料庫 | 每多一個系統就多一份同步與維運；先用主庫撐，瓶頸出現再拆 |

### 資料建模

| 面向 | 關聯式 | MongoDB | Redis | Elasticsearch | 設計建議 |
| --- | --- | --- | --- | --- | --- |
| 建模單位 | 實體與關聯（表） | 聚合（一個文件） | key 的命名與資料結構 | 為搜尋而攤平的文件 | 先列出主要讀寫模式再建模 |
| 一對多 | 外鍵＋JOIN | 少量就嵌入陣列；會無限成長就參照 | hash／set 分開存 | 攤平（反正規化）到同一文件，或 nested 型別 | ES 幾乎都要反正規化，JOIN 很弱 |
| 多對多 | 中介表 | 雙向參照陣列 | 兩組 set | 把關聯資料複製進文件 | 多對多多的領域傾向關聯式 |
| 演進 | migration（Alembic、Flyway） | 文件可共存多版本，程式要相容 | 改 key 命名需搬遷 | 改欄位型別需 reindex，常用 alias 切換新舊 index | ES 用 index alias 做零停機重建 |

**結論**：關聯式依「資料是什麼」建模，MongoDB 依「怎麼讀」建模，Redis 依「怎麼存取 key」建模，Elasticsearch 依「怎麼被搜尋」建模。

交易與隔離等級的比較見 [[system_design/consistency|一致性與可用性]]。

### 在 RAG 架構中的分工

| 面向 | PostgreSQL | MySQL | MongoDB | Redis | Elasticsearch | 設計建議 |
| --- | --- | --- | --- | --- | --- | --- |
| 存 embedding | pgvector（HNSW、IVFFlat） | 9.x 有 VECTOR 型別；向量搜尋以 HeatWave 雲端服務為主 | Atlas Vector Search | Redis 8 Vector Sets（beta）與 Query Engine | dense\_vector＋kNN（HNSW） | 已有 Postgres 就從 pgvector 起步 |
| 關鍵字檢索 | 內建全文檢索（中文需擴充） | FULLTEXT 索引（ngram 支援中文） | Atlas Search | Query Engine 全文搜尋 | 本業：BM25、分析器、同義詞、中文斷詞外掛 | 產品型號、代碼、專有名詞要靠關鍵字補 |
| hybrid 搜尋 | 需自行合併兩種分數 | 需自行實作 | Atlas 支援 | Query Engine 支援 | 原生支援 BM25＋向量，可用 RRF 合併 | 要做 hybrid，ES 最省事 |
| 其他角色 | 原文、版本、使用者、權限 | 原文、權限 | 原文與 metadata 文件 | 回答快取、對話短期記憶、rate limit | 檢索索引，可由主庫重建 | 原始資料留在主庫，索引都可重建 |

**結論**：業務資料與權限放 Postgres；資料量小就用 pgvector 一套搞定；需要關鍵字加語意的 hybrid 搜尋、或已經有 ELK，就用 Elasticsearch 做檢索層，Postgres 仍是資料來源；Redis 快取常見問題的答案。

RAG 的完整流程見 [[app_design/rag|RAG 架構入門]]，索引的建立方式見 [[data/retrieval-index|檢索索引]]。

## 何時選

| 場景 | 首選 | 原因 |
| --- | --- | --- |
| 訂單、金流、會員 | PostgreSQL 或 MySQL | 關聯多、需要 ACID 與約束 |
| 報表多、需要進階型別或 GIS | PostgreSQL | planner 強、擴充套件豐富 |
| 傳統 Web、CMS、讀多寫少 | MySQL | 生態成熟、主從複寫簡單 |
| 商品型錄、使用者設定檔、欄位多變 | MongoDB（或 JSONB） | 整份讀寫、schema 彈性 |
| 熱門頁面快取、session、限流、排行榜 | Redis | 低延遲、TTL、原子計數、sorted set |
| 站內搜尋、自動完成、模糊比對 | Elasticsearch | 倒排索引、相關性排序、斷詞 |
| log 與監控分析 | Elasticsearch（ELK） | 大量寫入、時間範圍查詢、聚合 |
| RAG（資料量小、已有 Postgres） | PostgreSQL＋pgvector | 少一套系統、可 JOIN 權限 |
| RAG（需要 hybrid 搜尋） | Elasticsearch | BM25＋向量原生合併 |

用問題反推：

| 問題 | 如果是… | 傾向 |
| --- | --- | --- |
| 資料之間有很多關聯嗎？ | 是 | PostgreSQL／MySQL |
| 錯一筆會造成金錢或法律問題嗎？ | 是 | 關聯式（加約束與交易） |
| 每次都是整份讀寫、欄位常變？ | 是 | MongoDB 或 JSON 欄位 |
| 單機寫入撐不住？ | 是 | MongoDB 分片、Vitess、Citus |
| 資料可重建、只要快？ | 是 | Redis |
| 使用者輸入的是「一段文字」而不是精確條件？ | 是 | Elasticsearch |

### 遇到沒比較過的資料庫

遇到沒比較過的資料庫（例如 Cassandra、ClickHouse、DynamoDB），先看下列訊號歸類：

| 快速訊號 | 正確性優先 | 彈性與擴展優先 | 速度優先 | 檢索優先 |
| --- | --- | --- | --- | --- |
| 資料單位 | 列 | 文件／寬列 | key | 文件（倒排索引） |
| 是否強制 schema | 是 | 選擇性 | 否 | 部分（mapping） |
| 多筆交易 | 完整 | 有限或無 | 無回滾 | 無 |
| 擴展方式 | 讀副本為主 | 內建分片 | 叢集分片 | shard＋replica |
| 資料主要在 | 磁碟 | 磁碟 | 記憶體 | 磁碟＋檔案系統快取 |

三輪評估：先依上表歸類 → 只深入與需求相關的層 → 找出套不進分類的地方（例如 ClickHouse 的欄式儲存屬於分析型 OLAP，可新增「分析型」原型），補充分類而不是硬塞。

### 上線前檢查清單

| 類別 | 考量 | 要回答的問題 | 常見做法 | 對應層 |
| --- | --- | --- | --- | --- |
| 正確性 | 約束與交易 | 哪些寫入必須一起成功？ | 交易、外鍵、條件更新 | 交易與一致性 |
| 效能 | 索引 | 前 10 名慢查詢是否都走索引？ | EXPLAIN、slow query log、pg\_stat\_statements | 索引 |
| 效能 | 連線數 | 應用程式實例 × 連線池會不會超過上限？ | PgBouncer、ProxySQL、合理 pool size | 延遲與吞吐 |
| 快取 | 一致性與失效 | 資料更新後快取多久會正確？ | cache-aside、TTL 加隨機值 | 延遲與吞吐 |
| 搜尋 | 索引同步 | 主庫改了，ES 多久會更新？漏同步怎麼補？ | CDC（Debezium）、定期全量 reindex | 資料模型 |
| 耐久 | 備份與還原 | 還原演練過嗎？可接受遺失多久的資料？ | PITR、binlog、snapshot、Redis AOF | 持久化 |
| 擴展 | 成長預估 | 一年後資料量與 QPS？ES shard 數是否合理？ | 讀副本、分片鍵設計、ILM 輪替 index | 擴展與高可用 |
| 合規 | 授權 | 是否會把資料庫當服務提供給第三方？ | 確認 GPL／SSPL／AGPL 條款 | — |

單機撐不住時的下一步見 [[system_design/partitioning|分區與分片]]；分析型的大量資料見 [[system_design/big-data-platforms|大數據平台比較]]。

## 概念自測

> [!question]- 為什麼選 PostgreSQL 而不是 MongoDB？
> 假設使用者、訂單、商品彼此關聯，需要 JOIN 和外鍵；金流和庫存需要 ACID；報表需求常變，SQL 最有彈性；少數會變動的欄位用 JSONB 存就好；目前的量單機加讀取副本就撐得住。如果資料本身是自成一包的文件、schema 變動很快、寫入量大到需要水平分片，而且很少跨文件查詢，我會考慮 MongoDB。

> [!question]- MySQL 和 PostgreSQL 怎麼選？
> 功能面 Postgres 較豐富：JSONB、陣列、擴充套件（PostGIS、pgvector），planner 對複雜 JOIN 與分析查詢較強。MySQL 生態最廣、主從複寫成熟，簡單主鍵讀寫與高併發讀取表現好。細節差異：MySQL InnoDB 是聚簇索引，主鍵選擇影響大；預設隔離等級 MySQL 是 Repeatable Read、Postgres 是 Read Committed。多數 Web 應用兩者都可以，團隊熟悉度往往是決定因素。

> [!question]- SQL 和 NoSQL 怎麼選？
> NoSQL 包含文件（MongoDB）、鍵值（Redis）、寬欄（Cassandra）、圖（Neo4j）、搜尋（Elasticsearch）等。需要複雜查詢、強一致、資料關聯多 → SQL；存取模式固定、以 key 或單一聚合讀寫、需要大規模水平擴展 → 對應的 NoSQL。實務上常是 polyglot persistence：關聯式主庫、Redis 快取、Elasticsearch 搜尋。

> [!question]- 索引的原理是什麼？為什麼不在每個欄位都建索引？
> B-tree（MySQL 為 B+tree）扇出大、樹高低，查找只需讀少量磁碟頁，而且有序，能做範圍查詢與排序。成本：每次寫入都要維護索引、佔空間。複合索引遵循最左前綴。MySQL InnoDB 的資料依主鍵存放，二級索引存的是主鍵值，查非索引欄位要「回表」，覆蓋索引可避免。用 EXPLAIN 確認實際有沒有走索引。

> [!question]- 正規化和反正規化怎麼取捨？
> 正規化消除重複，更新只改一處，適合寫多、一致性重要的 OLTP。反正規化把資料複製到讀取的地方，減少 JOIN，適合讀多、報表、文件資料庫與搜尋引擎（ES 幾乎都要攤平）。MongoDB 原則：一起讀的資料嵌入同一文件；會無限成長的關係用參照。反正規化要處理同步，例如事件、CDC 或批次更新。

> [!question]- 什麼是 N+1 查詢問題？怎麼發現和解決？
> 先查 N 筆主資料，再對每一筆各查一次關聯資料，共 N+1 次資料庫往返。解法：JOIN、用 IN 批次查詢、ORM 的 eager loading（Django select_related／prefetch_related、SQLAlchemy joinedload／selectinload）、GraphQL 用 DataLoader。可用查詢日誌、APM、slow query log 或 pg_stat_statements 找出重複查詢。

> [!question]- OLTP 和 OLAP 有什麼不同？
> OLTP：大量小交易，依主鍵讀寫，要求低延遲與一致性（PostgreSQL、MySQL）。OLAP：少量大型查詢，掃描大量資料做聚合（BigQuery、ClickHouse、Spark＋資料湖），多用欄式儲存與壓縮。不要在主庫跑重報表，改用讀副本，或用 ETL／CDC 同步到資料倉儲或資料湖。ML 的特徵與訓練資料通常從 OLAP 端取。

> [!question]- 倒排索引是什麼？為什麼 Elasticsearch 搜文字比 LIKE 快？
> 倒排索引記錄「每個詞出現在哪些文件」，查詢時直接取出包含該詞的文件清單再取交集，不必逐筆掃描。寫入時先經過分析器斷詞、轉小寫、去除停用詞；查詢時用 BM25 依詞頻與稀有度排相關性。LIKE '%字%' 開頭是萬用字元，B-tree 無法使用，只能全表掃描，也無法排序相關性。中文需要合適的斷詞器（例如 IK、smartcn）。

> [!question]- Elasticsearch 可以當主資料庫嗎？
> 不建議。ES 沒有多文件交易；寫入後要 refresh（預設約 1 秒）才搜得到；欄位型別一旦建立，修改要 reindex；叢集異常時可能需要從來源重建。正確做法是主庫（PostgreSQL／MySQL）存正本，透過 CDC 或訊息佇列同步到 ES 做搜尋，並保留全量 reindex 的能力；log 類資料本身可接受遺失時，才直接寫入 ES。

> [!question]- 向量檢索要用 pgvector、Elasticsearch，還是專用向量資料庫？
> 已用 Postgres、向量在百萬級以內、需要和業務資料 JOIN 或權限過濾 → pgvector，少一套系統。需要關鍵字加語意的 hybrid 搜尋，或公司已有 ELK → Elasticsearch，BM25 與 kNN 可在同一次查詢合併。向量到上億、需要極低延遲高 QPS、量化與多租戶 → Milvus 等專用向量資料庫。代價都是多一套系統與資料同步。

> [!question]- 如果要設計 RAG 系統的資料層，你會怎麼做？
> 原文、文件版本與權限放 PostgreSQL；切塊後的 embedding 放 pgvector 或 Elasticsearch，每個 chunk 帶 doc_id、部門、日期等欄位以便過濾。檢索用 hybrid（BM25＋向量）兼顧關鍵字與語意，再用 reranker 排序；權限在檢索時就過濾。文件更新時依 doc_id 刪除重建；常見問題的答案用 Redis 快取。用 recall@k 與答案正確率評估，換 embedding 模型時版本化索引。
