# Wilson POS Stocktake API 四素材生產線

- schema：`doc-pipeline-doc/2`｜registry updated_at：2026-12-22T23:20:00+08:00｜產生時間：2026-12-22T23:14:31+08:00
- 收錄 pipeline 數：**1**（code=STOCKTAKE_API）（team=P）
- 每隊只上傳自己嘅 pipeline；同一條生產線用**同一個永久 `code`** 綁在一起；`name` 永久、唔帶日期／參數。
- 內容一律用 **Input → Process → Output** 描述整條生產線。

## 一、Pipeline 索引

| code | team | name | status | owner | process | output |
|---|---|---|---|---|---:|---:|
| `STOCKTAKE_API` | P | Wilson POS Stocktake API 四素材生產線 | active | planner（P 隊；P-HEAD-1 統籌） | 5 | 4 |

## Code `STOCKTAKE_API`

- 已上傳隊伍：P｜未上傳（由該隊自行用同一 code `STOCKTAKE_API` 上傳綁定）：C, G, E, A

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
