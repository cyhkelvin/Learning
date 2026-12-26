---
title: 傳統語音辨識流程
track: model
stage: 語音
type: concept
prereq: [foundations/statistics/probability]
status: learning
tags: [asr, speech]
sources: []
---

把語音辨識拆成聲學特徵、聲學模型、詞典與語言模型四塊。實作工具見 [[model/speech/kaldi|Kaldi]]，現成服務與工具包見 [[model/speech/speech-tools|語音工具與資源]]。

[wiki](https://zh.wikipedia.org/zh-tw/%E8%AF%AD%E9%9F%B3%E8%AF%86%E5%88%AB)
語音辨識（speech recognition）技術，也被稱為自動語音辨識（英語：Automatic Speech Recognition, ASR）
、電腦語音識別（英語：Computer Speech Recognition）或是語音轉文字識別（英語：Speech To Text, STT）

## acoustic feature
   - Linear Predictive Coefficient，LPC
   - Mel-Frequency Cepstral Coefficients，MFCCs
   - Perceptual Linear Predictive，PLP
   - Fbank
## acoustic model
   - tri-phone with HMM
   - GMM
   - decision tree
   - regression methods: 
## lexicon
## language model
   - n-gram
   - perplexity estimation
   - smooth techniques: Katz, Kneser-Ney
   - search: viterbi-beam, n-best
## model loss
   - Maximum Likelihood Linear Regression
   - lattice-based MLLR
   - lattice-free MLLR
