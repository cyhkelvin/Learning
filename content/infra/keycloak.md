---
title: Keycloak 單一登入
track: infra
stage: 身分與權限
type: tech
prereq: [infra/docker]
status: learning
tags: [auth, sso, keycloak]
sources: []
---

開源的身分管理服務，讓多個服務共用一套登入。什麼時候需要集中驗證，見 [[system_design/user-identification|用戶識別]] 與 [[system_design/architecture-process|架構設計的思考步驟]]。

## source
 - [official](https://www.keycloak.org/)
 - [github](https://github.com/keycloak/keycloak)
 - [python document](https://python-keycloak.readthedocs.io/en/latest/)

## questions
 - keycloak token 加入新使用者屬性
   - https://blog.csdn.net/surfirst/article/details/132280506
   - add mapper:
   - https://github.com/keycloak/keycloak/issues/18297
 - update 使用者屬性
   - https://stackoverflow.com/questions/62692620/how-to-update-custom-attribute-via-keycloak-rest-api
