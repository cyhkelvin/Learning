---
title: 敘述統計與抽樣
track: foundations
stage: 統計
type: concept
prereq: []
status: learning
tags: [statistics]
sources:
  - https://www.udemy.com/cart/subscribe/course/281308/
---

統計系列的第一篇，下一篇是 [[foundations/statistics/chebyshev|經驗法則與柴比雪夫不等式]]。

## 概念
  1. 敘述統計/推論統計
  2. 母體(population)的特徵-參數; 樣本(sample)的特徵-統計量
## 抽樣: 以偏概全 or 一葉知秋
  1. 樣本: 母體的一部分
  2. 分類:
   - 簡單隨機
   - 系統 編號後等距
   - 分層 互斥組別 (性別、種族、收入等等)
   - 部落 (cluster sampling) 隨機分班後選一班，一般用在部落與母體性質相近的時候
   - 偶遇抽樣 (convenience)
   - 主觀抽樣 對領域熟悉選有代表性者進行抽樣
   - 配額抽樣 (quota) ~= 主觀抽樣 + 分層抽樣
   - 雪球抽樣 (snowball) 由以抽樣者連繫下個抽樣者
  3. 效度 (validity) 測量工具影響結果準確度
   - 內部效度 樣本觀察值是否可信可靠
   - 外部效度 研究結果是否可一般化、普遍適用到總體
## 尺度
  1.名義尺度 (Nominal) 辨識不同組別，無順序 (性別、職業等)
  2.順序 (ordinal) 等級或順序之數值，無固定間距 (排行、等第成績)
  3.區間尺度 (interval) 程度差異之數值 以一定比例衡量(有間距)，無原點 (溫度) e.g.李克特量表
  4.比率尺度 (Ratio) 衡量實質上差異之數值，有絕對原點，可運算(量化) (雨量、血壓、分數成績)
## 資料集中趨勢
  1. 描述: 平均(母體[mu]、樣本[x-bar])、中位數、眾數(Mode)、百分位數
  2. 比較: 鐘形(常態分布等)、右偏(skewed to the right，mode<median<average)、左偏
## 資料分散趨勢
  1. 描述: 
   - 全距(range) max-min
   - 四分位距(interquartile range;IQR) Q3-Q1
   - 四分位差(quartile deviation;QD) (Q3-Q1)/2
   - 標準差(Standard Deviation)
  2. 箱型圖(min-Q1-median-Q3-max)
## 標準差 sigma(小寫)
  1. 母體sigma: sqrt(sigma(i= 1 to n, (Xi-mu)^2)/n)
  2. 樣本 s:    sqrt(sigma(i= 1 to n, (Xi-x-bar)^2)/(n-1))
  3. 變異係數(coefficient of variance; C.V) sigma/mu 表示變動程度
