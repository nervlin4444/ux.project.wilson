# C-團隊主管 60189｜Stocktake 6 API — Column-Level 需求強化（20261223）

- `contract_version`: 2026-11-21.1
- `task-id`: task_5d8a66f56dba9df51116cc9b
- 產出：C-團隊主管（60189；waker 59624975e951）／2026-12-23
- 性質：Checker 轉換（**強化需求到 column level**）：輸入 parameters／業務過程場景／expected outcome／標準 log（**ledger／process_log／error_log**）
- pipeline：`stocktake`（`state/gates/stocktake.json` v2.4.0）
- 真源：V2.2 規格書（sha256 `d94ba442…`）＋Checker 開工 10 問裁定 R-15..R-24（sha256 `9b92d1ad…`）
- 規則提醒：**A1–A6 請求一律唔帶 `stock_type`；A6 唔帶 `batch_seq_no`**（帶 → 400 fail-closed，R-24）；全部欄名 snake_case；A1–A3 用 `login_id`、A4–A6 用 `login`。

---

## 0. 共用口徑（6 支 API 一律適用）

### 0.1 回應信封（所有 API）

| 欄位 | 型別 | 長度 | 說明 | 例 |
|---|---|---|---|---|
| resp_code | Integer | — | 與 HTTP 狀態碼一致 | 200 |
| resp_message | String | 1000 | 可讀文字（建議 `[-996] …` 開頭；不可作程序解析）| Success |
| resp_id | Integer | — | 遞增序號 | 1 |
| resp_timestamp | Datetime | — | 回應時間 | 2026-05-01 13:59:22 |
| resp_err_code | Integer | — | **新增**：-999／-996／-997／-998；其餘 0 | 0 |
| data | Object / Object[] | — | 各 API 定義 | — |

### 0.2 錯誤碼總表

| HTTP／resp_code | resp_err_code | 觸發 | 用於 |
|---|---|---|---|
| 200 | 0 | 成功 | 全部 |
| 400 | 0 | 缺必填／格式錯／重複合併鍵（A6）／請求帶 stock_type（全部）／A6 帶 batch_seq_no | 全部 |
| 401 | — | 未帶／無效 Bearer ticket | 全部 |
| 404 | -999 | 資源不存在（A2 batch 不存在；A4／A5／A6 closing 不存在或不屬該店）| A2／A4／A5／A6（**唔用於 A1**）|
| 409 | -996 | A2 Create 同店同批次已有未結 closing | A2 |
| 409 | -997 | A2 Refresh 之 closing 非當日 | A2 |
| 409 | -998 | A6 上傳至已關帳 closing（closing_dt 非當日）| A6 |
| 409 | 0 | A6 重複 count_seq_no（同 closing＋同 device）| A6 |
| 500 | 0 | 內部錯誤（不得半截寫入；A6 data 零行骨架）| 全部 |

> 判定優先序：先存在性（404／-999），再狀態（409／-996、-997、-998）。

### 0.3 標準 log（三件，每支 API 都要寫齊）

| log | 最小欄位 | 用途 |
|---|---|---|
| **ledger**（落庫帳目）| `corr_id`, `api`, `method`, `path`, `store`, `device_id`, `login`（A1–A3: login_id）, `closing_id`（如有）, `http_status`, `resp_code`, `resp_err_code`, `resp_id`, `resp_timestamp`, `row_count`, `request_sha8`, `response_sha8`, `created_at` ＋ 落庫實體表欄（見各 API）| 真值／行數守恆／可回查 |
| **process_log**（工序流程）| `corr_id`, `api`, `gate`, `step`, `action`, `started_at`, `ended_at`, `elapsed_ms`, `result`（PASS／FAIL／RETURN／SKIP）, `detail` | 逐工序可追蹤 |
| **error_log**（錯誤）| `corr_id`, `api`, `http_status`, `resp_code`, `resp_err_code`, `error_code`, `field`（缺欄／重複鍵）, `line_nbr`, `message`（resp_message 原文）, `retryable`(0/1), `created_at` | 錯因可查、可復現 |

---

## 1. A1 GetBatchList（GET）

### 1.1 輸入 parameters

| 欄位 | 說明 | 型別 | 長度 | 必填 | 可空 | 值域／例 | 錯誤 |
|---|---|---|---|---|---|---|---|
| store | Store | String | 20 | **Y** | N | 例 WTESTSSU01 | 缺 → 400 `store is required` |
| device_id | Device ID | Integer | — | **Y** | N | 例 1 | 缺 → 400 指名 device_id |
| login_id | Login（A1–A3 用 login_id）| String | 50 | **Y** | N | 例 W9999 | 缺 → 400 指名 login_id |
| ~~stock_type~~ | **禁止帶** | — | — | — | — | 任何值 → **400 fail-closed**（R-24）| resp_err_code=0；resp_message 指明唔准帶 |

### 1.2 回應 data[]（Batch List Data Object，8 欄）

| 欄位 | 型別 | 長度 | 可空 | 說明 | 例 |
|---|---|---|---|---|---|
| store_no | String | 50 | N | 店號 | WTESTSSU01 |
| batch_seq_no | Integer | — | N | 批次序號（= A2／A6 `batch_seq_no`；原名 `seq_no` 已廢）| 410060 |
| batch_name | String | 100 | N | 批次名 | WTESTSSU01MOB |
| batch_desc | String | 100 | Y（可空字串，key 必須存在）| 批次描述 | WTESTSSU01每日點機 |
| batch_doc_no | String | 50 | N | 批次單號（拆單原單號真源）| PIJ-WTESTSSU01-00001 |
| stock_type | String | 10 | N | 表頭分類：SOH／DOA／MIXED | MIXED |
| warehouse | String | 50 | N | 倉／位置代碼 | WTESTSSU01 |
| storeroom | String | 50 | N | 庫存位置（可細分貨架）| WTESTSSU01 |

### 1.3 業務過程場景

1. 盤點槍帶 ticket（POST /api/Account，7 日）→ GET GetBatchList。
2. POS Server 驗 Bearer、3 個必填（缺 → 400 指名）→ 讀該店批次 → 200 `data[]`。
3. 表頭 stock_type：全 SOH → SOH；全 DOA → DOA；跨 → MIXED（`MIXED` 唔限制範圍）。
4. warehouse＝storeroom 同值 → 整店一次盤；有貨架分別 → storeroom 帶貨架代碼（A1 每筆同時帶兩值）。
5. 該店無批次 → 200 `data:[]`（**唔係 404／-999**，R-19）。
6. 帶 stock_type → 400 fail-closed（R-24）。

### 1.4 Expected outcome

| # | 條件 | 期望 |
|---|---|---|
| EO-A1-01 | 正常（store=WTESTSSU01）| 200；resp_code=200；resp_err_code=0；data[] 非空；每筆 8 欄齊；含 410060／MIXED／PIJ-WTESTSSU01-00001 |
| EO-A1-02 | 無批次（store=NO-SUCH-STORE）| 200；resp_code=200；resp_err_code=0；data==[] |
| EO-A1-03 | 缺 store／device_id／login_id | 400；resp_message 指明欠哪欄 |
| EO-A1-04 | 請求帶 stock_type | 400；resp_err_code=0；resp_message 指明唔准帶 |
| EO-A1-05 | 無 ticket | 401（Authorization has been denied）|
| EO-A1-06 | 欄名 | `batch_seq_no` 在；`seq_no` 不在；全 snake_case |

### 1.5 標準 log（A1）

- **ledger**：`api_ledger`（corr_id, api='A1', store, device_id, login_id, http_status, resp_code, resp_err_code, resp_id, row_count=len(data), created_at）＋`st_batch_snapshot`（batch_seq_no, stock_type, warehouse, storeroom, batch_doc_no, as_of）。
- **process_log**：action=`A1.GetBatchList`；result=PASS/FAIL；elapsed_ms。
- **error_log**：400（field=store/device_id/login_id 或 stock_type）；401；500。

---

## 2. A2 CreateRefreshClosing（POST）

### 2.1 輸入 parameters

| 欄位 | 型別 | 長度 | 必填 | 可空 | 值域／例 |
|---|---|---|---|---|---|
| store | String | 20 | Y | N | WTESTSSU01 |
| device_id | Integer | — | Y | N | 1 |
| login_id | String | 50 | Y | N | W9999 |
| closing_type | Integer | — | Y | N | **0=Create／1=Refresh**；其他 → 400 |
| batch_seq_no | Integer | — | Y | N | 410060 |
| closing_id | Integer | 20 | Y | **可空 Y** | closing_type=1 時**必填**；缺 → 400 |

> 帶 stock_type → 400 fail-closed（R-24）。

### 2.2 回應 data（Closing Data Object，4 欄）

| 欄位 | 型別 | 長度 | 說明 | 例 |
|---|---|---|---|---|
| closing_id | Integer | 20 | 盤點鎖盤 id | 1 |
| closing_dt | String | — | 建立時間 | 2026-01-08 10:43:01.893 |
| batch_desc | String | 100 | 批次描述 | WTESTSSU01每日點機 |
| batch_doc_no | String | 50 | 批次單號（同 A1）| PIJ-WTESTSSU01-00001 |

### 2.3 業務過程場景

1. `closing_type=0` Create：同店同批次未有未結 closing → 200 + closing_id；同時鎖定盤點範圍（貨品集合），庫存數值唔鎖。
2. 同批次重複 Create → 409，resp_err_code=-996（庫存重複計算）。
3. `closing_type=1` Refresh：closing_id 必填 → 200，回**同一個 closing_id**，closing_dt 更新。
4. Refresh 非當日 closing → 409，resp_err_code=-997（庫存計算日期必須為當天）。
5. batch 不存在 → 404，resp_err_code=-999。
6. 缺 closing_id（Refresh）→ 400；closing_type 越界 → 400；帶 stock_type → 400。

### 2.4 Expected outcome

| # | 條件 | 期望 |
|---|---|---|
| EO-A2-01 | Create closing_type=0 | 200；data.closing_id>0；closing_dt 非空；batch_doc_no == A1 該批 |
| EO-A2-02 | 重複 Create 同批 | 409；resp_err_code=-996 |
| EO-A2-03 | Refresh closing_type=1 + closing_id | 200；data.closing_id == Create 的 closing_id |
| EO-A2-04 | Refresh 缺 closing_id | 400；resp_message 指明 closing_id |
| EO-A2-05 | 不存在 batch_seq_no | 404；resp_err_code=-999 |
| EO-A2-06 | Refresh 非當日 | 409；resp_err_code=-997 |
| EO-A2-07 | 帶 stock_type | 400；resp_err_code=0 |
| EO-A2-08 | closing_type=2 | 400 |

### 2.5 標準 log（A2）

- **ledger**：`closing`（closing_id, store, batch_seq_no, batch_doc_no, closing_dt, state=Created/Refreshed, created_at）＋`api_ledger`。
- **process_log**：action=`A2.Create`／`A2.Refresh`。
- **error_log**：-996／-997／-999／400。

---

## 3. A3 GetItemMaster（GET）

### 3.1 輸入 parameters

| 欄位 | 型別 | 長度 | 必填 | 可空 | 值域／例 |
|---|---|---|---|---|---|
| store | String | 20 | Y | N | WTESTSSU01 |
| device_id | Integer | — | Y | N | 1 |
| login_id | String | 50 | Y | N | W9999 |
| item_category | String | 500 | N | **Y** | POS 模板 filter：`MOB\|COM\|CAM`（**原樣傳**，R-21）|
| product_group | String | 500 | N | **Y** | POS 模板 filter：`<>DAC&<>LAC`（**原樣傳**）|

> 唔帶參數＝唔篩選＝該店全部貨品（**店級貨品主檔**，R-22；唔受批次限制）。
> 帶 stock_type → 400 fail-closed（R-24）。

### 3.2 回應 data[]（Item Master Data Object，12 欄）

| 欄位 | 型別 | 長度 | 說明 | 例 |
|---|---|---|---|---|
| item_no | String | 50 | 貨號 | HOM-MCHI-H000782 |
| colour | String | 50 | 顏色 | BROWN |
| size_code | String | 50 | **新增** 尺碼（一般 NIL）| (NIL) |
| item_desc | String | 500 | 描述 | #Machino P01… |
| category | String | 50 | 類別 | ACC |
| product_group | String | 50 | 產品組 | OTH |
| brand | String | 50 | 品牌 | MCHI |
| model | String | 50 | 型號 | P01 |
| barcode | String | 50 | 條碼 | 4897091633042 |
| tracking_code | String | 50 | 追蹤碼（IMEI／SN）| （可空）|
| unit_code | String | 10 | **新增** 單位 | PCS |
| retail_price | Decimal | 18,4 | **新增** 零售價（Var Amt 用）| 699.0000 |

### 3.3 業務過程場景

1. 無 filter → 回該店全部貨品（12 欄逐欄）。
2. `item_category=MOB|COM|CAM` → 只回該三類（OR 並集）。
3. `product_group=<>DAC&<>LAC` → 排除 DAC 且排除 LAC（AND 排除）。
4. filter 由 POS Server 解析；盤點槍**原樣傳字串**（唔 split／唔解讀）；逗號寫法唔等價（R-21）。
5. 篩選只影響回傳子集，唔改範圍定義；不帶＝唔篩選。

### 3.4 Expected outcome

| # | 條件 | 期望 |
|---|---|---|
| EO-A3-01 | 無 filter | 200；data[] 非空；每筆 12 欄齊；retail_price 4 位小數 |
| EO-A3-02 | item_category=ACC | 全部 category==ACC |
| EO-A3-03 | item_category=MOB\|COM\|CAM | category∈{MOB,COM,CAM} |
| EO-A3-04 | product_group=<>DAC&<>LAC | 無 product_group∈{DAC,LAC} |
| EO-A3-05 | 無 filter vs 有 filter | 有 filter 結果 ⊂ 無 filter 結果 |
| EO-A3-06 | 帶 stock_type | 400 |
| EO-A3-07 | 缺 store | 400 指名 |

### 3.5 標準 log（A3）

- **ledger**：`st_item_master_snapshot`（item_no, colour, size_code, category, product_group, retail_price, as_of）＋`api_ledger`（row_count）。
- **process_log**：action=`A3.GetItemMaster`；filter 原字串（detail）。
- **error_log**：400。

---

## 4. A4 GetClosingInventory（GET）

### 4.1 輸入 parameters

| 欄位 | 型別 | 長度 | 必填 | 可空 | 值域／例 |
|---|---|---|---|---|---|
| closing_id | Integer | 20 | Y | N | 1 |
| store | String | 20 | Y | N | WTESTSSU01 |
| device_id | Integer | — | Y | N | 1 |
| login | String | 50 | Y | N | W9999（**A4–A6 用 login，唔係 login_id**）|

> 帶 stock_type → 400 fail-closed（R-24）。

### 4.2 回應 data[]（Closing Inventory Data Object，7 欄）

| 欄位 | 型別 | 長度 | 說明 | 例 |
|---|---|---|---|---|
| closing_id | Integer | 20 | 鎖盤 id | 1 |
| category | String | 50 | 類別 | ACC |
| item_no | String | 50 | 貨號 | HOM-MCHI-H000782 |
| colour | String | 50 | 顏色 | BROWN |
| size_code | String | 50 | 尺碼 | (NIL) |
| serial_no | String | 50 | SN／IMEI | ABC123 |
| qty | Number | — | **呼叫當下即時庫存** | 1 |

### 4.3 業務過程場景

1. 首次呼叫 → data[] ＝ `closing_id` 鎖定嘅盤點範圍（A2 建 closing 當刻全店 LOT 快照，R-23）。
2. 盤點期間後台賣出 1 件 → 再叫：**貨品集合＋行數不變**（範圍鎖定），該品 `qty` −1（即時值，AC-05）。
3. 對應後台 Stock Take Detail 的 Qty 欄；後台按 Refresh Ori Qty 會以本次 qty 覆寫 Ori Qty（AC-10 前置）。
4. closing 不存在／不屬該店 → 404，resp_err_code=-999。
5. 缺 closing_id → 400；帶 stock_type → 400；用錯名 login_id → 400。

### 4.4 Expected outcome

| # | 條件 | 期望 |
|---|---|---|
| EO-A4-01 | 首次呼叫 | 200；data[] 非空；每筆 7 欄；closing_id == 請求值 |
| EO-A4-02 | 兩次呼叫（中間有銷售）| 集合／行數不變；qty 變 |
| EO-A4-03 | 兩個 closing | 各自範圍，按 closing_id 隔離 |
| EO-A4-04 | closing 不存在 | 404；resp_err_code=-999 |
| EO-A4-05 | 帶 stock_type | 400 |
| EO-A4-06 | 缺 closing_id／錯名 login_id | 400 |

### 4.5 標準 log（A4）

- **ledger**：`st_closing_inventory_snapshot`（closing_id, item_no, colour, size_code, serial_no, qty, as_of）＋`api_ledger`（row_count）。
- **process_log**：action=`A4.GetClosingInventory`。
- **error_log**：-999／400。

---

## 5. A5 GetClosingInventoryLookup（GET）

### 5.1 輸入 parameters

| 欄位 | 型別 | 長度 | 必填 | 可空 | 值域／例 |
|---|---|---|---|---|---|
| closing_id | Integer | 20 | Y | N | 1 |
| store | String | 20 | Y | N | WTESTSSU01 |
| device_id | Integer | — | Y | N | 1 |
| login | String | 50 | Y | N | W9999 |
| key_val | String | 50 | **Y** | N | barcode／serial_no／item_no，例 A315G |
| key_type | Integer | — | **Y** | N | **1=SN/IMEI、2=Barcode**（只准 1／2）|
| key_scan | Integer | — | **Y** | N | **1=scan、3=item_no**（只准 1／3）|

> 400 原文：缺 key_val → `key_val is required`；key_type 錯 → `key_type must be 1 or 2`；key_scan 錯 → `key_scan must be 1 or 3`。
> 帶 stock_type → 400 fail-closed（R-24）。

### 5.2 回應 data[]（Closing Inventory Lookup Data Object，**固定 10 欄**；無 CreateBy）

| # | 欄位 | 型別 | 長度 | 說明 | 例 |
|---|---|---|---|---|---|
| 1 | closing_id | Integer | 20 | 鎖盤 id | 1 |
| 2 | key_val | String | 50 | key 值 | ABC123 |
| 3 | key_type | Int | — | 1／2 | 1 |
| 4 | key_scan | Int | — | 1／3 | 1 |
| 5 | category | String | 50 | 類別 | ACC |
| 6 | item_no | String | 50 | 貨號 | HOM-MCHI-H000782 |
| 7 | colour | String | 50 | 顏色 | BROWN |
| 8 | size_code | String | 50 | **新增** 尺碼 | (NIL) |
| 9 | item_type | String | 1 | **新增**：I = IMEI／S = SN／A = ACC／U = Unknown | I |
| 10 | has_sn | Int | — | 0／1 | 1 |

### 5.3 key 四組合對照

| key_val | key_type | key_scan | Item type |
|---|---|---|---|
| serial_no | 1 | 1 | SN item |
| item_no | 1 | 3 | SN item |
| barcode | 2 | 1 | Barcode item |
| item_no | 2 | 3 | Barcode item |

### 5.4 item_type 判定（§7，R-17）

| item_type | 判定 |
|---|---|
| I | tracking_code 為 15 位數字（IMEI）|
| S | tracking_code 有值非 IMEI（SN）|
| A | category=ACC |
| U | 其餘（Unknown）|

### 5.5 業務過程場景

1. 掃 barcode（key_type=2, key_scan=1）→ 命中 1 筆，10 欄。
2. 掃 IMEI（key_type=1, key_scan=1）→ item_type=I；掃 SN → S。
3. 按貨號查（key_type=1, key_scan=3 → SN item；key_type=2, key_scan=3 → Barcode item）。
4. 查無 → **200 `data:[]`**（盤點槍列 Barcode Not Found；唔係 404）。
5. 缺 key_val／key_type 錯／key_scan 錯 → 400（原文訊息）；帶 stock_type → 400。
6. 回應逐項只有 10 欄（無 CreateBy／create_by）。

### 5.6 Expected outcome

| # | 條件 | 期望 |
|---|---|---|
| EO-A5-01 | barcode 掃碼 | 200；data 1 筆；10 欄齊 |
| EO-A5-02 | IMEI（15 位） | item_type=I |
| EO-A5-03 | SN | item_type=S |
| EO-A5-04 | item_no + key_type=1 + key_scan=3 | 命中（SN item）|
| EO-A5-05 | item_no + key_type=2 + key_scan=3 | 命中（Barcode item）|
| EO-A5-06 | category=ACC | item_type=A |
| EO-A5-07 | 查無 | 200；data==[] |
| EO-A5-08 | 缺 key_val | 400 `key_val is required` |
| EO-A5-09 | key_type=3／key_scan=2 | 400 `key_type must be 1 or 2`／`key_scan must be 1 or 3` |
| EO-A5-10 | 帶 stock_type | 400；回應無 create_by |

### 5.7 標準 log（A5）

- **ledger**：`st_lookup_log`（corr_id, closing_id, key_val, key_type, key_scan, hit_count, item_no, item_type）＋`api_ledger`。
- **process_log**：action=`A5.GetClosingInventoryLookup`。
- **error_log**：400（field=key_val／key_type／key_scan）。

---

## 6. A6 UpdateStockCountResult（POST）

### 6.1 輸入 parameters

| 欄位 | 型別 | 長度 | 必填 | 可空 | 值域／例 |
|---|---|---|---|---|---|
| closing_id | Integer | 20 | Y | N | 1 |
| store | String | 20 | Y | N | WTESTSSU01 |
| device_id | Integer | — | Y | N | 1 |
| login | String | 50 | Y | N | W9999 |
| count_seq_no | Integer | — | Y | N | 1（**新增**；唯一鍵＝closing_id＋device_id，R-15）|
| cnt_result | Object[] | — | Y | **N（不可空）** | ≥1 行；空 → 400 |
| cnt_result[].item_no | String | 50 | Y | N | HOM-MCHI-H000782 |
| cnt_result[].colour | String | 50 | Y | N | BROWN |
| cnt_result[].size_code | String | 50 | Y | Y | (NIL) |
| cnt_result[].serial_no | String | 50 | Y | Y | ABC123 |
| cnt_result[].new_qty | Number（整數）| — | Y | N | 4 |
| cnt_result[].item_type | String | 1 | Y | N | I／S／A／U（POS 以自己判定為準，R-18）|
| cnt_result[].not_received | Integer | — | Y | N | 0／1（U 類）|

> **禁止**：`stock_type`、`batch_seq_no` → **400 fail-closed**（R-24）。
> 合併鍵（merge key）＝ `item_no + colour + size_code + serial_no`；同鍵重複 → 整筆 400。

### 6.2 回應 data（Stocktake Result Object）

| 欄位 | 型別 | 說明 |
|---|---|---|
| closing_id | Integer(20) | 鎖盤 id |
| revise_no | Integer | closing 級成功上傳版本號（每成功一次 +1；全拒不遞增）|
| accepted_lines | Integer | response_code=200 行數 |
| rejected_lines | Integer | 其餘行數；accepted＋rejected＝上報行數 |
| line_result | Object[]（**8 欄**，R-18）| 逐行（含被拒）|
| var_summary | Object（5 欄）| 差異彙總 |
| cnt_result | Object[]（11 欄）| 每行差異明細（只列成功行）|

### 6.3 回應 line_result[]（8 欄）

| 欄位 | 型別 | 說明 |
|---|---|---|
| line_nbr | Integer | 請求行序（1-based）|
| item_no | String(50) | 回顯 |
| colour | String(50) | 回顯 |
| size_code | String(50) | 回顯 |
| serial_no | String(50) | 回顯 |
| item_type | String(1) | **新增** I／S／A／U（POS 判定）|
| not_received | Integer | **新增** U 類 0／1；非 U＝0 |
| response_code | Integer | 200／795–799（無數字以外的描述文字）|

### 6.4 response_code（數值碼；無 reject_reason）

| code | 含義 |
|---|---|
| 200 | In batch（OK）→ 計入 cnt_result[]／var_summary |
| 799 | IMEI／SN 非盤點範圍，但同舖庫存 |
| 798 | Barcode 非盤點範圍，但同舖庫存 |
| 797 | Unknown SN（非範圍，屬於／出售於某 location）|
| 796 | Unknown（屬 barcode 貨但非盤點範圍）|
| 795 | Unknown（非有效 barcode）|

### 6.5 回應 var_summary（5 欄）

| 欄位 | 型別 | 說明 |
|---|---|---|
| total_ori_qty | Integer | 原始帳面合計 |
| total_new_qty | Integer | 實盤合計 |
| total_var_qty | Integer | 差異合計 |
| total_var_amt | Decimal 18,4 | 差異金額合計（**零售價計**）|
| over_threshold_lines | Integer | 超門檻行數（**\|var_qty\|>1 或 成本差異>HK$500**；等於唔算；成本用內部 unit_cost，R-16）|

### 6.6 回應 cnt_result[]（11 欄；只列成功行）

| 欄位 | 型別 | 說明 |
|---|---|---|
| item_no | String 50 | 貨號 |
| colour | String 50 | 顏色 |
| size_code | String 50 | 尺碼（可空 Y）|
| serial_no | String 50 | SN／IMEI |
| ori_qty | Integer | 原始帳面數（差異基準見 6.8）|
| qty | Integer | 當下即時庫存 |
| new_qty | Integer | 實盤數 |
| var_qty | Integer | 差異數 |
| ori_amount | Decimal 18,4 | 原始帳面金額（retail_price）|
| new_amount | Decimal 18,4 | 實盤金額（retail_price）|
| var_amt | Decimal 18,4 | 差異金額（retail_price）|

### 6.7 業務過程場景（A6 主鏈）

1. **主驗收**：count_seq_no=1，cnt_result 2 行成功 → 200；revise_no=1；accepted_lines=2；rejected_lines=0；line_result 2×8 欄；var_summary 5 欄；cnt_result 2×11 欄。
2. **逐行 795–799**：7 行（2 成功＋5 拒）→ accepted=2／rejected=5；response_code 序列 200,200,799,798,797,796,795；被拒不入 cnt_result／var_summary。
3. **全拒**：200；accepted=0；rejected=N；line_result 全非 200；cnt_result=[]；var_summary 全 0；**revise_no 不遞增**；不落地；**不佔用 count_seq_no**。
4. **重盤**：同 closing＋同 device 用 count_seq_no=2 → revise_no=2；上一版保留；該槍最新版為準（R-15）。
5. **重複 count_seq_no**（同 closing＋同 device）→ **409**；不覆蓋上一版；revise_no 不變。
6. **多槍並行**：device_id=2 同 closing 同 merge key → 數量累加（2＋1＝3）；revise_no closing 級 +1；closing 最終＝各 device 最新版按 merge key 累加（R-15）。
7. **重複合併鍵**（同 item_no+colour+size_code+serial_no 兩行）→ **400**；resp_err_code=0；data 零行骨架（accepted_lines=0、rejected_lines=0、var_summary=[]、cnt_result=[]）；resp_message 指明重複鍵＋行號；0 行寫入。
8. **差異基準（AC-10）**：未 Refresh Ori Qty → `var = new − ori`；Refresh 過 → `var = new − qty`（Ori←Qty，即時重算）。
9. **門檻（R-16）**：`|var_qty|>1` 或 `|unit_cost×var_qty|>HK$500` → over_threshold_lines；等於 ±1 或 =HK$500 唔算超。
10. **金額欄＝零售價（R-16）**：ori_amount＝ori_qty×retail_price；new_amount＝new_qty×retail_price；var_amt＝var_qty×retail_price；**唔用 unit_cost**。
11. **四類貨品＋not_received（R-18）**：I／S／A／U；line_result 帶 item_type＋not_received；U 類 0／1；非 U＝0；請求帶的 item_type／not_received 以 POS 判定為準。
12. **拆盤點單（R-20）**：A6 上傳當下按 acclot 判類 → 逐 stock_type 拆單：原單號＝`batch_doc_no`（PIJ-…-00001）＋後綴（DOA→…DOA、TI→…TI）；原單不再保留該類貨；BillNo 長度＝batch_doc_no 最大長度＋3。
13. **-999／-998**：closing 不存在 → 404 -999；已關帳（closing_dt 非當日）→ 409 -998。
14. **帶 stock_type／batch_seq_no** → 400 fail-closed（R-24）。
15. **結構錯誤**：缺 count_seq_no／cnt_result 空／缺必填 → 400（不出 line_result）。
16. **500** → data 零行骨架：closing_id、revise_no（現行版本，不變）、accepted_lines=0、rejected_lines=0、var_summary=[]、cnt_result=[]；整筆 0 行寫入。

### 6.8 差異基准公式

| 情境 | 公式 |
|---|---|
| 未按 Refresh Ori Qty | `var_qty = new_qty − ori_qty`；`var_amt = var_qty × retail_price` |
| 按過 Refresh Ori Qty | `ori_qty ← qty（按下當下）`；`var_qty = new_qty − qty`；`var_amt = var_qty × retail_price` |
| 門檻 | `|var_qty| > 1` **或** `|var_qty × unit_cost| > 500`（成本，內部；等於唔算）|

### 6.9 Expected outcome（摘要，全量見 D4）

| # | 條件 | 期望 |
|---|---|---|
| EO-A6-01 | count_seq_no=1 正常 2 行 | 200；revise_no=1；accepted=2；rejected=0；line_result 8 欄；var_summary 5 欄；cnt_result 11 欄 |
| EO-A6-02 | 7 行含 795–799 | accepted=2；rejected=5；response_code 序列正確；被拒唔入 cnt_result |
| EO-A6-03 | 全拒 | 200；accepted=0；rejected=N；var_summary 全 0；cnt_result=[]；revise_no 不升 |
| EO-A6-04 | count_seq_no=2 | revise_no=2；上一版保留 |
| EO-A6-05 | 重複 count_seq_no | 409；不覆蓋；revise_no 不變 |
| EO-A6-06 | 兩槍同鍵 | 2＋1＝3 累加 |
| EO-A6-07 | 重複合併鍵 | 400；resp_err_code=0；data 零行骨架 |
| EO-A6-08 | 差異基準 | 未 refresh：new−ori；refresh 後：new−qty |
| EO-A6-09 | 超門檻 | over_threshold_lines 與後台高亮一致；等於唔算 |
| EO-A6-10 | 金額欄 | retail_price 計；非 unit_cost |
| EO-A6-11 | 四類貨品 | item_type I/S/A/U；U 類 not_received 0/1 |
| EO-A6-12 | 拆單 | batch_doc_no＋DOA/TI 後綴；原單唔保留 |
| EO-A6-13 | -999／-998 | 404 -999；409 -998 |
| EO-A6-14 | 帶 stock_type／batch_seq_no | 400 |
| EO-A6-15 | 結構錯誤 | 400；不出 line_result |
| EO-A6-16 | 500 | data 零行骨架；0 行寫入 |

### 6.10 標準 log（A6）

- **ledger**：`st_count_result`（closing_id, revise_no, count_seq_no, device_id, accepted_lines, rejected_lines）＋`st_count_line`（11 欄）＋`st_split_doc`（batch_doc_no, suffix, stock_type）＋`api_ledger`。
  行數守恆：`accepted_lines + rejected_lines == len(cnt_result 請求)`；被拒行唔入 cnt_result。
- **process_log**：action=`A6.Validate`／`A6.Apply`／`A6.Split`。
- **error_log**：795–799（line_nbr）、-999、-998、400（field）、409（count_seq_no）、500。

---

## 7. 對照：R-15..R-24 套用位置

| 裁定 | 本文件落點 |
|---|---|
| R-15 | §6.1 count_seq_no 唯一鍵；§6.7 #4/#5/#6 |
| R-16 | §6.5 門檻；§6.6 金額欄；§6.8 公式 |
| R-17 | §5.4 item_type 判定 |
| R-18 | §6.2 line_result 8 欄；§6.3；§6.7 #11 |
| R-19 | §1.3 #5；§0.2（-999 唔用於 A1）|
| R-20 | §6.7 #12 |
| R-21 | §3.1 filter 原樣傳 |
| R-22 | §3.1 店級主檔 |
| R-23 | §4.3 closing 鎖定範圍 |
| R-24 | §1.1／§2.1／§3.1／§4.1／§5.1／§6.1「禁止欄 → 400」|
