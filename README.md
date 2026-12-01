# ux.project.wilson

Wilson POS 專案的 UX 相關交付存放庫。

## 用途

集中存放 Wilson POS 系統在 UX 層面的交付物，包括介面規格、內容簽收文件、測試證據與驗收記錄。

## 目錄約定

| 目錄 | 內容 |
|---|---|
| `specs/` | 介面規格與需求條文 |
| `signoff/` | 內容簽收文件（需求／測試案例／預期結果／程式實作／其他） |
| `evidence/` | 測試證據、實測記錄、截圖 |
| `reports/` | 階段性報告與對照表 |

## 存取方式

本庫為 private。讀寫一律經 `github-io-editor` 技能（底層使用 `github-restful-api-connector`），憑證由 Gravitee 提供，不落地。

```bash
python <skills>/github-io-editor/scripts/doc_github.py --ls --repo nervlin4444/ux.project.wilson
python <skills>/github-io-editor/scripts/doc_github.py --cat --repo nervlin4444/ux.project.wilson --path README.md
```

## 維護

- 本檔由 `github-io-editor` 建立與更新。
- 不提供刪除操作；如需下架內容，改為替換成說明字串並在 commit 訊息寫明原因。
