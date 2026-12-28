---
title: 大數據平台比較
track: system_design
stage: 資料
type: concept
prereq: [system_design/databases, system_design/partitioning]
status: draft
tags: [hadoop, spark, s3, lakehouse]
sources:
  - https://hadoop.apache.org/docs/r3.4.0/
  - https://spark.apache.org/releases/spark-release-4.1.0.html
  - https://aws.amazon.com/s3/consistency/
  - https://aws.amazon.com/s3/features/tables
---

Hadoop、HDFS、Spark、S3 不是同一類東西：HDFS 與 S3 是**儲存**，MapReduce 與 Spark 是**運算**，YARN 是**資源排程**，Hive 是 **SQL 查詢與 metadata**。這篇講怎麼選架構；工具本身的比較與調校見 [[data/spark-and-lakehouse|Spark 與湖倉]]。

> [!info] 時間與評分
> 整理於 2026-11。分層表的「無／弱、基本、完整、強」是定性評估，不是 benchmark。

## 情境: 和資料庫的關係

資料庫負責線上服務的即時讀寫（OLTP），大數據平台負責離線的大量分析（OLAP）。

```mermaid
flowchart LR
  DB[("線上資料庫<br/>PostgreSQL、MySQL")] -->|"ETL／CDC"| ST[("儲存<br/>HDFS 或 S3")]
  ST --> CP["運算<br/>Spark、Hive"]
  CP --> ST
  CP --> USE["使用<br/>報表、ML 訓練、回寫線上"]
```

「Hadoop」這個詞有三種意思：狹義是 HDFS＋YARN＋MapReduce；生態系再加上 Hive、HBase、Spark 等；平台則指廠商整合好的企業版叢集。Spark 可以跑在 YARN 上，但不依賴 Hadoop。

## 元件一覽

| 元件 | 類別 | 一句話 | 解決什麼問題 | 現況與替代 |
| --- | --- | --- | --- | --- |
| **HDFS** | 儲存 | Hadoop 的分散式檔案系統，大檔切成區塊、多副本存放在多台機器 | 單機放不下、需要容錯的大量資料 | 自建叢集仍在用；雲端多改用 S3 等物件儲存 |
| **YARN** | 資源排程 | 分配叢集的 CPU 與記憶體給各個工作 | 多個運算框架共用一個叢集 | 新架構多改用 Kubernetes 或雲端託管服務 |
| **MapReduce** | 運算 | Map → Shuffle → Reduce 的批次運算模型 | 把計算搬到資料旁邊平行處理 | 新專案幾乎都改用 Spark |
| **Hive** | SQL 查詢／metadata | 用 SQL 查 HDFS 上的檔案；Hive metastore 記錄表、欄位與分區 | 讓分析師不寫程式也能查大數據 | 查詢引擎多換成 Spark SQL、Trino；metastore 概念沿用至今 |
| **Spark** | 運算 | 以 DAG 與記憶體運算為核心的通用引擎，支援 SQL、串流、ML | MapReduce 慢、難寫、不適合迭代運算 | 目前主流；4.1 版於 2025 年 12 月發布 |
| **S3** | 儲存 | AWS 的物件儲存，以 bucket＋key 存放物件 | 容量無上限、按用量付費、儲存與運算分離 | 雲端資料湖的標準儲存；2020 年底起提供強一致讀取 |

常一起出現的元件：

| 元件 | 類別 | 一句話 |
| --- | --- | --- |
| Parquet／ORC | 檔案格式 | 欄式儲存檔案，壓縮率高、只讀需要的欄位 |
| Iceberg／Delta Lake | 表格式 | 在一堆 Parquet 檔上加 metadata 層，提供 ACID、時間旅行、schema 演進 |
| Kafka | 串流管道 | 持久化的事件日誌，把線上資料即時送進資料平台 |
| HBase | NoSQL 資料庫 | 建在 HDFS 上的寬欄式資料庫，提供隨機讀寫 |
| Trino／Athena | SQL 查詢引擎 | 直接查資料湖上的檔案，不需要常駐叢集（Athena 為無伺服器） |
| EMR／Databricks | 託管平台 | 雲端上代管 Spark 等叢集，按需啟動 |

## 選項: 三種架構

| 架構 | 組成 | 典型場景 |
|---|---|---|
| **傳統 Hadoop** | HDFS＋YARN＋MapReduce＋Hive | 地端叢集、夜間批次報表 |
| **Hadoop＋Spark** | HDFS＋YARN＋Spark（＋Hive metastore） | 地端叢集升級運算引擎 |
| **雲端湖倉** | S3＋Iceberg／Delta＋Spark＋Athena／Trino | 近年主流；儲存與運算分離、按需付費 |

| 原型 | 代表 | 核心想法 | 換來 | 代價 |
| --- | --- | --- | --- | --- |
| **把運算搬到資料旁** | 傳統 Hadoop | 資料存在運算節點本機，減少網路傳輸 | 在網路頻寬貴的年代，用便宜機器處理 PB 級資料 | 每步寫磁碟、慢；儲存運算綁在一起難擴 |
| **記憶體與 DAG** | Hadoop＋Spark | 保留 HDFS，運算改成多階段 DAG、中間結果放記憶體 | 迭代與互動查詢快很多、API 好寫 | 記憶體需求高；叢集仍要自己維運 |
| **儲存與運算分離** | 雲端湖倉 | 資料放物件儲存，運算叢集需要時才開 | 各自擴展、閒置不付運算費、多種引擎共用同一份資料 | 讀取走網路、需要表格式補足 ACID；雲端費用要管控 |

| 層 | 傳統 Hadoop | Hadoop＋Spark | 雲端湖倉 |
|---|---|---|---|
| **ML 與 AI 支援**<br>能不能有效率地準備訓練資料、做特徵工程、跑批次推論？ | 無／弱：MapReduce 每輪都讀寫磁碟，不適合迭代；早期的 Mahout 已少用 | 完整：Spark MLlib、pandas API on Spark；特徵工程與分散式前處理 | 強：同 Spark，另可直接把 Parquet 交給 SageMaker、Databricks 等訓練 |
| **串流**<br>資料進來後多快能被處理？ | 無／弱：MapReduce 只能批次 | 完整：Structured Streaming（微批次）；Spark 4.1 新增 Real-Time Mode | 完整：Spark Structured Streaming，搭配託管 Kafka／Kinesis，也可選 Flink |
| **SQL 查詢**<br>分析師能不能用 SQL 直接查？延遲多少？ | 完整：Hive 把 SQL 轉成 MapReduce 作業，延遲分鐘級 | 強：Spark SQL；沿用 Hive metastore 管理表 | 強：Spark SQL、Athena／Trino 等無需常駐叢集的查詢 |
| **批次運算**<br>大量資料的轉換與聚合怎麼跑？ | 完整：MapReduce：每個 job 結束寫回 HDFS，穩但慢、程式冗長 | 強：Spark：DAG＋記憶體運算，多步驟與迭代快，API 好寫 | 強：Spark（EMR、Databricks、Kubernetes），作業結束即可關叢集 |
| **資源排程**<br>誰決定哪個作業用多少 CPU 和記憶體？ | 完整：YARN 管理固定大小的叢集 | 完整：Spark on YARN，可設動態資源配置 | 完整：託管服務或 Kubernetes，按需啟動、自動擴縮 |
| **表格式與 metadata**<br>一堆檔案怎麼變成「表」？能不能安全地更新與刪除？ | 基本：Hive metastore＋目錄分區；更新與刪除困難 | 完整：Hive metastore；可加上 Delta Lake 或 Iceberg | 強：Iceberg／Delta 提供 ACID、時間旅行；S3 Tables 內建 Iceberg 支援 |
| **儲存**<br>資料放在哪？怎麼確保不遺失？ | 完整：HDFS：區塊 3 副本、存在運算節點本機；NameNode 需要 HA | 完整：同 HDFS | 強：S3：託管、容量實際無上限、2020 年起強一致；rename 非原子 |
| **擴展與成本**<br>資料或運算需求變大時怎麼擴？閒置時要不要付錢？ | 完整：儲存與運算綁在同一批機器，要擴就一起買 | 完整：同上，且 Spark 對記憶體需求更高 | 強：儲存與運算分離、各自擴；需要做好費用監控 |

每一層的重點：

- **ML 與 AI 支援**：MapReduce 不適合迭代運算；Spark 讓資料準備與特徵工程變得實際可行。
- **串流**：只有 Spark 系的架構有串流能力；需要毫秒級時再考慮 Flink。
- **SQL 查詢**：Hive on MapReduce 延遲以分鐘計；Spark SQL 與 Trino／Athena 讓互動查詢可行。
- **批次運算**：Spark 以 DAG 與記憶體運算取代 MapReduce 的「每步寫磁碟」。
- **資源排程**：YARN 管固定叢集；雲端架構改用 Kubernetes 或託管服務按需開機器。
- **表格式與 metadata**：Iceberg／Delta Lake 讓資料湖也有 ACID、時間旅行與 schema 演進，是湖倉的關鍵。
- **儲存**：HDFS 把資料放在運算節點旁；S3 把儲存獨立出來，容量與成本彈性大很多。
- **擴展與成本**：儲存與運算分離是雲端湖倉最大的優勢：各自擴、閒置時運算費可降到零。

## 取捨

| 一邊 | 另一邊 | 建議 |
| --- | --- | --- |
| 資料區域性（HDFS） | 儲存運算分離（S3） | 雲端環境選分離；地端、資料不能出機房、或網路頻寬受限時才考慮 HDFS |
| 批次（每天跑一次） | 串流（秒級更新） | 報表與訓練資料用批次；監控、詐欺偵測、即時推薦才需要串流，成本與複雜度高很多 |
| 自建叢集 | 託管服務（EMR、Databricks） | 團隊小或用量起伏大選託管；用量穩定且大、有維運人力才自建 |
| Spark 一套做全部 | 專用引擎（Flink、Trino） | 先用 Spark 涵蓋批次、SQL、串流；低延遲串流或互動查詢不夠用時再引入專用引擎 |

## 何時選

| 場景 | 首選 | 原因 |
| --- | --- | --- |
| 資料量在單機可處理範圍（數十 GB 以內） | PostgreSQL、DuckDB、pandas | 不需要叢集，開發與維運最簡單 |
| 雲端上的每日 ETL 與報表 | S3＋Spark（EMR、Databricks）＋Athena | 按需開叢集、儲存便宜 |
| 已有地端 Hadoop 叢集 | HDFS＋YARN＋Spark | 沿用既有投資，把 MapReduce／Hive 作業改成 Spark |
| 資料不能出機房 | 地端 HDFS 或 MinIO 等 S3 相容儲存＋Spark | 符合法規，仍可用湖倉架構 |
| 近即時儀表板 | Kafka＋Spark Structured Streaming | 和批次共用同一套程式與技能 |
| ML 特徵工程與訓練資料 | Spark＋Parquet／Iceberg | 大量資料平行處理，輸出給訓練框架 |

資料量在單機能處理的範圍時，不需要大數據平台，[[system_design/databases|PostgreSQL]] 或 DuckDB 就好。

## 概念自測

> [!question]- Hadoop 是什麼？由哪些核心元件組成？
> Hadoop 是在一群普通機器上做分散式儲存與批次運算的開源平台。核心是 HDFS（分散式檔案系統）、YARN（資源排程）、MapReduce（運算模型），加上共用函式庫 Hadoop Common。生態系還包括 Hive、HBase、Spark 等。它適合離線分析大量資料，不是給應用程式即時讀寫的資料庫。

> [!question]- 什麼是資料區域性（data locality）？為什麼重要？
> 排程器盡量把 task 派到存有該資料區塊的節點上執行，資料不用經過網路傳輸。在 Hadoop 設計的年代，網路頻寬比磁碟貴，這是效能關鍵。雲端湖倉把資料放在 S3，資料區域性不再成立，改靠高頻寬網路、平行讀取、欄式格式與 predicate pushdown 降低讀取量。

> [!question]- S3 和 HDFS 有什麼差別？
> HDFS 是檔案系統，有真正的目錄，資料存在運算節點本機，rename 是原子操作，要自己買機器、準備 3 倍容量。S3 是物件儲存，「目錄」只是 key 的前綴，資料透過網路讀取，容量實際無上限、按用量付費；2020 年 12 月起提供強一致的讀取與列表，但 rename 仍是「複製＋刪除」，不是原子操作。雲端新專案多用 S3。

> [!question]- 為什麼雲端多半用 S3 取代 HDFS？什麼是儲存與運算分離？
> HDFS 把儲存和運算綁在同一批機器，資料變多就得一起加機器，叢集也得一直開著。儲存與運算分離後，資料放在 S3，運算叢集需要時才開、用完就關，兩者各自擴；同一份資料可給 Spark、Athena、Trino、SageMaker 共用；叢集壞了資料也不受影響。代價是讀取走網路，需要靠欄式格式、分區裁剪與快取彌補。

> [!question]- 資料湖、資料倉儲、湖倉（lakehouse）有什麼不同？
> 資料倉儲（Redshift、BigQuery、Snowflake）存清理好的結構化資料，schema-on-write，查詢快、治理好，但彈性低、成本較高。資料湖（S3／HDFS 上的檔案）什麼都能放，便宜有彈性，但缺乏交易與治理，容易變成「資料沼澤」。湖倉在資料湖上加 Iceberg／Delta Lake 等表格式，提供 ACID、schema 管理與時間旅行，讓同一份資料同時服務 BI 與 ML。

> [!question]- Hadoop／Spark 這類平台和資料庫是什麼關係？
> 資料庫（PostgreSQL、MySQL、MongoDB）負責線上服務的即時讀寫（OLTP）。資料透過 ETL 或 CDC（Kafka、Debezium）同步到資料湖（HDFS 或 S3），由 Spark、Hive 等做大量批次或串流分析（OLAP），結果再回寫到 Redis、Elasticsearch、MySQL 給線上使用，或提供 BI 報表與 ML 訓練資料。一句話：資料庫在前面服務使用者，大數據平台在後面分析資料。

> [!question]- Lambda 架構和 Kappa 架構有什麼不同？
> Lambda 架構同時有批次層（正確但慢）與速度層（即時但近似），查詢時合併兩邊結果；問題是同樣的邏輯要寫兩套、結果可能不一致。Kappa 架構只有串流一條路，需要重算時就從 Kafka 重放歷史資料。現在常見的折衷是：以湖倉表格式為中心，串流與批次寫入同一張表，同一套 Spark 程式可用批次或串流模式執行。

> [!question]- 雲端上跑 Spark，怎麼控制成本？Spark on YARN 和 on Kubernetes 怎麼選？
> 成本：作業型叢集用完即關；worker 用 Spot 執行個體（driver 用隨需）；開啟動態資源配置與自動擴縮；用欄式格式與分區減少掃描量；監控閒置叢集。排程器：已有 Hadoop 叢集與 HDFS 的團隊用 YARN 最順；公司已標準化在 Kubernetes、想與其他服務共用資源、用容器管理相依套件時選 K8s，但 shuffle 儲存與 executor 動態配置需要額外設定。託管服務（EMR、Databricks）可以省去大部分這些工作。

> [!question]- 把地端 Hadoop 遷移到雲端湖倉，要注意什麼？
> 先盤點資料量與作業清單，依重要性分批搬。資料搬遷可用 DistCp 或雲端傳輸服務，搬遷期間要處理增量同步。作業面：MapReduce／Hive 作業改寫為 Spark；檢查是否依賴 HDFS 的原子 rename 或資料區域性（改用 S3A committer 或表格式）；Hive metastore 遷移到 Glue Data Catalog 等。治理面：權限從 Ranger 對應到 IAM／Lake Formation。成本面：建立費用監控與標籤。切換時新舊並行跑一段時間、比對輸出結果再下線舊叢集。
