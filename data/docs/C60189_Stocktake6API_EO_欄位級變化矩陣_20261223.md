# C-團隊主管 60189｜Stocktake 6 API — EO 欄位級變化矩陣（Expected Outcome by Column-Level Variation）（20261223）

- `contract_version`: 2026-11-21.1
- `task-id`: task_5d8a66f56dba9df51116cc9b
- 產出：C-團隊主管（60189；waker 59624975e951）／2026-12-23 09:xx HKT（補做：質量覆核後之欄位級 EO 強化）
- 用途：回答「expected outcome by columns level — 每個變化都要說明」
- 真源：V2.2 規格書 `d94ba442…`、10 問裁定 `9b92d1ad…`、D3 column-level 強化、D4 場景 I/O 驗收清單
- 讀法：**每一行 = 一個欄位變化 → 明確的 HTTP／resp_code／resp_err_code／回應欄位變化／log 變化**；驗收時逐行機檢，唔准跳格。

---

## 0. 通用（6 支 API 共用）

### 0.1 認證／請求層變化

| 變化 | HTTP | resp_code | 回應 | data | log |
|---|---|---|---|---|---|
| 無 Authorization | 401 | 401 | `{"message":"Authorization has been denied."}`（無信封樣例）| 無 | error_log 401 |
| 無效／過期 ticket | 401 | 401 | 同上 | 無 | error_log 401 |
| 有效 ticket（7 日）| — | — | 進入業務驗證 | — | — |
| Body 非法 JSON（POST）| 400 | 400 | 指明格式錯 | 無 | error_log 400 |
| 請求帶 `stock_type`（任何值）| **400** | 400 | resp_err_code=0；resp_message 指明唔准帶 | 無 | error_log 400（field=stock_type）|
| A6 請求帶 `batch_seq_no` | **400** | 400 | 同上 | 無 | error_log 400（field=batch_seq_no）|

### 0.2 信封欄位 × 結果種類（所有 API）

| 信封欄位 | 200 成功 | 400 | 404 | 409（-996／-997／-998）| 409（A6 重複 count_seq_no）| 500 |
|---|---|---|---|---|---|---|
| resp_code | 200 | 400 | 404 | 409 | 409 | 500 |
| resp_message | `Success` | 指明缺哪欄／格式（例 `store is required`）| 可讀文字 | 例 `[-996] …` | 可讀文字 | 可讀文字 |
| resp_id | 遞增序號 | 遞增序號 | 遞增序號 | 遞增序號 | 遞增序號 | 遞增序號 |
| resp_timestamp | 當下 | 當下 | 當下 | 當下 | 當下 | 當下 |
| resp_err_code | **0** | **0** | **-999** | **-996／-997／-998** | **0** | **0** |
| data | 各 API 定義 | 無 | 無 | 無（A6 零行骨架）| A6 零行骨架 | A6 零行骨架 |

> 判定優先序：先存在性（404／-999），再狀態（409／-996、-997、-998）。

### 0.3 欄名規則變化

| 寫法 | 結果 |
|---|---|
| snake_case（`item_no`／`key_type`／`batch_seq_no`…）| 接受 |
| PascalCase（`ItemNo`／`KeyType`／`CreateBy`…）| 不接受（§14 #1）→ 400 |
| A1–A3 用 `login_id`；A4–A6 用 `login` | 錯名 → 400（該欄缺）|
| A5 回應 `create_by`／`CreateBy` | 不存在（固定 10 欄）|

---

## 1. A1 GetBatchList

### 1.1 請求欄位變化

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | resp_message（要點）| data 變化 |
|---|---|---|---|---|---|---|
| store | 有批次店（例 WTESTSSU01）| 200 | 200 | 0 | Success | data[] 非空（每筆 8 欄）|
| store | 無批次店（例 NO-SUCH-STORE）| **200** | 200 | 0 | Success | **data == []**（R-19；唔係 404／-999）|
| store | 缺 | 400 | 400 | 0 | `store is required` | — |
| store | 空字串 | 400 | 400 | 0 | 指明 store | — |
| store | 超長（>20）| 400 | 400 | 0 | 格式錯 | — |
| device_id | 正常（Integer）| 200 | 200 | 0 | Success | 正常 |
| device_id | 缺 | 400 | 400 | 0 | 指明 device_id | — |
| device_id | 非整數 | 400 | 400 | 0 | 格式錯 | — |
| login_id | 正常 | 200 | 200 | 0 | Success | 正常 |
| login_id | 缺 | 400 | 400 | 0 | 指明 login_id | — |
| login_id | 錯用 `login`（A4–A6 欄名）| 400 | 400 | 0 | login_id 缺失 | — |
| stock_type | 任何值（SOH／DOA／MIXED…）| **400** | 400 | 0 | 指明唔准帶 stock_type（R-24）| — |
| — | 無／壞 ticket | 401 | 401 | — | Authorization has been denied | — |

### 1.2 回應欄位變化（data[] 每筆 8 欄）

| 欄位 | 什麼時候變 | 期望值／規則 |
|---|---|---|
| store_no | 每批＝請求 store | 同店多批同一值（例 WTESTSSU01）|
| batch_seq_no | 逐批不同；固定（＝A2／A6 `batch_seq_no`）| 例 410060；**欄名係 batch_seq_no，唔係 seq_no** |
| batch_name | 逐批 | 例 WTESTSSU01MOB |
| batch_desc | 逐批；可空字串（key 必須存在）| 例 WTESTSSU01每日點機 |
| batch_doc_no | 逐批；**拆單原單號真源** | 例 `PIJ-WTESTSSU01-00001` |
| stock_type | 跟批次貨品組成變 | 全 SOH→`SOH`；全 DOA→`DOA`；跨類→`MIXED`；（全 TI→Q-A1-04 待確認）|
| warehouse | 逐批 | 倉／位置代碼（例 WTESTSSU01）|
| storeroom | 跟範圍變 | 與 warehouse 同值＝整店一次盤；不同＝貨架代碼 |
| （全欄）| — | `seq_no` 唔存在；無 PascalCase key |

---

## 2. A2 CreateRefreshClosing

### 2.1 請求欄位變化

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | 效果 |
|---|---|---|---|---|---|
| closing_type | `0`（Create）＋有效的 store／device_id／login_id／batch_seq_no；未有未結 closing | 200 | 200 | 0 | 回 closing_id、closing_dt、batch_desc、batch_doc_no；範圍鎖定 |
| closing_type | `0` 但同店同批已有未結 closing | **409** | 409 | **-996** | 不建立；回 -996 |
| closing_type | `0` 但 batch_seq_no 不存在 | **404** | 404 | **-999** | — |
| closing_type | `0` 但缺 batch_seq_no | 400 | 400 | 0 | 指明 batch_seq_no |
| closing_type | `1`（Refresh）＋closing_id（同一店、當日）| 200 | 200 | 0 | **closing_id 不變**；closing_dt 更新（Q-A2-10 待確認詳細）；batch_desc／batch_doc_no 同批 |
| closing_type | `1` 但缺 closing_id | 400 | 400 | 0 | 指明 closing_id |
| closing_type | `1` 但 closing_id 不存在／不屬該店 | 404 | 404 | **-999** | — |
| closing_type | `1` 但 closing 非當日 | **409** | 409 | **-997** | 庫存計算日期必須為當天 |
| closing_type | 2／-1／其他越界值 | 400 | 400 | 0 | Q-A2-07 待確認（先用 400）|
| closing_type | 缺 | 400 | 400 | 0 | 指明 closing_type |
| store／device_id／login_id | 缺任一 | 400 | 400 | 0 | 指明該欄 |
| stock_type | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| — | 同日重複 Refresh 同參數 | — | — | — | Q-A2-05 冪等性待確認 |

### 2.2 回應欄位變化（data 4 欄）

| 欄位 | Create | Refresh |
|---|---|---|
| closing_id | 新配（>0）| **同原 closing_id** |
| closing_dt | 建立當下 | 更新（每次 Refresh 更新 closing 時間；Q-A2-10）|
| batch_desc | 同 A1 該批 | 同 A1 該批 |
| batch_doc_no | 同 A1 該批（`PIJ-…`）| 同 A1 該批 |

### 2.3 狀態變化（對下游欄位的影響）

| 事件 | 影響 |
|---|---|
| A2 Create 成功 | 盤點範圍鎖定（之後 A4 貨品集合／行數固定）；庫存數值不鎖（qty 仍隨銷售變）|
| A2 Refresh 成功 | 同一 closing_id；Refresh 後差異基準轉「new − qty」（見 A6)|

---

## 3. A3 GetItemMaster

### 3.1 請求欄位變化

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | data 變化 |
|---|---|---|---|---|---|
| （無 filter）| 不帶 item_category、product_group | 200 | 200 | 0 | 該店全部貨品；每筆 12 欄 |
| item_category | `ACC` | 200 | 200 | 0 | 只回 category==ACC 的貨品 |
| item_category | `MOB\|COM\|CAM` | 200 | 200 | 0 | OR 並集（category ∈ 該三類）|
| item_category | `MOB,COM`（逗號寫法）| — | — | — | 唔等價（R-21）；非模板語法 → 以 POS 解析為準（預計 0 命中）|
| item_category | 未知值 `ZZZ` | 200 | 200 | 0 | 0 命中 → data:[]（假設）|
| item_category | 空字串 | 200 | 200 | 0 | 視為不帶（待確認）|
| product_group | `<>DAC&<>LAC` | 200 | 200 | 0 | AND 排除：無 DAC、無 LAC |
| 兩者同帶 | item_category＋product_group | 200 | 200 | 0 | 以 POS Server 解析為準（交集）|
| filter | 長度 >500 | 400 | 400 | 0 | 格式錯 |
| store／device_id／login_id | 缺任一 | 400 | 400 | 0 | 指明該欄 |
| stock_type | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| — | 無／壞 ticket | 401 | 401 | — | Authorization has been denied |

### 3.2 回應欄位變化（data[] 每筆 12 欄）

| 欄位 | 變化規則 |
|---|---|
| item_no | 逐貨品 |
| colour | 逐貨品 |
| size_code | 逐貨品；一般 `(NIL)`（盤點槍端無尺碼）|
| item_desc | 逐貨品 |
| category | 逐貨品（受 item_category filter 影響）|
| product_group | 逐貨品（受 product_group filter 影響）|
| brand／model | 逐貨品 |
| barcode | 逐貨品 |
| tracking_code | 逐貨品（可空；IMEI／SN 用）|
| unit_code | 逐貨品（新增；例 PCS）|
| retail_price | Decimal 18,4（4 位小數）；例 699.0000；**用嚟計 A6 金額欄** |

---

## 4. A4 GetClosingInventory

### 4.1 請求欄位變化

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | data 變化 |
|---|---|---|---|---|---|
| 全部正常 | closing_id 存在＋同店＋當日 | 200 | 200 | 0 | data[]＝closing 鎖定範圍；每筆 7 欄 |
| （同一 closing）| 兩次呼叫之間後台賣出 1 件 | 200 | 200 | 0 | **集合／行數不變**；該品 `qty` −1（即時）|
| （同一 closing）| 後台按 Refresh Ori Qty | — | — | — | A4 本身回應不變；後台 Ori Qty ← 該次回傳 qty（A6 var 基準轉換）|
| closing_id | 不存在 | **404** | 404 | **-999** | — |
| closing_id | 屬別店（store 不匹配）| **404** | 404 | **-999** | — |
| closing_id | 缺 | 400 | 400 | 0 | 指明 closing_id |
| store／device_id／login | 缺任一 | 400 | 400 | 0 | 指明該欄 |
| login | 錯名用 `login_id` | 400 | 400 | 0 | 指明 login |
| stock_type | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| — | 無／壞 ticket | 401 | 401 | — | — |

### 4.2 回應欄位變化（data[] 每筆 7 欄）

| 欄位 | 變化規則 |
|---|---|
| closing_id | ＝請求 closing_id（全部行同一值）|
| category／item_no／colour／size_code／serial_no | 逐貨品（closing 鎖定範圍）|
| qty | **即時值**：每次呼叫可取當下庫存；銷售／調撥 → 變；非範圍 → 無此行 |
| （行數）| ＝closing 鎖定範圍行數（建 closing 當刻全店 LOT 快照，R-23）|

---

## 5. A5 GetClosingInventoryLookup

### 5.1 key 組合變化（4 組合 × 命中結果）

| key_type | key_scan | key_val 例子 | 命中類型 | 回應 data |
|---|---|---|---|---|
| 1 | 1 | serial_no／IMEI | SN item | 1 筆；item_type 按 §7（IMEI 15 位→I；有值非 IMEI→S）|
| 1 | 3 | item_no | SN item | 1 筆 |
| 2 | 1 | barcode（例 A315G）| Barcode item | 1 筆 |
| 2 | 3 | item_no | Barcode item | 1 筆 |
| 任何合法組合 | | 查無 | — | **200；data:[]**（Barcode Not Found）|

### 5.2 請求欄位變化（逐欄錯誤）

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | resp_message（要點）|
|---|---|---|---|---|---|
| key_val | 缺／空 | 400 | 400 | 0 | **`key_val is required`** |
| key_val | >50 字 | 400 | 400 | 0 | 格式錯 |
| key_type | 缺 | 400 | 400 | 0 | `key_type must be 1 or 2` |
| key_type | 3（或其他）| 400 | 400 | 0 | `key_type must be 1 or 2` |
| key_scan | 缺 | 400 | 400 | 0 | `key_scan must be 1 or 3` |
| key_scan | 2（或其他）| 400 | 400 | 0 | `key_scan must be 1 or 3` |
| closing_id | 不存在／不屬該店 | 404 | 404 | -999 | — |
| closing_id | 缺 | 400 | 400 | 0 | 指明 closing_id |
| store／device_id／login | 缺任一 | 400 | 400 | 0 | 指明該欄 |
| stock_type | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| — | 無／壞 ticket | 401 | 401 | — | — |

### 5.3 回應欄位變化（固定 10 欄，無 create_by）

| 欄位 | 變化規則 |
|---|---|
| closing_id | ＝請求 closing_id |
| key_val | 回顯請求 key_val |
| key_type | 回顯請求 key_type |
| key_scan | 回顯請求 key_scan |
| category | 命中貨品 category |
| item_no | 命中貨品 item_no |
| colour | 命中貨品 colour |
| size_code | 命中貨品 size_code（例 `(NIL)`）|
| item_type | **按 §7**：`I`＝tracking_code 15 位數字；`S`＝tracking_code 有值非 IMEI；`A`＝category=ACC；`U`＝其餘（R-17）|
| has_sn | 有 SN／IMEI → 1；否則 0（Q-A5-08 待正式確認；P-TCSIM-3 transform 採 I/S→1、A/U→0）|

---

## 6. A6 UpdateStockCountResult

### 6.1 請求層／欄位變化

| 欄位 | 變化 | HTTP | resp_code | resp_err_code | 效果 |
|---|---|---|---|---|---|
| closing_id | 缺 | 400 | 400 | 0 | 整筆拒（無 line_result）|
| closing_id | 不存在／不屬該店 | 404 | 404 | **-999** | 整筆零行骨架 |
| closing_id | closing_dt 非當日（已關帳）| 409 | 409 | **-998** | 整筆零行骨架 |
| store／device_id／login | 缺任一 | 400 | 400 | 0 | 指明該欄 |
| login | 錯名 `login_id` | 400 | 400 | 0 | 指明 login |
| count_seq_no | 缺 | 400 | 400 | 0 | 指明 count_seq_no |
| count_seq_no | 同 closing＋同 device **重複** | **409** | 409 | 0 | 不覆蓋上一版；revise_no 不變 |
| count_seq_no | 同 closing＋同 device **更大**（重盤）| 200 | 200 | 0 | 該槍最新版為準；revise_no +1 |
| count_seq_no | 同 closing＋**不同 device** | 200 | 200 | 0 | 按 merge key 累加（2＋1＝3）；revise_no +1（R-15）|
| cnt_result | 缺／空 array | 400 | 400 | 0 | 拒絕 |
| cnt_result[] 一行 | 缺 item_no／colour／size_code／serial_no／new_qty／item_type／not_received 任一 | 400 | 400 | 0 | 指明缺欄 |
| new_qty | 非整數 | 400 | 400 | 0 | 格式錯 |
| new_qty | 0／大過 qty／負數 | — | — | — | Q-A6-24 待確認 |
| 合併鍵 | 重複（兩行同 item_no＋colour＋size_code＋serial_no）| **400** | 400 | **0** | 整筆拒；resp_message 指重複鍵＋行號；data 零行骨架 |
| stock_type | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| batch_seq_no | 帶入 | 400 | 400 | 0 | fail-closed（R-24）|
| — | 無／壞 ticket | 401 | 401 | — | — |
| — | 內部錯 | 500 | 500 | 0 | 整筆零行骨架（§6.5）|

### 6.2 逐行 response_code 變化（每行回應）

| 行條件 | response_code | 入 cnt_result[]？ | 入 var_summary？ | 備註 |
|---|---|---|---|---|
| 成功（在批內）| **200** | ✔ | ✔ | accepted_lines +1 |
| IMEI／SN 非盤點範圍，但同舖庫存 | **799** | ✘ | ✘ | rejected_lines +1 |
| Barcode 非盤點範圍，但同舖庫存 | **798** | ✘ | ✘ | |
| Unknown SN（非範圍，屬於／出售於某 location）| **797** | ✘ | ✘ | |
| Unknown（屬 barcode 貨但非盤點範圍）| **796** | ✘ | ✘ | |
| Unknown（非有效 barcode）| **795** | ✘ | ✘ | |
| **全部行被拒** | 全部 795–799 | — | — | 200；accepted_lines=0；rejected_lines=N；var_summary 全 0；cnt_result=[]；**revise_no 不遞增**；不佔 count_seq_no（可原號重送）|
| 混合（成功＋被拒）| 逐行見上 | 只成功行 | 只成功行 | accepted＋rejected＝上報行數 |

### 6.3 回應欄位變化（data）

| 欄位 | 什麼時候變／變化規則 |
|---|---|
| closing_id | ＝請求 closing_id（骨架都帶）|
| revise_no | 每次**成功**上載 +1（closing 級）；全拒／400／409／500 不變；整筆拒絕骨架帶「現行版本（不變）」|
| accepted_lines | ＝line_result[] 中 response_code==200 的行數（0..N）|
| rejected_lines | ＝N − accepted_lines |
| line_result[] | 每個請求行一項（含被拒）；順序同請求；`line_nbr` 1-based；**8 欄**（line_nbr,item_no,colour,size_code,serial_no,item_type,not_received,response_code）；整筆 400 不出 line_result |
| line_result[].item_type | POS 判定 I／S／A／U（唔信請求值，R-18）|
| line_result[].not_received | U 類 0／1；非 U＝0（POS 判定）|
| line_result[].response_code | 200 或 795–799（只回數值碼，無 reject_reason）|
| var_summary.total_ori_qty | Σ 成功行 ori_qty |
| var_summary.total_new_qty | Σ 成功行 new_qty |
| var_summary.total_var_qty | Σ 成功行 var_qty |
| var_summary.total_var_amt | Σ 成功行 var_amt（零售價計）|
| var_summary.over_threshold_lines | 成功行中 `\|var_qty\|>1` 或 `\|var_qty×unit_cost\|>HK$500` 的行數（**等於唔算**，R-16）|
| cnt_result[] | 只列成功行；**11 欄** |
| cnt_result[].ori_qty | 未按 Refresh Ori Qty → 載入時 Ori；按過 → 按下當下 qty |
| cnt_result[].qty | 當下即時庫存 |
| cnt_result[].new_qty | 請求 new_qty（成功行）|
| cnt_result[].var_qty | 未 refresh：`new_qty − ori_qty`；refresh 後：`new_qty − qty` |
| cnt_result[].ori_amount | `ori_qty × retail_price` |
| cnt_result[].new_amount | `new_qty × retail_price` |
| cnt_result[].var_amt | `var_qty × retail_price`（**唔用 unit_cost**；R-16）|

### 6.4 計算／事件 × 欄位變化

| 事件／變化 | 影響欄位 | 期望 |
|---|---|---|
| 未按 Refresh Ori Qty 上載 | var_qty、var_amt | `var_qty = new_qty − ori_qty`；`var_amt = var_qty × retail_price` |
| 按過 Refresh Ori Qty 後上載 | ori_qty、var_qty、ori_amount、var_amt | `ori_qty ← qty（按下當下）`；`var_qty = new_qty − qty`；`var_amt = var_qty × retail_price`；後台即時重算 |
| 差異 | var_qty、var_amt | 可正可負（盤多／盤少）；例子：new 43 vs ori 44 → −1 |
| 門檻 | over_threshold_lines | `\|var_qty\|>1` 或 `\|var_qty×unit_cost\|>500` → +1；等於唔算 |
| 重盤（同槍新 seq）| revise_no、該槍版本 | revise_no +1；舊版保留；最後版為準 |
| 多槍並行（不同 device）| 合併後 new_qty（closing 最終）| 同 merge key 累加（2＋1＝3）；revise_no +1 |
| 上載成功後（UX 後端）| 拆單（batch_doc_no＋後綴）| 按 acclot 判 stock_type 逐類拆：原單號＝`batch_doc_no`（PIJ-…）＋`DOA`／`TI` 後綴；原單不再保留該類貨；BillNo 長度＝batch_doc_no max＋3（R-20）|
| 上載成功後 | 流程 | 上傳完即完結，無財務批核／Confirm 批核 |
| 全拒 | revise_no、count_seq_no | 不遞增、不佔 count_seq_no（可原號重送）|

### 6.5 整筆拒絕零行骨架（400 重複鍵／404 -999／409 -998／409 重複 seq／500）

| 欄位 | 值 |
|---|---|
| data.closing_id | 請求 closing_id（若能解析）|
| data.revise_no | 現行版本，不變 |
| data.accepted_lines | 0 |
| data.rejected_lines | 0 |
| data.var_summary | `[]` |
| data.cnt_result | `[]` |
| data.line_result | **不出**（400 結構錯誤不出 line_result）|
| 寫入 | 整筆 0 行寫入；不合併、不覆蓋上一版 |

### 6.6 標準 log 欄位變化（A6）

| log | 欄位 | 變化 |
|---|---|---|
| ledger | `st_count_result`(closing_id, revise_no, count_seq_no, device_id, accepted_lines, rejected_lines) | 每次成功上載一行；revise_no 遞增；全拒不寫新 revise |
| ledger | `st_count_line`(11 欄) | 只寫成功行 |
| ledger | `st_split_doc`(batch_doc_no, suffix, stock_type) | 拆單事件（DOA／TI 後綴）|
| 行數守恆 | `accepted_lines + rejected_lines == len(cnt_result 請求)` | 必須成立 |
| process_log | action=`A6.Validate`／`A6.Apply`／`A6.Split` | 每步 result／elapsed_ms |
| error_log | `795–799`（line_nbr）、`-999`、`-998`、`400`（field）、`409`（count_seq_no）、`500` | 逐錯誤一行；retryable 0/1 |

---

## 7. 覆蓋核對（本矩陣 vs D4 場景）

| API | 變化行數（本矩陣）| 對應 D4 場景 | 缺口（待補場景）|
|---|---|---|---|
| A1 | 13 | S-A1-01…08 | 超長／空字串／錯名 login → 草案未列（本矩陣補）|
| A2 | 12 | S-A2-01…08 | closing_type 越界／缺 store 等（D4 有略）|
| A3 | 12 | S-A3-01…07 | 未知 filter 值／空字串／兩 filter 同帶 → 待確認|
| A4 | 9 | S-A4-01…06 | 屬別店 closing → 1 行同上 -999 |
| A5 | 12 | S-A5-01…10 | 空字串 key_val／超長 key_val |
| A6 | 30+ | S-A6-01…16 | new_qty 邊界（0／負數）待 Q-A6-24 |

> 結論：**D4 的 55 場景必需補上本矩陣逐欄變化**；未答（Q）欄位以「待確認」列出，不可當成合格。

---

## 8. 待確認（唔准當合格）

- Q-A1-04 全 TI 批次表頭 stock_type？
- Q-A2-05 同日重複 Refresh 冪等？
- Q-A2-07 closing_type 越界行為？
- Q-A3-06 NIL 寫法；filter 未知值行為
- Q-A5-06／07／08（非範圍貨回唔回；一貨多 barcode；has_sn 定義）
- Q-A6-21／24／25（全拒原號重送；new_qty 0／超 qty／負數；var_summary=[] array）
- Q-CM-04／05／07／08（400 要否 resp_err_code；401 無信封；時區；錯名 login 行為）
