# C-團隊主管 60189｜Checker STOCKTAKE_API Pipeline ＋ Checklist 更新（20261224）

- `contract_version`: 2026-11-21.1
- `task-id`: task_5d8a66f56dba9df51116cc9b
- 產出：C-團隊主管（60189；waker 59624975e951）／2026-12-24 17:xx HKT
- 依據：主人令 2026-12-24 16:41「更新一次 pipeline + checklist；planner 已做了一個完整 stocktake api；checker 也要做一個完整的 stocktake api；根據他的經驗做一份你自己的 checker stocktake api pipeline + checklist」
- 參考：planner pipeline = `doc_pipeline/STOCKTAKE_API.json`（team P，code `STOCKTAKE_API`，v1.0，5 process／4 output，handoff→C）

---

## 0. 一句話

**pipeline 同 checklist 都更新咗**：
① 用同一 code `STOCKTAKE_API` 上傳 C 隊（checker）自己嘅 pipeline（`doc_pipeline/STOCKTAKE_API.json` 加 team C；`doc_pipeline/STOCKTAKE_API.md` 重渲；`pipeline.html` 更新）；
② 把 checker 58 條 checklist rows 綁返 `pipeline_id=STOCKTAKE_API`（＋`pipeline=stocktake`），同 planner 178 條共用同一 pipeline_id；
③ 6 份 checker 交付文件上載到 `data/docs/` 做 pipeline output 指針。

---

## 1. 我更新了什麼（對帳）

| # | 動作 | 目標 | 結果 |
|---|---|---|---|
| 1 | 新增 **C 隊 pipeline**（同一 code `STOCKTAKE_API`）| `doc_pipeline/STOCKTAKE_API.json`（原只有 team P）| 已加入 team C（v1.0，active）；`validate_registry` 0 errors；sha `390b98f5…` |
| 2 | 重渲 markdown | `doc_pipeline/STOCKTAKE_API.md` | 已更新（P＋C；未上傳隊伍：G, E, A）；sha `270627fb…` |
| 3 | 更新頁面 | `pipeline.html` | 已重渲（17,451 B；`remote_sha_matched=true`；audience internal）|
| 4 | **Checklist 綁 pipeline_id** | checklist 真源（58 條 `C60189-STK6-20261223-*`）| 兩次 `doc_checklist_patch`（writer=C-團隊主管）：補 `pipeline_id=STOCKTAKE_API`＋`pipeline=stocktake`；ops 檔見 §5；回讀見 §5.2 |
| 5 | 交付文件上載 | `data/docs/C60189_Stocktake6API_*.md`（6 份）＋`data/docs/stocktake6_checker_patch_rows.json` | 全上載成功、sha 對回 |
| 6 | 本檔 | `C60189_Checker_STOCKTAKE_API_Pipeline_Checklist_20261224.md` | 交付摘要 |

---

## 2. C 隊 pipeline（`code=STOCKTAKE_API`, `team=C`）

- name：**Wilson POS Stocktake API — Checker 素材驗收與需求強化生產線**（永久名；不含日期／參數）
- owner：C-團隊主管（C 隊；C-團隊主任-1／-2 統籌、C-TKSIM-1／-2 執行）
- version：v1.0｜status：active｜schema：`doc-pipeline-doc/2`

### 2.1 Input（8）

1. planner pipeline doc：`doc_pipeline/STOCKTAKE_API.json`（team=P；code=STOCKTAKE_API）
2. REC 需求工單 v2.4c（sha8 `55ec46ea`）
3. TC 測試用例 v2.4c（42 TC；sha8 `74f5bfb7`）
4. trueplay report v2.4c（42 TC：PASS 42／FAIL 0／NOT_PROBED 0；sha8 `050c54ee`）`P-TCSIM-2/out/T-20261224-1241_SKT-AUD-25c_TRUEPLAY_V24C_20261224.md`
5. testkit simulator v2.4c（st_server `22dc485c`；A1 模板化 9 模板＋autogen 10005）
6. metadata v11（sha8 `81f495f8`）
7. Checker 10 問裁定 R-15..R-24（已寫入 projector 工單＝REC）`9b92d1ad…`
8. checklist 真源：`checklist.json`（pipeline_id=STOCKTAKE_API；C 隊 58 條 rows）

### 2.2 Process（6 步——input → process → output，唔用閘詞）

| step | name | done_when（要點）|
|---|---|---|
| 1 | 素材接收與真源指紋核對 | 四素材＋metadata 的 path＋sha256 對得上；trueplay report 42 TC 全 PASS；0 缺件（缺 → Return 指名）|
| 2 | 業務合理性與跨欄血緣檢查 | findings 全 closed／已裁決；cross-API field lineage matrix 覆蓋 A1–A6 全部欄位；至少一條端到端 walkthrough |
| 3 | column-level 需求強化 | 6 API 欄位表齊（輸入 parameters／業務場景／expected outcome／標準 log 三類：ledger 只交易型 A2／A6，enquiry A1／A3／A4／A5 唔需要 ledger；processlog／errorlog；回流 backend 契約）|
| 4 | 場景輸入→輸出驗收清單 | 55 場景（A1 8／A2 8／A3 7／A4 6／A5 10／A6 16）逐條可機檢；AC 覆蓋 0 漏；最終收貨條件寫明 |
| 5 | 真打覆核與品質檢查 | testkit simulator 自起 HTTP＋SQLite 真打；0 FAIL／0 NOT_PROBED；report gate PASS；三類 log sample／path／sha 齊 |
| 6 | 簽收與移交 generator | 四必然交付簽收齊（REC／trueplay report／testkit simulator 強化／expected outcome）；交接包 path＋sha256 齊；同一 code 移交 G 隊 |

### 2.3 Output（6 artifacts）

| artifact_id | kind | path |
|---|---|---|
| COLUMN_LEVEL_SPEC | spec | `data/docs/C60189_Stocktake6API_ColumnLevel_需求強化_20261223.md` |
| EO_ACCEPTANCE_LIST | report | `data/docs/C60189_Stocktake6API_場景輸入輸出驗收清單_20261223.md` |
| EO_COLUMN_MATRIX | spec | `data/docs/C60189_Stocktake6API_EO_欄位級變化矩陣_20261223.md` |
| CHECKER_QC_RECORD | report | `data/docs/C60189_Stocktake6API_Checker_質量覆核紀錄_20261223.md` |
| NINE_STEP_LAYOUT | report | `data/docs/C60189_Stocktake6API_九閘工序佈置_20261223.md` |
| CHECKER_CHECKLIST_ROWS | other | `data/docs/stocktake6_checker_patch_rows.json` |

### 2.4 Loop ／ Handoff

- loop：enabled=true；max_iterations=3；on_fail_step=1；exit_when＝「四素材指紋對；trueplay report 42 TC 全 PASS；55 場景逐條可機檢 PASS；四必然交付簽收齊；checker 交接包已移交 generator」。
- handoff：to_team＝**G**；provides＝COLUMN_LEVEL_SPEC／EO_ACCEPTANCE_LIST／EO_COLUMN_MATRIX／REC／TC／TRUEPLAY_REPORT／TESTKIT_SIMULATOR。

---

## 3. Checker checklist（58 條，pipeline_id=STOCKTAKE_API）

- 來源：`C60189-STK6-20261223-001…058`（creator＝C-團隊主管；58 條）
- 結構：**6 API × 9 段 ＝ 54 條**（每段 `step 1..6 = A1..A6`；每條 acceptance 可機檢、有真源 locator）＋ **Archive gate `step 7..10` ＝ 4 條必然簽收**：

| 段 | 條數 | 內容 |
|---|---:|---|
| Cycle | 6 | 開輪定範圍（每支 API：v2.2／R-15..R-24／A7 排除／pipeline=stocktake）|
| Build | 6 | 建參考數據（wire spec／golden sample／種子）|
| Extract | 6 | 抽取場景（8／8／7／6／10／16）|
| Validate | 6 | 驗料可機檢 |
| Transform | 6 | column-level＋標準 log（ledger／process_log／error_log）|
| Stage | 6 | 落暫存可回退 |
| Audit | 6 | 真打稽核（trueplay report 0 FAIL／0 NOT_PROBED）|
| Publish | 6 | 打包發佈（zip＋sha256＋回讀）|
| Archive | 6＋**4** | 歸檔交接＋ **055–058 四個必然簽收** |

- 本次更新：`pipeline_id` 由空白 → **`STOCKTAKE_API`**；`pipeline` 由空白 → **`stocktake`**（與 planner 178 條 STOCKTAKE_API rows 一致，同一 pipeline_id 綁 P→C→G→E→A）。
- 現時狀態（16:45 快照）：Done 31／Doing 27（此為其他隊／主任流轉，非本次改動）。

---

## 4. 根據 planner 經驗吸收（今次 C pipeline 有寫入）

| planner 經驗 | C pipeline 點用 |
|---|---|
| 同一 `code` STOCKTAKE_API；P→C→G→E→A 各隊自己上傳自己 doc | C 隊用同一 code 上傳 team C；handoff→G |
| Input → Process → Output 描述；process 唔用閘詞（doc_pipeline_registry validator 硬擋）| C process 6 步全用 input/process/output 語言，0 gate-term |
| 素材要帶 path＋sha256；trueplay report 要 0 FAIL／0 NOT_PROBED | input 逐件記 sha8；step 1／5 硬性核 |
| 業務合理性檢查（五隊都要；checker 10 問先例 R-15..R-24）| step 2「業務合理性與跨欄血緣檢查」＋ lineage matrix＋walkthrough |
| Log/observability 三類（ledger 只交易型；enquiry 不需要 ledger）| step 3 寫明 ledger／processlog／errorlog 適用範圍＋回流 backend |
| column-level（輸入 parameters／業務場景／expected outcome）| step 3／4＋三份 checker 文件（ColumnLevel／EO 矩陣／場景 I/O）|
| 機械式 checklist（九件：真源 sha／spec／腳本／模板／輸出位置／逐 TC／三位置表／驗收命令／禁止事項）| 58 條 acceptance 沿用；pipeline output 對應文件 |
| 四個必然交付簽收（REC／trueplay report／testkit simulator 強化／expected outcome）| step 6＋ rows 055–058 |
| 反對機制：supervisor `doc_checklist_objection`／`doc_pipeline_objection`（row.supervisor_objection 空＝冇反對）| 現時 58 條 `supervisor_objection` 全空、pipeline 未見 objection；如被 object → 按 row id 逐條修 |

---

## 5. 上載回執（實測）

### 5.1 Pipeline／文件
| 項 | 值 |
|---|---|
| `doc_pipeline/STOCKTAKE_API.json` | ok；sha `390b98f5…`；`previous_sha 949d601c…`（第一次 C 上載）→ `49bd6190…`（原本 P-only）；`remote_sha_matched=true` |
| `doc_pipeline/STOCKTAKE_API.md` | ok；sha `270627fb…`；bytes 14,386 |
| `pipeline.html` | ok；17,451 B；`remote_sha_matched=true`；gates `PASS(4/5; audience SKIP — internal)` |
| `data/docs/*`（6 md + 1 json）| 6/6 + rows 全 ok（sha 回讀一致；其中 EO 矩陣 `d92690b8…`、九閘佈置 `ca26ed0d…` 首發 409 後重試成功）|

### 5.2 Checklist 綁定
| 項 | 值 |
|---|---|
| ops 事件 1 | `ops/2026-12-24/C-團隊主管/1798102356942-2efedddd.jsonl`（58 events／127,880 B；`pipeline_id=STOCKTAKE_API`）→ compact 16:52:58 成功，**但 16:53:28 被其他 writer 的「note T-…」全量寫覆蓋**（pipeline_id 被沖回空）|
| ops 事件 2 | `ops/2026-12-24/C-團隊主管/1798102374506-7f5b3169.jsonl`（58 events／128,402 B；同時補 `pipeline=stocktake`）→ 同被 16:53:28 覆蓋 |
| ops 事件 3（重送）| `ops/2026-12-24/C-團隊主管/1798102796114-5cf68a15.jsonl`（58 events／128,402 B；`pipeline_id=STOCKTAKE_API`＋`pipeline=stocktake`）→ compact **17:00:12** 生效 |
| writer | `C-團隊主管`；`remote_sha_matched=true` |
| 回讀（17:00:12）| mine `pipeline_id=STOCKTAKE_API` **58/58**；mine `pipeline=stocktake` **58/58**；STOCKTAKE_API 合計 **233**（175 P＋58 C，期間 P 側有 3 條流轉）|
| 教訓 | 被別 writer 全量覆蓋 → 同一動作重送 ops 事件即可（compactor 冪等）；已記入本檔 |

### 5.3 Compaction 回讀（實測）
- `checklist.json` `generated_at=2026-12-24T17:00:12+08:00`、count 1242；`mine pipeline_id=STOCKTAKE_API 58/58`；`pipeline=stocktake 58/58`。
- `pipeline_id=STOCKTAKE_API` 合計 233 條（planner 175 ＋ checker 58）。
