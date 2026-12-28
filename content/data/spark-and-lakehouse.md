---
title: Spark 與湖倉
track: data
stage: 轉換
type: tech
prereq: [system_design/big-data-platforms, foundations/python/concepts]
status: draft
tags: [spark, hdfs, s3, parquet, iceberg, streaming]
sources:
  - https://spark.apache.org/releases/spark-release-4.1.0.html
  - https://www.databricks.com/blog/introducing-apache-sparkr-41
  - https://aws.amazon.com/blogs/aws/amazon-s3-update-strong-read-after-write-consistency
---

大量資料的儲存、運算與調校。要不要用這類平台、選哪種架構，見 [[system_design/big-data-platforms|大數據平台比較]]。

## 比較: HDFS 與 S3

| 面向 | HDFS | S3 | 設計建議 |
| --- | --- | --- | --- |
| 類型 | 分散式檔案系統（有目錄階層） | 物件儲存（bucket＋key，「目錄」只是 key 的前綴） | S3 上的「目錄操作」其實是批次處理很多物件 |
| 架構 | NameNode 管 metadata、DataNode 存區塊；預設區塊 128 MB、3 副本 | AWS 全託管，使用者看不到底層節點 | NameNode 要做 HA，否則是單點故障 |
| 資料位置 | 就在運算節點的本機硬碟 | 透過網路讀取 | S3 讀取延遲較高，靠平行讀取與欄式格式補 |
| 一致性 | 寫入關閉後即可讀；rename 是原子操作 | 2020 年 12 月起強一致讀取與列表；rename 不是原子操作（複製＋刪除） | 在 S3 上寫 Spark 結果要用適合的 committer 或表格式 |
| 擴展上限 | NameNode 記憶體限制檔案數，小檔案多會撐爆 | 容量實際上無上限；每個前綴有請求速率限制 | 兩者都要避免大量小檔案 |
| 成本模式 | 自購硬體，3 副本要準備 3 倍容量 | 依儲存量、請求數、流出流量計費，可分層（冷資料更便宜） | 長期保存冷資料 S3 很划算；頻繁小請求要注意請求費 |

**結論**：雲端新專案預設用 S3（或其他雲的物件儲存）。HDFS 適合已有地端叢集、資料不能上雲、或需要極高本機吞吐的情境。Hadoop 自己也透過 S3A 連接器讀寫 S3，所以兩者不是完全互斥。

## 比較: MapReduce 與 Spark

| 面向 | MapReduce | Spark | 設計建議 |
| --- | --- | --- | --- |
| 運算模型 | 固定兩階段：Map → Shuffle → Reduce | 任意多階段的 DAG，由 optimizer 規劃 | 多步驟流程用 Spark 可一次規劃完 |
| 中間結果 | 每個 job 結束都寫回 HDFS | 優先放記憶體，不夠才 spill 到磁碟 | Spark 快的主因是少了大量磁碟 I/O |
| 迭代運算 | 每一輪都重新讀寫磁碟 | 可 cache 重複使用的資料 | ML 訓練、圖演算法用 Spark |
| 開發介面 | Java 的 Map／Reduce 函式 | DataFrame、Spark SQL、PySpark、Scala | 資料團隊多用 PySpark 或 SQL |
| 容錯 | 失敗的 task 重跑，中間結果在磁碟 | 依 lineage（血統）重算遺失的分區；可設 checkpoint | 長血統的流程要定期 checkpoint |
| 部署 | 依賴 YARN | YARN、Kubernetes、Standalone 都可以 | Spark 不需要 Hadoop 也能跑 |

**結論**：新專案用 Spark。理解 MapReduce 的價值在於它解釋了 shuffle、資料區域性、容錯這些概念，Spark 調校時會一直遇到。

## 比較: 批次與串流

| 面向 | 批次 | 微批次串流 | 事件級串流 | 設計建議 |
| --- | --- | --- | --- | --- |
| 延遲 | 分鐘到小時 | 秒級 | 毫秒到秒級 | 先問業務真正需要多即時 |
| 代表工具 | Spark batch、Hive、排程（Airflow） | Spark Structured Streaming | Flink、Kafka Streams；Spark 4.1 新增 Real-Time Mode | 已用 Spark 就先用 Structured Streaming |
| 正確性處理 | 重跑整個分區即可 | checkpoint＋可重放來源＋冪等寫入達成 exactly-once | 狀態管理、watermark 處理遲到資料 | 串流一定要設計遲到資料與重跑策略 |
| 適合 | 報表、訓練資料、對帳 | 近即時儀表板、資料入湖 | 詐欺偵測、即時推薦、警報 | 常見做法是兩者並存 |

**結論**：批次簡單、便宜、好除錯；串流只用在「慢幾分鐘就有損失」的地方。

## 和機器學習的關係

| 階段 | 傳統 Hadoop | Hadoop＋Spark | 雲端湖倉 | 設計建議 |
| --- | --- | --- | --- | --- |
| 資料準備 | Hive SQL 清理，慢 | Spark SQL／PySpark 清理與合併 | 同左，叢集按需開 | 大量資料前處理是 Spark 最常見的 ML 用途 |
| 特徵工程 | 困難 | DataFrame 視窗函數、MLlib 轉換器 | 同左，加上特徵商店（feature store） | 訓練與線上推論共用同一段特徵程式，避免不一致 |
| 模型訓練 | 不適合 | MLlib 適合傳統模型；深度學習多交給 PyTorch | Spark 產出 Parquet，交給 SageMaker、Databricks 或 GPU 叢集訓練 | Spark 負責「餵資料」，不一定負責訓練 |
| 批次推論 | 不適合 | pandas UDF 套用模型 | 同左，或託管批次推論服務 | 大量離線打分用 Spark 很合適 |

**結論**：對 AI／ML 工程來說，Spark 通常是資料準備與特徵工程的工具；理解 Parquet、分區、資料傾斜、training-serving skew，比熟記 MLlib API 更有用。

## 成本

- 作業型叢集用完即關；worker 用 Spot 執行個體、driver 用隨需
- 用欄式格式與分區減少掃描量，並定期合併小檔案
- 冷資料轉到較便宜的儲存層級，見 [[data/storage-layers|資料分類與儲存]]

## 驗證方式: 上線前檢查

| 類別 | 考量 | 要回答的問題 | 常見做法 | 對應層 |
| --- | --- | --- | --- | --- |
| 正確性 | 冪等與重跑 | 同一天的作業跑兩次結果會不會重複？ | 依分區覆寫、MERGE、表格式 ACID | 表格式與 metadata |
| 效能 | 資料傾斜 | 有沒有某個 task 特別久？ | Spark UI 檢查、AQE、salting | 批次運算 |
| 效能 | 小檔案 | 每個分區有幾千個小檔嗎？ | 合併檔案、compaction | 儲存 |
| 成本 | 叢集閒置 | 作業結束叢集有沒有關？ | 按需叢集、自動擴縮、Spot 執行個體 | 擴展與成本 |
| 治理 | 權限與血統 | 誰能讀哪些表？資料從哪來？ | Lake Formation、Unity Catalog、Ranger | 表格式與 metadata |
| 監控 | 資料品質 | 筆數、空值比例異常時會發警報嗎？ | Great Expectations、自訂檢查 | 批次運算 |
| ML | 特徵一致性 | 訓練與線上推論的特徵算法相同嗎？ | 共用特徵程式、feature store | ML 與 AI 支援 |

## 概念自測: 基礎

> [!question]- HDFS 的架構是什麼？NameNode 和 DataNode 各做什麼？
> HDFS 是主從架構。NameNode 保存檔案系統的 metadata（目錄樹、檔案由哪些區塊組成、區塊在哪些 DataNode），DataNode 實際存放區塊並定期回報心跳。讀檔時 client 先問 NameNode 區塊位置，再直接向 DataNode 讀資料；寫檔時資料以管線方式依序寫到多個副本。NameNode 是關鍵節點，正式環境要做 HA。

> [!question]- HDFS 為什麼預設 3 副本？區塊為什麼設這麼大（128 MB）？
> 3 副本讓任一台甚至一整個機架故障時資料仍在：預設一份在本機、兩份在另一個機架的不同節點（機架感知）。區塊大是因為 HDFS 為大檔循序讀取設計：區塊越大，NameNode 要管的 metadata 越少，讀取時尋道時間占比越低。代價是小檔案會浪費 NameNode 記憶體。

> [!question]- MapReduce 的執行流程是什麼？
> 輸入檔被切成 split，每個 map task 處理一個 split，輸出 key-value（例如每個字輸出 (word,1)）。Shuffle 階段依 key 分區、排序，把同一個 key 的值送到同一個 reduce task；reduce 對同一 key 的值彙總後寫回 HDFS。Combiner 在 map 端先做局部彙總，減少 shuffle 的資料量。

> [!question]- Spark 為什麼比 MapReduce 快？
> MapReduce 每個 job 的中間結果都寫回磁碟，多步驟流程要串很多 job。Spark 把整個流程規劃成 DAG，中間結果優先放記憶體，可 cache 重複使用的資料，並有 Catalyst optimizer 與 Tungsten 執行引擎做最佳化。迭代運算（ML、圖演算法）差距最大。但資料遠大於記憶體、只有一次掃描時，差距會縮小。

> [!question]- RDD、DataFrame、Dataset 有什麼差別？
> RDD 是最底層的分散式物件集合，沒有 schema，Spark 不知道裡面是什麼，無法最佳化。DataFrame 是有欄位與型別的表格，操作會經過 Catalyst optimizer，效能較好，Python 主要用這個。Dataset 是 Scala／Java 中帶編譯期型別檢查的 DataFrame。實務上以 DataFrame 與 Spark SQL 為主，只有需要細部控制時才用 RDD。

> [!question]- 什麼是 transformation 和 action？什麼是 lazy evaluation？
> Transformation（select、filter、join、groupBy）只描述要怎麼轉換，產生新的 DataFrame，不會立刻執行。Action（count、collect、write、show）才觸發真正的運算。這就是 lazy evaluation：Spark 等看到 action 才規劃整條流程，可以合併步驟、下推過濾、略過不需要的欄位。所以錯誤常在 action 時才出現，而 count() 會把前面所有轉換一起跑。

> [!question]- 窄依賴和寬依賴差在哪？什麼是 shuffle？
> 窄依賴：每個子分區只依賴一個父分區（map、filter），可以在同一個 stage 內串流執行。寬依賴：子分區依賴多個父分區（groupByKey、join、distinct），需要 shuffle：把資料依 key 重新分配到各節點，要寫磁碟、走網路、序列化。Spark 在寬依賴處切 stage。shuffle 是最主要的效能成本，調校多半在減少或縮小 shuffle。

> [!question]- Spark 的 Driver、Executor、Cluster Manager 各做什麼？
> Driver 執行你的主程式，把程式轉成 DAG、切成 stage 與 task 並排程。Executor 是在 worker 節點上的行程，實際執行 task、保存 cache 的資料。Cluster Manager（YARN、Kubernetes、Standalone）負責分配機器資源給 Driver 與 Executor。一個 action 產生一個 job，job 依 shuffle 切成 stage，stage 依分區數產生 task。collect() 會把所有資料拉回 Driver，資料大時會讓 Driver OOM。

> [!question]- YARN 是什麼？為什麼 Hadoop 2 要把它拆出來？
> YARN 是 Hadoop 的資源管理層。ResourceManager 管整個叢集的資源，NodeManager 管單一節點，每個應用程式有自己的 ApplicationMaster 申請 container。Hadoop 1 的 JobTracker 同時管資源和 MapReduce 作業，擴展性差、也只能跑 MapReduce。Hadoop 2 拆出 YARN 後，Spark、Tez 等框架都能共用同一個叢集。

> [!question]- Hive 是什麼？和一般資料庫差在哪？
> Hive 讓你用類 SQL（HiveQL）查詢 HDFS 或 S3 上的檔案，背後轉成 MapReduce、Tez 或 Spark 作業執行。它是 schema-on-read：檔案先存好，查詢時才套上 schema；一般資料庫是 schema-on-write。Hive 適合大量批次分析，延遲秒到分鐘級，不適合交易與單筆查詢。Hive metastore 記錄表、欄位、分區位置，至今仍被 Spark、Trino 等廣泛沿用。

> [!question]- Parquet 等欄式格式為什麼適合分析？
> 分析查詢通常只讀少數欄位、掃很多列。欄式格式把同一欄存在一起，查詢只需讀需要的欄位（column pruning）；同欄資料型別一致，壓縮率高；每個區塊存有 min／max 等統計資訊，查詢可跳過不符合條件的區塊（predicate pushdown）。CSV、JSON 是列式文字格式，讀取慢、檔案大、沒有 schema。

> [!question]- 批次處理和串流處理有什麼差別？各適合什麼？
> 批次處理有界資料（例如昨天一整天），延遲分鐘到小時，失敗時重跑即可，適合報表、對帳、訓練資料。串流處理持續進來的無界資料，延遲秒級甚至更低，要處理狀態、遲到資料、exactly-once，適合即時監控、詐欺偵測、即時推薦。串流的開發與維運成本明顯較高，只用在真正需要即時的地方。

> [!question]- ETL 和 ELT 有什麼差別？
> ETL 先在中間層轉換，再載入目的地，適合目的地運算能力有限、或敏感資料需要先處理的情境。ELT 先把原始資料載入資料湖或倉儲，再用倉儲或 Spark 的運算能力轉換（例如 dbt）。雲端儲存便宜、運算可擴，所以 ELT 變普遍，好處是保留原始資料、轉換邏輯可重跑；風險是原始資料區要做好權限與治理。

> [!question]- 什麼是分區（partitioning）？分區欄位怎麼選？
> 分區是依某個欄位把資料存到不同目錄，例如 dt=2026-11-19/。查詢條件包含該欄位時，引擎只讀相關目錄（partition pruning）。分區欄位應該是最常出現在 WHERE 的欄位，通常是日期；基數要適中。分太細（例如依 user_id）會產生大量小檔案與 metadata，反而變慢。Iceberg 的 hidden partitioning 讓使用者不必在查詢裡寫分區欄位。

## 概念自測: 調校與設計

> [!question]- 什麼是資料傾斜（data skew）？怎麼發現與處理？
> 某些 key 的資料量遠大於其他 key，導致少數 task 跑特別久或 OOM，整個 stage 卡在最後幾個 task。從 Spark UI 看 task 時間與 shuffle read 的分布可發現。解法：開啟 AQE 的 skew join 自動切分；小表用 broadcast join 避免 shuffle；對熱門 key 加鹽（salting）打散後再聚合；先過濾掉 null 或異常 key；兩階段聚合（先局部再全域）。

> [!question]- Spark 的 join 策略有哪些？怎麼選？
> Broadcast hash join：把小表複製到每個 executor，大表不用 shuffle，最快，但小表必須放得進記憶體（受 autoBroadcastJoinThreshold 控制）。Sort-merge join：兩邊依 key shuffle 並排序後合併，適合兩張大表，是預設策略。Shuffle hash join：兩邊 shuffle 後對較小的一邊建雜湊表，省去排序。可用 broadcast() hint 指定，AQE 也會依執行時的實際大小改用 broadcast。

> [!question]- repartition 和 coalesce 有什麼差別？分區數怎麼設？
> repartition 會做完整 shuffle，可增可減，資料分布平均，也可依欄位重分區。coalesce 只合併現有分區、不 shuffle，只能減少，速度快但可能不平均。寫檔前想減少輸出檔案數常用 coalesce。shuffle 分區數預設 200，資料大時要調高、小時要調低，目標是每個分區約 100–200 MB；開啟 AQE 可自動合併過小的分區。

> [!question]- cache／persist 什麼時候該用？storage level 怎麼選？
> 同一個 DataFrame 會被多個 action 使用（例如迭代訓練、多份報表共用中間結果）時才 cache，否則只是浪費記憶體。cache() 是 persist(MEMORY_AND_DISK) 的簡寫；記憶體緊時可用序列化或 DISK_ONLY。cache 也是 lazy，第一次 action 才實體化。用完要 unpersist()，避免擠掉其他資料造成 spill 或 OOM。

> [!question]- AQE（Adaptive Query Execution）做了什麼？
> 傳統查詢計畫在執行前就定好，依賴可能不準的統計資訊。AQE 在每個 shuffle 結束後，依實際資料量重新最佳化剩下的計畫：自動合併過小的 shuffle 分區、把 sort-merge join 改成 broadcast join、把傾斜的分區切小（skew join）。Spark 3.2 起預設開啟，能解決大部分分區數與傾斜的手動調校。

> [!question]- 小檔案問題是什麼？HDFS 和 S3 各有什麼影響？怎麼解？
> 常見原因：分區切太細、串流每個微批次都寫檔、輸出分區數過多。HDFS 上每個檔案都佔 NameNode 記憶體，檔案數多會拖垮 NameNode；S3 上每個檔案都要一次請求，列表與開檔成本高、查詢變慢。解法：寫入前 coalesce／repartition 控制檔案數；定期 compaction 合併檔案（Iceberg／Delta 有內建指令）；調整分區設計；串流拉長 trigger 間隔。

> [!question]- Spark executor 記憶體怎麼配置？遇到 OOM 怎麼排查？
> Executor 記憶體分成堆積（再分為執行與儲存兩區，統一管理、可互借）與堆外 overhead（Python 行程、網路緩衝等，PySpark 常不夠）。排查：先看是 driver OOM（多半是 collect、大 broadcast）還是 executor OOM。executor 端常見原因是資料傾斜、分區太大、cache 太多、UDF 吃記憶體。對應做法：增加分區數、處理傾斜、調高 memoryOverhead、減少每個 executor 的 core 數、避免 collect。

> [!question]- Catalyst optimizer 與 Tungsten 各做什麼？
> Catalyst 是查詢最佳化器：解析成邏輯計畫 → 依規則最佳化（predicate pushdown、column pruning、常數折疊）→ 產生多個實體計畫並依成本選擇（例如 join 策略）。Tungsten 是執行引擎的最佳化：用二進位格式管理記憶體、減少 JVM 物件與 GC，並做 whole-stage code generation，把多個運算子合成一段程式碼執行。這也是 DataFrame 比 RDD 快的原因。

> [!question]- Spark 怎麼做容錯？lineage 和 checkpoint 差在哪？
> Spark 記錄每個分區由哪些轉換產生（lineage），某個 executor 掛掉時，只重算遺失的分區。lineage 很長時（例如迭代上百輪）重算成本高、計畫也會變大，此時用 checkpoint 把資料寫到可靠儲存並截斷 lineage。Structured Streaming 的 checkpoint 另外保存 offset 與狀態，讓重啟後從正確位置繼續處理。

> [!question]- Structured Streaming 如何做到 exactly-once？watermark 是什麼？
> 端到端 exactly-once 需要：可重放的來源（Kafka 依 offset 重讀）、checkpoint 記錄每個批次處理到哪裡、以及冪等或交易式的輸出（例如 Delta／Iceberg 的交易寫入，或依批次 ID 去重）。Watermark 設定「最多等遲到資料多久」，例如事件時間落後 10 分鐘以內仍納入計算，超過就丟棄，同時讓 Spark 能清除舊的視窗狀態，避免狀態無限成長。

> [!question]- Iceberg／Delta Lake 解決什麼問題？它們怎麼在檔案上做到 ACID？
> 只有一堆 Parquet 檔時：寫到一半失敗會留下半套資料、無法安全更新刪除、讀者可能讀到寫入中的檔案、改 schema 困難。表格式另外維護 metadata：每次寫入產生新的 snapshot，記錄這個版本包含哪些檔案，最後以原子操作切換「目前版本」指標。讀者永遠讀到完整的 snapshot；多個寫入者用樂觀並行控制，衝突時重試。附帶好處是時間旅行、schema 演進與 MERGE／DELETE。

> [!question]- Spark 寫入 S3 時為什麼需要特別的 committer？
> 傳統 FileOutputCommitter 先把結果寫到暫存目錄，成功後 rename 到正式位置，在 HDFS 上 rename 是原子且快速的。S3 的 rename 其實是逐一複製再刪除，慢且非原子，失敗時可能留下部分結果。解法是使用 S3A committer（如 magic committer）以 multipart upload 延後提交，或直接寫入 Iceberg／Delta 由表格式的 commit 保證原子性。

> [!question]- NameNode 的單點問題怎麼解？HA 與 Federation 差在哪？
> NameNode 掛掉整個 HDFS 就無法使用。HA 方案是 Active／Standby 兩個 NameNode，透過 JournalNode 共享編輯日誌，由 ZooKeeper 做自動故障切換。SecondaryNameNode 只負責合併 checkpoint，不是熱備。Federation 是把命名空間拆給多個 NameNode 各管一部分，解決單一 NameNode 記憶體裝不下所有 metadata 的擴展問題，與 HA 可以並用。

> [!question]- predicate pushdown、column pruning、partition pruning 各是什麼？
> Partition pruning：依 WHERE 中的分區欄位只讀相關目錄。Column pruning：欄式檔案只讀被用到的欄位。Predicate pushdown：把過濾條件推到資料來源，用 Parquet 的 min／max 統計跳過整個區塊，或推給 JDBC 資料庫執行。失效的常見原因：對分區欄位套函式（例如 WHERE year(dt)=2026）、使用 UDF 包住條件、SELECT *、以及型別隱式轉換。可用 explain() 確認計畫中的 PushedFilters。

> [!question]- PySpark 的 Python UDF 為什麼慢？有什麼替代？
> 一般 Python UDF 要把每列資料從 JVM 序列化送到 Python 行程、算完再送回，開銷大，而且 Catalyst 看不懂 UDF 內容，無法做 pushdown 等最佳化。替代順序：優先用內建函式（pyspark.sql.functions）與 SQL 表達式；需要自訂邏輯時用 pandas UDF，以 Arrow 欄式批次傳輸，向量化運算；再不行才考慮用 Scala 寫 UDF。

> [!question]- 如何設計一條每日 ETL pipeline，讓它可以安全重跑？
> 以日期分區為單位，每次執行覆寫該日分區（或用 MERGE），而不是 append，確保重跑不會重複。輸入以「處理日期」參數化，方便回補歷史資料。用 Airflow 等排程工具管理相依與重試；在寫入正式表前檢查筆數、主鍵唯一、空值比例，失敗就中止並警報。用 Iceberg／Delta 的交易寫入保證失敗時不會留下半套結果，必要時可用時間旅行回復。

> [!question]- 用 Spark 做 ML 特徵工程時，怎麼避免資料洩漏與 training-serving skew？
> 資料洩漏：計算特徵時只能使用預測時間點之前的資料，例如用視窗函數限定事件時間 < 標籤時間，切訓練與驗證集也要依時間切。Training-serving skew：訓練用 Spark 批次算的特徵，和線上即時算的特徵邏輯或資料來源不同，導致上線效果變差。做法是把特徵定義集中管理（feature store 或共用程式庫），離線與線上共用同一份定義，並監控線上特徵分布與訓練時的差異。
