---
title: 用戶識別與防濫用
track: system_design
stage: 安全
type: concept
prereq: [system_design/request-path]
status: draft
tags: [security, fingerprint, bot-detection, rate-limit]
sources:
  - https://blog.cloudflare.com/signed-agents/
  - https://aws.amazon.com/blogs/security/authenticate-legitimate-ai-agent-traffic-with-aws-waf-bot-control
  - https://www.akamai.com/blog/security/redefine-trust-web-bot-authentication
  - https://siliconangle.com/2026/02/03/identity-intelligence-firm-fingerprint-launches-ai-agent-signature-ecosystem-web/
  - https://datadome.co/agent-trust-management/web-bot-auth-and-know-your-agent-why-identity-isnt-enough/
---

網站怎麼認出「你是誰」，又怎麼在不打擾真人的前提下，擋住大量濫用免費額度的行為。這篇從**防守方**的角度整理，整理於 2026-11。

## 情境

提供免費試用的服務，每次使用都有成本（例如 GPU 推論）。目標不是零漏洞，而是讓濫用的成本高於付費，同時不趕走真人。

## 七層識別訊號

| 層 | 看得到什麼 | 特性 |
|---|---|---|
| L1 網路 | IP、所屬 ASN、是否為 VPN 或機房 | 伺服器一定看得到；但多人可能共用一個 IP |
| L2 傳輸 | TLS、HTTP/2 指紋（JA3／JA4） | 能分辨真正的瀏覽器與腳本 |
| L3 標頭 | User-Agent、Client Hints、語言 | 由客戶端自己宣告，不可單獨相信 |
| L4 裝置指紋 | Canvas、WebGL、字型、螢幕、時區 | 不靠儲存；換瀏覽器仍可能認出 |
| L5 本機儲存 | Cookie、localStorage | 無痕模式只清除這一層 |
| L6 行為 | 滑鼠、打字節奏、操作速度 | 分辨自動化 |
| L7 身分 | Email、手機、OAuth、付款方式 | 和真實世界綁定，偽造成本最高 |

## 選項: 七道防線

| 防線 | 對應層 | 做法 | 限制 |
|---|---|---|---|
| 1 本機標記 | L5 | 在 cookie 記錄已用次數 | 清除瀏覽資料就失效 |
| 2 IP 限流與信譽 | L1 | 每個 IP 的次數上限，機房 IP 降級 | 同一個 NAT 後面的真人會共用額度 |
| 3 裝置指紋 | L2–L4 | 組合多個特徵算出識別碼 | 隱私法規要求告知與目的限制 |
| 4 環境異常 | L1–L4 | 交叉比對是否矛盾，例如時區與 IP 所在地不符 | 重視隱私的真人也可能被誤判 |
| 5 行為與 bot 偵測 | L6 | Turnstile、reCAPTCHA 等 | 主要擋腳本 |
| 6 身分門檻 | L7 | Email → OAuth → 手機 → 信用卡 | 門檻越高，註冊流失越多 |
| 7 降低成果價值 | — | 浮水印、低解析度、慢速佇列 | 不識別身分，而是改變誘因 |

**總控是風險評分**：把 1–5 的訊號加權。低風險直接放行，中風險做驗證，高風險才要求登入。

## 取捨: 身分等級與摩擦

| 等級 | 防濫用效果 | 要注意 |
|---|---|---|
| 匿名 | 弱 | 轉換率最高，只給極少量額度 |
| Email | 弱 | 要先正規化（去掉 `+tag`、Gmail 的點），並擋拋棄式網域 |
| OAuth | 中 | 用平台回傳的穩定 ID（`sub`）識別，不要只看 email |
| 手機簡訊 | 強 | 要防簡訊費用被灌量，並依國家限流 |
| Passkey | — | 防的是帳號被盜，不是多帳號 |
| 付款方式 | 強 | 摩擦大，適合試用付費功能 |
| 實名驗證（KYC） | 最強 | 摩擦最大，一般服務不需要 |

常見做法是**漸進式摩擦**：匿名給一兩次，註冊後給每日額度，綁定手機或付款再解鎖更多。集中管理登入的工具見 [[infra/keycloak|Keycloak]]。

## 瀏覽器的隱私保護做了什麼

| 做法 | 例子 | 對識別的影響 |
|---|---|---|
| 清除與隔離 | 無痕模式、Firefox Total Cookie Protection | 只影響 L5 |
| 阻擋第三方 | DuckDuckGo、Firefox ETP、Brave Shields | 擋不了網站自己的第一方腳本 |
| 統一化 | Tor Browser、Firefox resistFingerprinting | 大家看起來一樣，但「使用 Tor」本身可辨識 |
| 隨機化 | Brave Farbling | 指紋每站不同 |

這些使用者多半是正常人。**把隱私保護當成濫用證據會誤傷真人**，所以只能當作評分中的一個訊號。

## 趨勢: 從「是不是 bot」到「是誰的 bot」

AI agent 讓問題變了：使用者自己的 agent 在真人瀏覽器裡操作，IP 與指紋都是真的，只能從行為與用量管理；雲端 agent 則跑在機房。

**Web Bot Auth** 讓 bot 用 HTTP Message Signatures（RFC 9421）簽署每個請求，網站再用公開金鑰驗證來源。Cloudflare、AWS WAF、Akamai 都已支援。限制是簽章只證明「來自哪個平台」，不代表意圖是好的，仍要看行為。設計 agent 時的權限控制見 [[agent/permissions-and-sandbox|權限與沙箱]]。

## 何時選

- 免費額度很小、成果價值低：防線 1＋2 就夠
- 每次使用都有明顯成本：加上 3、5 與風險評分，高風險才要求登入
- 牽涉金錢：直接要求身分與付款方式

新規則先用「只記錄、不阻擋」觀察一段時間，再逐步啟用。限流計數通常放在 [[system_design/caching|Redis]]。

## 概念自測

> [!question]- 只用 IP 限制免費額度有什麼問題？
> 公司網路或電信商的共用 IP 背後有大量真人，會誤擋；反過來，換網路就能繞過。所以要放寬門檻並搭配其他訊號。

> [!question]- 常見的限流演算法有哪些？
> Fixed window、sliding window、token bucket、leaky bucket。Token bucket 允許短暫爆量，最常用；分散式環境多半用 Redis 實作。

> [!question]- 誤判真人的成本很高，閾值怎麼定？
> 把誤擋（流失的真人、客服成本）與漏抓（濫用成本）換算成金額，選總成本最低的閾值；用分級處置取代一刀切。

> [!question]- 怎麼評估指紋系統的準確度？
> 碰撞率（不同裝置被判成同一個）、分裂率（同一裝置被判成不同），以及跨時間的穩定度。可用已登入使用者當作標準答案。

> [!question]- 詐騙的標籤又少又延遲，怎麼訓練模型？
> 標籤來自退單、人工審核與事後封鎖；可用弱監督、半監督與異常偵測，並注意標籤延遲造成的時間洩漏。

> [!question]- 註冊路徑上的即時風控，怎麼壓低延遲？
> 聚合特徵事先算好（例如過去 1 小時同 IP 的註冊數），線上只做輕量推論；圖分析這類重的工作走非同步，事後再處理。

> [!question]- 隱私法規對裝置指紋有什麼限制？
> 能識別個人的指紋屬於個人資料，需要合法基礎、告知、目的限制與保存期限。防詐騙與行銷追蹤要分開用途，並定期刪除。
