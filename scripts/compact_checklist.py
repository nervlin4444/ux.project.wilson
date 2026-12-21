#!/usr/bin/env python3
"""compact_checklist.py — ops/*.jsonl → checklist.json（GitHub Action 內跑；centre 退出腳步循環）。

三靈魂
------
1. **為何**：checklist 真源改 append-only 事件分片（F-SKCG-25，業主 2026-12-21 令：
   「checklist.json 可否每次上傳部份內容」＋「github io html 加 JS 合併，唔使 centre 管理」）。
   agents 每輪 append `ops/<date>/<writer>/*.jsonl`（幾 KB，零衝突）；機器讀視圖
   `checklist.json` 由本腳本喺 repo 內自動重建——人看頁面另有 JS 即場合併（phase 2）。
2. **如何防**：①只處理 `ops/**.jsonl` 且 blob sha ≠ cursor（`ops/index.json`）→ 冪等；
   ②事件 `patch_ts >= row.state_since` 先覆寫（舊事件唔會蓋新 row）；③冇變更 → 唔 commit；
   ④全 stdlib，只信 `GITHUB_TOKEN`（Actions 提供），缺即 exit 非 0（§12 禁靜默）。
3. **怎樣補救**：`--dry` 只讀不寫（驗證用）；`ops/index.json` 刪除即全量重算（冪等）；
   checklist.json 永遠由事件可重導出（事件檔係真源）。

用法（Action 內）：`python scripts/compact_checklist.py`（env：GITHUB_TOKEN／GITHUB_REPOSITORY／GITHUB_REF_NAME）
離線驗證：`python scripts/compact_checklist.py --dry`（只讀，零寫入）
"""
from __future__ import annotations

import base64
import json
from datetime import datetime, timezone, timedelta
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Tuple

API = "https://api.github.com"
IDX_PATH = "ops/index.json"
MAIN_PATH = "checklist.json"
MAX_CACHE_B = 5_000_000  # 單事件檔處理上限（§20：防 state 無限增）


def _api(method: str, path: str, token: str, payload: Any = None) -> Any:
    """GitHub REST 呼叫；4xx/5xx → SystemExit（Action 內 fail loud）。"""
    req = urllib.request.Request(API + path, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        # [F-SKCG-28 實錘] urlopen 必須傳 data=data——之前 POST/PUT 全部空 body
        # （contents PUT 400「Body should be…」／blobs POST 422 missing_field content 同根因）。
        with urllib.request.urlopen(req, data=data, timeout=30) as r:
            raw = r.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", errors="replace")[:200]
        except Exception:  # noqa: BLE001
            pass
        raise SystemExit(f"GitHub {method} {path} -> HTTP {exc.code}: {body}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"GitHub unreachable: {exc.reason}")


def _b64_of_tree_sha(repo: str, sha: str, token: str) -> str:
    """由 tree blob sha 讀內容（Git Blobs API，1–100MB 都得）。"""
    b = _api("GET", f"/repos/{repo}/git/blobs/{sha}", token)
    enc = str(b.get("encoding") or "base64")
    if enc != "base64" or not b.get("content"):
        raise SystemExit(f"blob {sha} encoding 異常：{enc}")
    return str(b["content"])


def apply_events(rows: List[Dict[str, Any]], events: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
    """冪等合併（純函數，供離線測試）：`patch_ts >= row.state_since` 先覆寫；新 id 直接加。

    三靈魂：為何 — Action 重跑／事件檔重放必須同結果；如何防 — ts 字串比較（同 +08:00
    offset，ISO 字典序＝時間序）；怎樣補救 — 事件檔係真源，整個 checklist.json 可重導出。
    """
    by_id: Dict[str, Dict[str, Any]] = {str(r.get("id")): r for r in rows if isinstance(r, dict)}
    applied = 0
    for e in events:
        if not isinstance(e, dict):
            continue
        rid = str(e.get("id") or "").strip()
        if not rid:
            continue
        ts = str(e.get("patch_ts") or "")
        cur = by_id.get(rid)
        clean = {k: v for k, v in e.items() if k not in ("patch_ts", "patch_by")}
        if cur is None:
            by_id[rid] = clean
            applied += 1
        elif ts and ts >= str(cur.get("state_since") or ""):
            by_id[rid] = clean
            applied += 1
    out = sorted(by_id.values(), key=lambda r: str(r.get("id")))
    return out, applied



def _commit_via_data_api(repo: str, token: str, branch: str, message: str,
                         file_path: str, content_b64: str) -> str:
    """Git Data API 單檔 commit（blob→tree→commit→ref）；contents PUT 對大 payload
    會打 HTTP 400（F-SKCG-28 實錘），且 ref PATCH 非快進即 422 → 外層重試重讀 head。
    Returns: 新 commit sha。"""
    ref = _api("GET", f"/repos/{repo}/git/ref/heads/{branch}", token)
    head_sha = str((ref or {}).get("object", {}).get("sha") or "")
    if not head_sha:
        raise SystemExit(f"git ref {branch} 讀唔到 head")
    commit0 = _api("GET", f"/repos/{repo}/git/commits/{head_sha}", token)
    base_tree = str((commit0 or {}).get("tree", {}).get("sha") or "")
    blob = _api("POST", f"/repos/{repo}/git/blobs", token,
                {"content": content_b64, "encoding": "base64"})
    tree = _api("POST", f"/repos/{repo}/git/trees", token,
                {"base_tree": base_tree,
                 "tree": [{"path": file_path, "mode": "100644", "type": "blob",
                           "sha": str(blob.get("sha") or "")}]})
    commit = _api("POST", f"/repos/{repo}/git/commits", token,
                  {"message": message, "tree": str(tree.get("sha") or ""),
                   "parents": [head_sha]})
    _api("PATCH", f"/repos/{repo}/git/refs/heads/{branch}", token,
         {"sha": str(commit.get("sha") or ""), "force": False})
    return str(commit.get("sha") or "")


def main(argv: List[str]) -> int:
    dry = "--dry" in argv
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    if not repo or not token:
        print("GITHUB_REPOSITORY / GITHUB_TOKEN 未設定（§12 禁靜默）", file=sys.stderr)
        return 2

    tree = _api("GET", f"/repos/{repo}/git/trees/{branch}?recursive=1", token)
    entries = {t["path"]: t for t in (tree.get("tree") or []) if t.get("type") == "blob"}

    idx_entry = entries.get(IDX_PATH)
    cursor: Dict[str, Any] = {"files": {}}
    if idx_entry:
        try:
            cursor = json.loads(base64.b64decode(
                _b64_of_tree_sha(repo, idx_entry["sha"], token)).decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 — index 壞 = 全量重算（冪等）
            print(f"index 壞，全量重算：{exc}", file=sys.stderr)
            cursor = {"files": {}}
    known = cursor.get("files") or {}

    new_files = sorted(
        p for p, t in entries.items()
        if p.startswith("ops/") and p.endswith(".jsonl") and known.get(p) != t.get("sha")
    )
    print(f"new ops files: {len(new_files)}")
    if not new_files:
        print("nothing to compact")
        return 0

    main_entry = entries.get(MAIN_PATH)
    if not main_entry:
        raise SystemExit(f"{MAIN_PATH} 唔喺 tree（真源缺）")
    base = json.loads(base64.b64decode(
        _b64_of_tree_sha(repo, main_entry["sha"], token)).decode("utf-8"))
    rows: List[Dict[str, Any]] = base.get("rows") or []

    events: List[Dict[str, Any]] = []
    seen: Dict[str, str] = dict(known)
    for p in new_files:
        if int(entries[p].get("size") or 0) > MAX_CACHE_B:
            print(f"skip oversize: {p}")
            seen[p] = entries[p]["sha"]
            continue
        raw = base64.b64decode(_b64_of_tree_sha(repo, entries[p]["sha"], token)).decode("utf-8")
        for line in raw.splitlines():
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    print(f"skip bad line in {p}: {exc}", file=sys.stderr)
        seen[p] = entries[p]["sha"]

    new_rows, applied = apply_events(rows, events)
    print(f"events: {len(events)} | applied: {applied}")
    if dry:
        print("DRY — 零寫入")
        return 0
    if applied == 0:
        # 無實質變更都照更新 cursor（避免同一批檔案每 5 分鐘重掃）
        base = dict(base)
        idx = {"_doc": "compact cursor（github-skill F-SKCG-25）", "files": seen,
               "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")}
        _api("PUT", f"/repos/{repo}/contents/{IDX_PATH}", token, {
            "message": "compact: cursor only", "content": base64.b64encode(
                json.dumps(idx, ensure_ascii=False, indent=1).encode("utf-8")).decode("ascii"),
            "sha": idx_entry["sha"] if idx_entry else None, "branch": branch})
        print("cursor updated only")
        return 0

    base["rows"] = new_rows
    base["count"] = len(new_rows)
    base["generated_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
    idx = {"_doc": "compact cursor（github-skill F-SKCG-25）", "files": seen,
           "generated_at": base["generated_at"]}
    # [F-SKCG-28 修] Mac daemon 60 秒全量 PUT 與本 compactor 賽跑：PUT 前被改檔 → 409。
    # 補救＝重讀最新 checklist.json（>1MB contents GET 會回空 content，故走 blobs API）
    # ＋對新 base 重套同一批 events（events 係真源、apply_events 冪等；daemon 改過嘅行
    # state_since 較新 → 舊 ts 事件自動 skip，唔會倒退）。三次失敗即 raise（fail loud）。
    content_b64 = base64.b64encode(json.dumps(base, ensure_ascii=False, indent=1).encode("utf-8")).decode("ascii")
    msg = f"compact: +{applied} events from {len(new_files)} ops files"
    attempt = 0
    while True:
        attempt += 1
        try:
            _commit_via_data_api(repo, token, branch, msg, MAIN_PATH, content_b64)
            break
        except SystemExit as exc:
            if attempt >= 3:
                raise
            print(f"compact commit conflict (attempt {attempt}): {str(exc)[:160]} → 重讀 head 重 build")
            time.sleep(2)
    _api("PUT", f"/repos/{repo}/contents/{IDX_PATH}", token, {
        "message": "compact: update cursor",
        "content": base64.b64encode(json.dumps(idx, ensure_ascii=False, indent=1).encode("utf-8")).decode("ascii"),
        "sha": idx_entry["sha"] if idx_entry else None, "branch": branch})
    print(f"compact ok: rows={len(new_rows)} (+{applied})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
