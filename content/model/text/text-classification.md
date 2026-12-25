---
title: 文本分類：從 TF-IDF 到 BERT
track: model
stage: 文字
type: concept
prereq: [foundations/statistics/probability]
status: learning
tags: [nlp, classification]
sources: []
---

文字任務的演進：人工特徵加傳統模型 → 詞向量加深度學習 → 預訓練模型。現在的檢索與生成應用見 [[app_design/rag|RAG 架構入門]]。

## 傳統文本分類
  [蘇格蘭摺耳貓 知乎 2019](https://zhuanlan.zhihu.com/p/50657430)
  - 最傳統特徵 Count Features/TF-IDF
  -> Logistic Regression
  -> Naive Bayes
  -> SVM
  - 加入: Word Vectors(GloVe, word2vec, fasttext)
  -> Xgboost
  -> Deep Learning: LSTM, GRU, Model Ensembling
  ※ Grid Search(find out hyper parameters to train model)
  ※ xgboost [iT邦 30天系列 2021](https://ithelp.ithome.com.tw/articles/10273094)

## BERT 時期的實作範例
  - 2020 年中文 NLP 競賽的實作範例 [lambda.cat medium](https://medium.com/@nobodyzxc/%E7%8E%89%E5%B1%B1-nlp-%E6%87%89%E7%94%A8%E6%8C%91%E6%88%B0%E8%B3%BD-1c2ef763e33c)
  - 實作理論 [nobodyzxc](https://hackmd.io/@nobodyzxc/BkoH_a-Mv#/)
