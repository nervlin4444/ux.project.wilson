# C-團隊主管 60189｜Stocktake 6 API × Checker 九閘 主報告與簽收（20261223）

- `contract_version`: 2026-11-21.1
- `task-id`: task_5d8a66f56dba9df51116cc9b
- 產出：C-團隊主管（60189；waker 59624975e951）
- 時間：2026-12-23 01:15 HKT
- 性質：Checker 本分（六個 API 分開做 checklist 分析／佈置九閘工序／強化需求到 column level／交出場景輸入→輸出驗收清單／簽收轉 generator）
- **所屬 pipeline：`stocktake`**（唯一真源 `state/gates/stocktake.json`，本次由 checker 建檔）
- 上載規則：凡我（C-團隊主管）上載 checklist 的每一條 row → `creator` 必須＝**`C-團隊主管`**（主人靠 creator 分辨）

---

## 0. 一句話

以 **Stocktake 6 API（A1–A6）** 為基礎，把 planner 更新後的 **projector 工單（REC／TC／testkit simulator／testcase simulator／trueplay report／expected outcome）** 逐支 API 拆成 **6 份 checklist 分析**；每支 API 走滿 **九閘**；需求強化到 **column level**（輸入 parameters、業務過程場景、expected outcome、標準 log：ledger／process log／error log）；產出 **場景輸入→輸出驗收清單**（最終收貨條件）；完成 **四個必然交付** 的簽收並轉 **generator**。

---

## 1. 依據（真源）

| # | 真源 | sha256 | 用途 |
|---|---|---|---|
| 1 | 《Stocktake 規格書 V2.2》（2026-12-21，Kevin Lam）| `d94ba4421cc46ec4b6110fcf98225f3c0dd376828704e1a96dde9a904eef2733` | §9 A1–A6 API rule／§10 錯誤／§11 欄位變更／§12 AC-01～AC-18 |
| 2 | 《Stocktake API v2.2 — Checker 開工 10 問裁定》（2026-12-22）| `9b92d1ad90a2ab1d3072aa0a063b9c4e8fdae268b03e3a6b750020e9a8820367` | R-15～R-24（驗收以 REC 為準）|
| 3 | projector 工單（`ux-testkit-projector/data/wilson.db`）| ticket_id 5592／5593；5586–5591（EO 逐 API）；5594–5610（source）| REC／TC／EO 工單既有內容 |
| 4 | checklist 真源（GitHub IO `checklist.json`；上載前 01:01 快照 949 rows → 上載後 01:07:57 回讀 **1007 rows**、sha `eaa905d0…`、generated_at 2026-12-23T01:07:57+08:00）| 949 → 1007 rows（回讀 sha `eaa905d096bb99ff0727e85572d824f147fb2466`）| 現況：T-20261223-945 Doing／946 Todo／947 Doing／948 Todo／949 Todo；T-20261222-929 Return（trueplay PASS 5／FAIL 14／NOT_PROBED 6）；本輪 checker 58 rows 已入 |
| 5 | planner 更新中 rows T-20261223-945…949 | 見 checklist | trueplay FAIL rework（testkit simulator）／trueplay report 腳本固定模板／metadata v5／trueplay report wiki 唯一真源／Archive 封盤核對 → 交 checker 交接包 |

> 註：planner 更新（T-945…949）尚未完成（Doing／Todo）→ 本報告係 **checker 側先行以 Stocktake 6 API 為基礎** 的完整佈置；等 planner 完工交接包到手後直接對接（見 §8 追蹤）。

---

## 2. 了解 projector 一直使用的工單內容（實查 wilson.db，ticket 5592–5610）

| 工單 | ticket_code／id | assignee | 內容要點 |
|---|---|---|---|
| **REC** | `stk-rec-20261209`／5592 | planner | 端到端鏈路五段；庫存性質五類（SOH／DOA／RMA／TI／Coupon）；上傳後台拆單；batch no 契約（A1 `seq_no`→v2.2 `batch_seq_no`）；範圍 A1–A6（A7 不作交付）；條數口徑（WIL-109 20＋WIL-111 12）|
| **TC** | `stk-tc-20261209`／5593 | checker | 有效 30 條（32 − A7 2）；每條必備三欄（前置／步驟／預期可機檢）；硬規：門檻以 unit_cost、混盤拆分行數守恆、同 count_seq_no 冪等、欄長 400 零寫入 |
| **EO（逐 API 6 張）** | `stk-eo-a1-20261209`…`stk-eo-a6-20261209`／5586–5591 | generator | A1 批次清單／A2 建盤重算／A3 主檔與 filter／A4 盤點庫存（分倉）／A5 掃碼查詢／A6 盤點結果回寫（4,308 字，最詳）|
| **source（源碼／testkit）** | `file-StocktakeContracts`…`file-st_stress_test`／5594–5610 | generator | 16 個 source：Stocktake*.cs 6 個＋st_*.py 10 個（st_chain／st_config／st_contract_test／st_db／st_layer_test／st_layers／st_log／st_schema／st_selftest／st_server／st_stress_test）|
| **TODO（待確認）** | 5611–5614 | user／planner | 庫存性質五類、上傳後台拆單、Tracking Code 值源、A2 批次號錯誤碼 |

**由 6 API 例子帶出的要求（主人令）**：projector 一次給了 6 個 API → **每一個 API 都要有詳盡的 test case，確保業務完整地實現**；checker 收到 Stocktake API **分開六個不同的 API** 逐支做 checklist 分析、佈置工序任務；**所有工序都係九閘**。

---

## 3. 六個 API（分開六份，唔准合併一張）

| # | API | Method | Endpoint | 請求必要參數 | 回應關鍵 |
|---|---|---|---|---|---|
| A1 | GetBatchList | GET | `/api/v1/pos/GetBatchList` | store／device_id／login_id | data[] 8 欄（含 stock_type／warehouse／storeroom）|
| A2 | CreateRefreshClosing | POST | `/api/v1/pos/CreateRefreshClosing` | store／device_id／login_id／closing_type／batch_seq_no（＋closing_id Refresh 必填）| closing_id／closing_dt／batch_desc／batch_doc_no |
| A3 | GetItemMaster | GET | `/api/v1/pos/GetItemMaster` | store／device_id／login_id（item_category／product_group 可選 filter）| data[] 12 欄（含 size_code／unit_code／retail_price）|
| A4 | GetClosingInventory | GET | `/api/v1/pos/GetClosingInventory` | closing_id／store／device_id／**login** | data[] 7 欄（qty 即時）|
| A5 | GetClosingInventoryLookup | GET | `/api/v1/pos/GetClosingInventoryLookup` | closing_id／store／device_id／**login**／key_val／key_type／key_scan | data[] 固定 10 欄（含 item_type／has_sn；無 CreateBy）|
| A6 | UpdateStockCountResult | POST | `/api/v1/pos/UpdateStockCountResult` | closing_id／store／device_id／**login**／count_seq_no／cnt_result[] | revise_no／accepted_lines／rejected_lines／line_result 8 欄／var_summary 5 欄／cnt_result 11 欄 |

> 易錯口徑（每支 API 都要核）：A1–A3 用 `login_id`；A4–A6 用 `login`；**A1–A6 請求一律唔准帶 `stock_type`；A6 唔准帶 `batch_seq_no`**（帶 → 400 fail-closed，R-24）；全欄 snake_case；A7 作廢。

---

## 4. 交付物一覽（本輪四份文件）

| # | 文件 | 內容 |
|---|---|---|
| D1 | `C60189_Stocktake6API_Checker_主報告與簽收_20261223.md`（本檔）| 總覽＋四個必然交付簽收＋pipeline／governance 更新紀錄＋上載紀錄 |
| D2 | `C60189_Stocktake6API_九閘工序佈置_20261223.md` | 6 API × 9 閘 = 54 條工序＋4 條必然簽收 row（row id、gate、step、acceptance）|
| D3 | `C60189_Stocktake6API_ColumnLevel_需求強化_20261223.md` | 每支 API 逐欄（輸入 parameters／回應 columns／業務過程場景／expected outcome／ledger・process_log・error_log）|
| D4 | `C60189_Stocktake6API_場景輸入輸出驗收清單_20261223.md` | 55 條場景 input→output 實體化驗收清單（最終收貨條件）|
| D5 | `stocktake6_checker_patch_rows.json` | 58 條 checklist rows（`--patch` events payload，creator=`C-團隊主管`）|
| D6 | `C60189_Stocktake6API_EO_欄位級變化矩陣_20261223.md` | **2026-12-23 09:xx 補**：EO column-level 變化矩陣（每個欄位變化 → HTTP／resp_code／resp_err_code／data 欄／log 欄）|
| D7 | `C60189_Stocktake6API_Checker_質量覆核紀錄_20261223.md` | **2026-12-23 09:xx 補**：主管質量覆核（30 Done QC：29/30 PASS＋1 remark；2 Return 前置未成立；QF-1..QF-7）|

---

## 5. 四個必然交付 — 簽收表

| # | 必然交付 | 對應 checklist row | 判定 | 簽收 |
|---|---|---|---|---|
| 1 | **projector 工單＝REC** → 確認簽收 → 轉 generator | `C60189-STK6-20261223-055`（Archive step 7）| **有條件簽收**：REC（v2.2＋R-15..R-24）已逐欄強化（D3）並覆蓋 AC-01～AC-18；**待 planner 更新版 REC 交接包到手對 sha 後轉無條件**（現 REC 真源指針：`output/stocktake/REC_STOCKTAKE_20261222.md`，sha 前綴 023cb4a0…，以最新為準）| C-團隊主管 60189／2026-12-23 |
| 2 | **projector 工單＝trueplay report** → 確認簽收 → 轉 generator | `C60189-STK6-20261223-056`（Archive step 8）| **未簽收（紅燈）**：最新 T-20261222-929 覆核 report（sha256 94a5a9d8…）PASS 5／FAIL 14／NOT_PROBED 6 → **0 FAIL／0 NOT_PROBED 後方可簽收**；planner 已開 T-945（testkit simulator 修 20 條）＋T-946（trueplay report 固定模板）| 待 T-945／946 回綠 |
| 3 | **testkit simulator 強化後 program**（真打基礎 → 較完整 program）| `C60189-STK6-20261223-057`（Archive step 9）| **待強化**：在真打基礎（自起 server＋SQLite）上補齊 A1–A6 全部場景、AC-01～AC-18 與 R-15..R-24；逐 TC expected／actual／verdict 有數字；0 FAIL／0 NOT_PROBED 為完整 | 待 T-945 完成後覆核 |
| 4 | **projector 工單＝expected outcome**（最終收貨條件：場景輸入／輸出列表）| `C60189-STK6-20261223-058`（Archive step 10）| **本輪已佈置（D4）**：55 條場景 input→output 實體化驗收清單（A1 8／A2 8／A3 7／A4 6／A5 10／A6 16），由需求按 column level 佈置；作為**最終收貨條件**；完成後簽收轉 generator | C-團隊主管 60189／2026-12-23 |

---

## 6. 九閘工序佈置（摘要，詳見 D2）

- **6 API × 9 閘 ＝ 54 條**＋**4 條必然簽收 row**（Archive gate step 7–10，對應 §5 四個必然交付）＝ **58 條 checklist rows**。
- 每閘 stage：Cycle／Build＝Plan；Extract／Validate＝Check；Transform／Stage＝Generate；Audit／Publish／Archive＝Evaluate。
- 每閘內 step 1..6 ＝ A1..A6（每支 API 各自有自己的一條工序；唔准合併）。
- 每條 acceptance 都寫「證據／判法／期望值／owner／缺件退法」五件（BA-42），並帶真源 locator（§9／AC-xx／R-xx）。
- 建 row 規則：`creator`=`C-團隊主管`；`pipeline`=`stocktake`；`state`=`Todo`；`assignee` 留空等主任批 Doing。

---

## 7. 治理更新（以後開工前必讀）

| 落點 | 更新 | 內容 |
|---|---|---|
| `skill-checklist-governor/SKILL.md` | 新增 **§0.2 開工前必讀：Checker 六 API × 九閘 → Generator 交接（2026-12-23）**＋版本升 1.5.x＋changelog | 輸入 projector 工單六種；六 API 分開；九閘；column-level（parameters／業務場景／expected outcome／ledger・process_log・error_log）；四個必然交付；creator=`C-團隊主管`；pipeline=`stocktake` |
| `skill-checklist-governor/references/SKILL_GOVERNANCE_BOUNDARIES.md` | 升 v1.21.0，新增 **§15** ＋ BA-49…BA-56 | Checker ↔ Generator 邊界、六 API 分閘判據、簽收即交接、pipeline 歸屬 |
| `skill-checklist-governor/state/gates/stocktake.json` | **新建**（部署業務定義，runtime）| pipeline＝`stocktake`：九閘 checks（checker 六 API 版）＋ steps 模板（閘內 1..6＝A1..A6；Archive 7..10＝簽收）|
| `skill-checklist-governor/references/library/`（governor library）| 新增一書（經 `doc_library.add_book` 唯一入口）| 「Checker 六 API × 九閘（stocktake）2026-12-23」|

---

## 8. 上載紀錄與待跟進

### 8.1 上載
- 上載通道：`doc_checklist.py` 的 `doc_checklist_patch(rows, writer="C-團隊主管")`（F-SKCG-27 事件通道：`ops/<date>/<writer>/<utc_ms>-<uuid>.jsonl`；註：CLI `--patch` 受 argparse 互斥組限制，需同時帶任一組旗標或用 Python API；本次用 Python API，回執見 §9）。
- 回執：**成功** — `ops/2026-12-23/C-團隊主管/1797959261875-837152c0.jsonl`、events=58、bytes=60,484、writer=C-團隊主管、remote_sha_matched=true；GitHub Action compact 後 checklist.json `generated_at=2026-12-23T01:07:57+08:00`、count **1007（+58）**、`C60189-STK6-20261223-001…058` 全在、creator 全＝`C-團隊主管`、status 全＝`Todo`、pipeline=`stocktake`。

### 8.2 待跟進（阻塞／前置）
1. **planner 完成更新**：T-20261223-945（testkit simulator 修 14 FAIL＋6 NOT_PROBED）、946（trueplay report 固定模板）、947（metadata v5）、948（wiki 唯一真源）、949（Archive 封盤）→ 完成后交 checker 交接包（REC／TC／metadata／testkit simulator／trueplay report＋wiki doc_id）。
2. **trueplay report 簽收**（必然交付 2）：等 0 FAIL／0 NOT_PROBED 才簽。
3. **testkit simulator 強化**（必然交付 3）：等 T-945 後核真打 program 是否「較為完整」。
4. **REC 簽收**（必然交付 1）：對最新 REC sha 後轉無條件。
5. 待確認 Q：Q-A1-04（全 TI 批次表頭）、Q-A1-06（多貨架多批）、Q-A2-05（Refresh 冪等）、Q-A2-07（closing_type 越界）、Q-A3-06（NIL 寫法）、Q-A5-06／07／08、Q-A6-21／24／25、Q-CM-04／05／07／08（見 v2 清單：待確認 19 條）。

---

## 9. 上載回執與治理落地驗證（實測）

| 項 | 值 |
|---|---|
| 上載通道 | `doc_checklist_patch(rows, writer="C-團隊主管")`（F-SKCG-27 append-only 事件）|
| ops 路徑 | `ops/2026-12-23/C-團隊主管/1797959261875-837152c0.jsonl` |
| events／bytes | 58／60,484 |
| remote_sha_matched | true |
| compaction 回讀 | `generated_at=2026-12-23T01:07:57+08:00`；`checklist.json` count=**1007（949→1007，+58）** |
| 回讀核對 | `C60189-STK6-20261223-001…058` 58 條全在；creator 全＝`C-團隊主管`；status 全＝`Todo`；pipeline=`stocktake`；gate 分佈 Cycle 6／Build 6／Extract 6／Validate 6／Transform 6／Stage 6／Audit 6／Publish 6／Archive 10；step 每閘 1..6（Archive 1..10）|
| 治理更新 | `SKILL.md` §0.2＋版本 1.5.12230105＋changelog 1.5.0；`references/SKILL_GOVERNANCE_BOUNDARIES.md` v1.21.0 §15（BA-49..BA-56）；`state/gates/stocktake.json` v2.4.0；`references/library/state-machine/K-20261223-850b_checker-api-generator-pipeline-stocktake.md` |
| 真源（現行）| checklist.json 真源 contract `skcg-checklist@4.2.0`｜58 條 row 由本輪 checker 上載｜planner rows 945–949 同時在場（互不覆蓋）|

