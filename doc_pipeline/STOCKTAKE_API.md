# Doc Pipeline — 生產線總覽

- schema：`doc-pipeline-doc/2`｜registry updated_at：2026-12-24T17:05:00+08:00｜產生時間：2026-12-24T16:53:38+08:00
- 收錄 pipeline 數：**2**（code=STOCKTAKE_API）
- 每隊只上傳自己嘅 pipeline；同一條生產線用**同一個永久 `code`** 綁在一起；`name` 永久、唔帶日期／參數。
- 內容一律用 **Input → Process → Output** 描述整條生產線。

## 一、Pipeline 索引

| code | team | name | status | owner | process | output |
|---|---|---|---|---|---:|---:|
| `STOCKTAKE_API` | P | Wilson POS Stocktake API 四素材生產線 | active | planner（P 隊；P-HEAD-1 統籌） | 5 | 4 |
| `STOCKTAKE_API` | C | Wilson POS Stocktake API — Checker 素材驗收與需求強化生產線 | active | C-團隊主管（C 隊；C-團隊主任-1／-2 統籌、C-TKSIM-1／-2 執行） | 6 | 6 |

## Code `STOCKTAKE_API`

- 已上傳隊伍：P, C｜未上傳（由該隊自行用同一 code `STOCKTAKE_API` 上傳綁定）：G, E, A

### Wilson POS Stocktake API 四素材生產線（code `STOCKTAKE_API`｜team P）

- code：`STOCKTAKE_API`（永久唯一識別；同 code 各隊自行上傳綁定）
- team：**P**（planner（統籌／pipeline owner））｜status：**active**｜version：v1.0
- owner：planner（P 隊；P-HEAD-1 統籌）
- 描述：Planner 處理 Wilson POS Stocktake API 需求（A1–A6，v2.2）的整條生產線：由需求真源同裁定出發，逐段整理成 REC 需求工單、TC 測試用例、trueplay report、testkit simulator 四件素材，交 checker 以同一 code 上傳自己嘅 pipeline；任何素材缺或 trueplay 未全 PASS，由 loop 返回重做，直至四素材齊備並完成成品。

#### Input
- 需求真源：docs/STOCKTAKE_API_v2.2_REQUIREMENTS_20261222.docx（v2.2，A1–A6，R-15..R-24）（`docs/STOCKTAKE_API_v2.2_REQUIREMENTS_20261222.docx`；sha256 `45d0ab2deacd57e1…`）
- Checker 10 問裁定（R-15..R-24 口徑）（`docs/STOCKTAKE_CHECKER_10Q_RULING_20261222.md`；sha256 `9b92d1ad90a2ab1d…`）
- Stocktake checklist（P 隊工序、v2.2：T-20261222-926..929）（`~/.workbuddy/skills/ux-testkit-governor/state/api_admission_checklist.json`）
- 工單 manifest（REC＋TC、2 tickets、cases=25）（`output/stocktake/workorder_manifest.json`；sha256 `54455fcca6c80dfa…`）

#### Process
1. **需求整理與口徑凍結** — 把需求真源 v2.2 同 Checker 10 問裁定整理成單一口徑：A1–A6 請求／回應、MIXED 批次 410060、A6 上傳當下 acclot 分類、多架差異 rule、count_seq_no 鍵（closing_id＋device_id）、成本門檻 vs 零售金額。｜完成條件：需求條文同裁定落 checklist，0 矛盾；後續交付一律以此為唯一真源。｜產出：需求裁定 R-15..R-24
2. **產出 REC 需求工單** — 用 transform_projector_workorder.py 產生 REC 需求工單（R-01..R-24）同 manifest：單一 MIXED 批次 410060、A1 一次盤點、A6 上傳當下 acclot 拆盤點單（後綴 DOA／TI）、多架差異 rule（DOA 優先、其餘入 SOH）。｜完成條件：self-test rc0、cases=25、tickets=2、0 殘留佔位符；REC 同 manifest 記 path＋sha256。｜產出：REC, workorder_manifest.json
3. **產出 TC 測試用例** — 用同一真源產生 TC 測試用例（TC-01..TC-25）：覆蓋 REC R-01..R-24 同 Checker 10 問（TC-19..TC-25 覆蓋 R-15..R-24），逐條寫期望、前置、輸入。｜完成條件：TC-01..TC-25 齊、覆蓋矩陣 0 漏；TC 記 path＋sha256。｜產出：TC
4. **對齊 testkit simulator 並產出 trueplay report** — 更新 ux-testkit-simulator 至 v2.2（單一 MIXED 批次 410060、A2 一次一個 closing_id、A6 上傳當下 acclot 拆單、line_result 8 欄、零售價計 var_amt、count_seq_no 唯一鍵）；以自給自足真打（自起 HTTP server＋SQLite／fixture，唔依賴 UAT／VPN）逐 TC 落 expected／actual／verdict，寫固定模板 trueplay report。｜完成條件：testkit 可重跑；trueplay report 25 TC 全部 PASS（0 FAIL、0 NOT_PROBED）；否則 loop 返本步重做。｜產出：TESTKIT_SIMULATOR, TRUEPLAY_REPORT
5. **四素材核對與交接** — 核對 REC／TC／trueplay report／testkit simulator 四件素材 path＋sha256，整理 checker 接手所需輸入同缺口；四件齊備即以同一 code STOCKTAKE_API 交 checker。｜完成條件：四素材 path＋sha256 齊；checker 可單憑四素材以同一 code 上傳自己 pipeline；0 缺件。｜產出：四素材交接包（REC／TC／TRUEPLAY_REPORT／TESTKIT_SIMULATOR）

#### Output
| artifact_id | kind | 名稱 | 路徑 | sha256（前16） | required | status |
|---|---|---|---|---|---:|---|
| REC | rec | REC_STOCKTAKE_20261222.md — 需求工單（R-01..R-24） | output/stocktake/REC_STOCKTAKE_20261222.md | 023cb4a0fc8c7ede | yes | ready |
| TC | tc | TC_STOCKTAKE_20261222.md — 測試用例（TC-01..TC-25） | output/stocktake/TC_STOCKTAKE_20261222.md | f7f2b25ca1a0d6ef | yes | ready |
| TRUEPLAY_REPORT | trueplay_report | trueplay 覆核 v2.2 report（固定模板） | ../automation-2026-12-13-02-07-17/P-TCSIM-2/out/T-20261222-929_AUDIT15_TRUEPLAY_V22_20261222.md | 94a5a9d8ff8f9253 | yes | ready |
| TESTKIT_SIMULATOR | testkit_simulator | testkit simulator（ux-testkit-simulator v0.3.12221400；st_server＋SQLite＋DDL v22） | ~/.workbuddy/skills/ux-testkit-simulator/ | fa32fc0ad50627c8 | yes | ready |

#### Loop｜max_iterations=3｜失敗返回 step 4｜退出條件：四素材齊（path＋sha256）；trueplay report 全部 25 TC PASS（0 FAIL、0 NOT_PROBED）；checker 可單憑四素材以同一 code STOCKTAKE_API 上傳自己 pipeline 並完成成品。

#### Handoff｜下一隊：C（同 code `STOCKTAKE_API` 綁定）
- 交接說明：checker 用同一 code STOCKTAKE_API 上傳自己嘅 C 隊 pipeline：以 REC 做需求基準、TC 做測試用例、trueplay report 做現況差距證據、testkit simulator（自給自足 server＋SQLite＋DDL v22）做可重跑 fixture；建立自己 pipeline（input／process／output）；缺料或 FAIL 以 Return 回 P 並指名缺哪件／哪條 R／TC。
- 提供素材：REC, TC, TRUEPLAY_REPORT, TESTKIT_SIMULATOR

### Wilson POS Stocktake API — Checker 素材驗收與需求強化生產線（code `STOCKTAKE_API`｜team C）

- code：`STOCKTAKE_API`（永久唯一識別；同 code 各隊自行上傳綁定）
- team：**C**（checker（素材檢查／EO beta report））｜status：**active**｜version：v1.0
- owner：C-團隊主管（C 隊；C-團隊主任-1／-2 統籌、C-TKSIM-1／-2 執行）
- 描述：Checker 接手 planner 的 Wilson POS Stocktake API（A1–A6；v2.4c；42 TC）四素材：逐份核對真源指紋、做業務合理性與跨欄血緣檢查、把需求強化到 column level（輸入 parameters／業務過程場景／expected outcome／標準 log）、產出場景輸入→輸出驗收清單（最終收貨條件），再簽收移交 generator。任何素材缺、trueplay 未全 PASS 或 finding 未關閉，一律 Return 回 planner 並指名缺哪件／哪條。

#### Input
- planner pipeline doc：doc_pipeline/STOCKTAKE_API.json（team=P；code=STOCKTAKE_API）（`doc_pipeline/STOCKTAKE_API.json`）
- REC 需求工單 v2.4c（sha8 55ec46ea）
- TC 測試用例 v2.4c（42 TC；sha8 74f5bfb7）
- trueplay report v2.4c（42 TC：PASS 42／FAIL 0／NOT_PROBED 0；sha8 050c54ee）（`P-TCSIM-2/out/T-20261224-1241_SKT-AUD-25c_TRUEPLAY_V24C_20261224.md`）
- testkit simulator v2.4c（st_server 22dc485c；A1 模板化 9 模板＋autogen 10005）
- metadata v11（sha8 81f495f8）
- Checker 10 問裁定 R-15..R-24（checker 完整性檢查先例；已寫入 projector 工單＝REC）（sha256 `9b92d1ad90a2ab1d…`）
- checklist 真源：checklist.json（pipeline_id=STOCKTAKE_API；C 隊 58 條 rows，creator=C-團隊主管）

#### Process
1. **素材接收與真源指紋核對** — 對 planner 交來的四素材（REC 需求工單、TC 測試用例、trueplay report、testkit simulator）＋metadata v11 逐份核對路徑同 sha256；核版本（v2.4c）、TC 條數（42）、trueplay verdict（PASS 42／FAIL 0／NOT_PROBED 0）；有缺、紅燈或指紋不符，一律 Return 回 planner 並指名缺哪件／哪條。｜完成條件：四素材＋metadata 的 path＋sha256 對得上；trueplay report 42 TC 全 PASS；0 缺件。｜產出：素材核對紀錄
2. **業務合理性與跨欄血緣檢查** — 以 checker 視角做需求完整性與業務合理性檢查：回復 checker 10 問先例（findings R-15..R-24 已入 projector 工單＝REC）；建立 cross-API field lineage matrix（A1–A6 全部 request／response 欄位：producer／consumer／persisted／uploaded／used_by_decision）；做至少一條端到端場景 walkthrough（例：掃 IMEI／手輸 item code → A6 上傳）。｜完成條件：findings 全部 closed 或已裁決；lineage matrix 覆蓋 A1–A6 全部欄位；walkthrough 一條走完 input→output。｜產出：業務合理性檢查紀錄, cross-API field lineage matrix
3. **column-level 需求強化** — 逐 API 逐欄寫死：① 輸入 parameters（欄名／型別／長度／必填／可空／值域／例／400 指明欄）；② 業務過程場景（前置→步驟→分支）；③ expected outcome（HTTP＋resp_code＋resp_err_code＋逐欄值／行數，可機檢）；④ 標準 log 三類——ledger 只用交易型（A2 建盤／A6 上傳），enquiry（A1／A3／A4／A5）唔需要 ledger（processlog＋request／response 已足夠），其餘用 processlog＋errorlog，並寫明回流 backend 契約。｜完成條件：6 API 欄位表齊；每欄有型別／必填／值域／例；三類 log 欄位表＋sample；0 空白欄。｜產出：column-level 需求強化文件
4. **場景輸入→輸出驗收清單** — 逐 API 抽場景（每 API ≥3；實數 A1 8／A2 8／A3 7／A4 6／A5 10／A6 16＝55），每場景寫明前置、input、expected output（HTTP＋resp_code＋resp_err_code＋逐欄值）同機檢 assertion；對齊 REC／TC v2.4c（42 TC）同 AC-01～AC-18；確認為最終收貨條件。｜完成條件：55 場景逐條可機檢；AC 覆蓋矩陣 0 漏；最終收貨判定條件寫明。｜產出：場景輸入→輸出驗收清單
5. **真打覆核與品質檢查** — 以 testkit simulator（自起 HTTP server＋SQLite，唔依賴 UAT／VPN）逐場景真打，逐條落 expected／actual／verdict；跑固定 template 的 report gate；核 trueplay report 0 FAIL／0 NOT_PROBED，並必須附三類 log 證據（冇 log＝素材不完整＝FAIL）；LLM 口頭聲明唔計。｜完成條件：真打 report 0 FAIL／0 NOT_PROBED；report gate PASS；三類 log sample／path／sha 齊。｜產出：真打覆核 report, 品質檢查紀錄
6. **簽收與移交 generator** — 完成四個必然交付簽收：① projector 工單＝REC 確認簽收→轉 generator；② projector 工單＝trueplay report 確認簽收→轉 generator；③ testkit simulator 強化後 program；④ projector 工單＝expected outcome（最終收貨條件：場景輸入→輸出驗收清單）。整理交接包（REC／TC／metadata／testkit simulator／trueplay report／wiki doc_id 清單），同一 code STOCKTAKE_API 移交 G 隊。｜完成條件：四個必然交付簽收齊；交接包 path＋sha256 齊；generator 可單憑交接包接手。｜產出：四必然交付簽收表, checker 交接包

#### Output
| artifact_id | kind | 名稱 | 路徑 | sha256（前16） | required | status |
|---|---|---|---|---|---:|---|
| COLUMN_LEVEL_SPEC | spec | Column-level 需求強化（輸入 parameters／業務場景／expected outcome／標準 log） | data/docs/C60189_Stocktake6API_ColumnLevel_需求強化_20261223.md |  | yes | ready |
| EO_ACCEPTANCE_LIST | report | 場景輸入／輸出驗收清單（55 場景；最終收貨條件） | data/docs/C60189_Stocktake6API_場景輸入輸出驗收清單_20261223.md |  | yes | ready |
| EO_COLUMN_MATRIX | spec | EO 欄位級變化矩陣（6 API 逐欄：每個欄位變化 → HTTP／resp_code／resp_err_code／data 欄／log 欄） | data/docs/C60189_Stocktake6API_EO_欄位級變化矩陣_20261223.md |  | yes | ready |
| CHECKER_QC_RECORD | report | Checker 質量覆核紀錄（30 Done QC＋QF-1..QF-7＋P-* 改派事實） | data/docs/C60189_Stocktake6API_Checker_質量覆核紀錄_20261223.md |  | no | ready |
| NINE_STEP_LAYOUT | report | 九段工序佈置（6 API × 9 段 54 條＋4 條必然簽收） | data/docs/C60189_Stocktake6API_九閘工序佈置_20261223.md |  | no | ready |
| CHECKER_CHECKLIST_ROWS | other | Checker checklist 58 條 rows（pipeline_id=STOCKTAKE_API；creator=C-團隊主管） | data/docs/stocktake6_checker_patch_rows.json |  | yes | ready |

#### Loop｜max_iterations=3｜失敗返回 step 1｜退出條件：四素材指紋對；trueplay report 42 TC 全 PASS（0 FAIL／0 NOT_PROBED）；55 場景逐條可機檢 PASS；四個必然交付簽收齊；checker 交接包已移交 generator。

#### Handoff｜下一隊：G（同 code `STOCKTAKE_API` 綁定）
- 交接說明：generator 用同一 code STOCKTAKE_API 上載自己（G 隊）pipeline：以 checker 的 column-level 強化＋場景輸入→輸出驗收清單＋標準 log 契約＋testkit simulator 做代碼開發需求；照 REC／TC v2.4c 與 checker 驗收清單逐條落實，有疑問 Return 指名哪條 row／哪個欄。
- 提供素材：COLUMN_LEVEL_SPEC, EO_ACCEPTANCE_LIST, EO_COLUMN_MATRIX, REC, TC, TRUEPLAY_REPORT, TESTKIT_SIMULATOR

## 二、操作方式

```
python scripts/doc_pipeline_registry.py --registry <registry.json> validate --json
python scripts/doc_pipeline_registry.py --registry <registry.json> register --file <pipeline.json> [--replace]
python scripts/doc_pipeline_registry.py --registry <registry.json> render --out <pipeline.md> [--code X] [--team P]
python scripts/doc_pipeline_registry.py --registry <registry.json> check --owner O --repo R --code X --team P --audience internal
python scripts/doc_pipeline_registry.py --registry <registry.json> publish --owner O --repo R --code X --team P --audience internal [--pages]
```

- `check` 只跑 doc_pipeline 五項檢查、零寫入；`publish` 才真寫（要主管明確執行）。
- 每隊每條 pipeline 用永久 `code`；同 code 多隊 doc 自動綁成 P→C→G→E→A 接力；唔准用日期／參數做識別。
