#!/usr/bin/env python3
"""内置样题库：让新安装的软件首次启动就把随包题库装进「全部题库」。

分发包（.app）里带 ``desktop/seed/all_questions.jsonl.gz``（约 20MB，解压后
13 万题、约 130MB）。策略：

1. 只在「全部题库」为空、且本机没有导入标记时自动导入一次，导入完写
   ``数据目录/.seed_bank.json``，之后永不再跑，升级覆盖安装也不会重复；
2. 「全部题库」里已有题时不动用户数据，只提示可从菜单手动导入；
3. 菜单「导入内置样题库」走手动路径：按 id 与内容指纹排重，只补缺的题，
   已有 13 万题时再跑一遍不会多出一行。

题库来源与许可见 ``seed_meta.json`` / 仓库 ``题库/README.md``（CC BY 4.0）。
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import threading
import time
from typing import Any, Callable, Dict, Optional, Tuple

import api_bank
import api_config
import store

Progress = Optional[Callable[[int, int, str], None]]

MARKER_NAME = ".seed_bank.json"
SEED_DIR = "desktop/seed"
SEED_FILE = "all_questions.jsonl.gz"
CHUNK = 5000


# ---------------- 定位 ----------------
def _candidates() -> list:
    here = os.path.dirname(os.path.abspath(__file__))          # desktop/src
    return [
        os.path.join(store.PROJECT_ROOT, SEED_DIR, SEED_FILE),  # 项目根 / 包内 project
        os.path.join(os.path.dirname(here), "seed", SEED_FILE),  # desktop/seed
        os.path.join(store.PROJECT_ROOT, "desktop", "seed", SEED_FILE),
    ]


def seed_path() -> str:
    """返回内置种子文件路径；都没有时返回空串。"""
    for path in _candidates():
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return ""


def meta() -> Dict[str, Any]:
    """读取 seed_meta.json（题量、版本、来源、许可）；缺失时给兜底值。"""
    path = seed_path()
    if not path:
        return {}
    for name in ("seed_meta.json",):
        meta_path = os.path.join(os.path.dirname(path), name)
        if os.path.exists(meta_path):
            try:
                with open(meta_path, encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
            except (OSError, json.JSONDecodeError):
                break
    return {"count": 0, "license": "CC BY 4.0"}


def seed_count() -> int:
    """种子文件里的题量（优先信 meta，缺了就数行数）。"""
    n = int(meta().get("count") or 0)
    if n > 0:
        return n
    path = seed_path()
    if not path:
        return 0
    try:
        with gzip.open(path, "rb") as f:
            return sum(1 for line in f if line.strip())
    except OSError:
        return 0


# ---------------- 标记 ----------------
def marker_path() -> str:
    return os.path.join(api_config.data_dir(), MARKER_NAME)


def marker() -> Dict[str, Any]:
    try:
        with open(marker_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def is_done() -> bool:
    """本机是否已处理过内置题库（自动或手动导入都算）。"""
    return bool(marker().get("imported_at"))


def _mark(added: int, total: int, mode: str) -> None:
    try:
        with open(marker_path(), "w", encoding="utf-8") as f:
            json.dump({
                "seed_version": str(meta().get("seed_version") or ""),
                "count": total,
                "added": added,
                "mode": mode,
                "imported_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


# ---------------- 题库状态 ----------------
def bank_count() -> int:
    """「全部题库」现有行数（直接数换行，不解析 JSON，130MB 也很快）。"""
    path = api_config.bank_path(api_bank.BANK_ALL)
    if not os.path.exists(path):
        return 0
    n = 0
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                n += chunk.count(b"\n")
    except OSError:
        return 0
    return n


def should_auto_seed() -> Tuple[bool, str]:
    """返回 (是否自动导入, 原因)。只在全新安装、题库为空时导入。"""
    if not seed_path():
        return False, "安装包内没有内置题库"
    if is_done():
        return False, "内置题库已处理过"
    if bank_count() > 0:
        return False, "「全部题库」已有题目"
    return True, "全新安装，自动导入"


# ---------------- 导入 ----------------
def _invalidate() -> None:
    try:
        api_bank.invalidate(api_bank.BANK_ALL)
    except AttributeError:                      # 老版本没有 invalidate 时兜底
        api_bank._cache[api_bank.BANK_ALL] = {"key": None, "rows": []}
        api_bank._fp_cache["key"][api_bank.BANK_ALL] = None
        api_bank._fp_cache["set"].pop(api_bank.BANK_ALL, None)


def import_seed(progress: Progress = None, force_copy: bool = False) -> int:
    """把内置题库导入「全部题库」，返回新增题数。

    ``force_copy=True`` 且当前库为空时直接解压落盘（最快，首次安装走这条）；
    否则按 id + 内容指纹排重后追加，已有题一条不删。
    """
    src = seed_path()
    if not src:
        raise FileNotFoundError("安装包内没有内置题库")
    total = seed_count() or 0
    dest = api_config.bank_path(api_bank.BANK_ALL)
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    existing = bank_count()
    if force_copy and existing == 0:
        tmp = dest + ".seedtmp"
        with gzip.open(src, "rb") as fin, open(tmp, "wb") as fout:
            shutil.copyfileobj(fin, fout, length=1 << 20)
        os.replace(tmp, dest)
        _invalidate()
        added = bank_count()
        _mark(added, total, "auto")
        if progress:
            progress(total, total, "done")
        return added

    known_ids = api_bank.existing_ids(api_bank.BANK_ALL, force=True)
    known_fps = api_bank.existing_fingerprints(api_bank.BANK_ALL, force=True)
    added = 0
    done = 0
    with gzip.open(src, "rt", encoding="utf-8") as f, \
            open(dest, "a", encoding="utf-8") as out:
        for line in f:
            line = line.strip()
            if not line:
                continue
            done += 1
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            rid = rec.get("id") or ""
            fp = api_bank.fingerprint(rec)
            if rid in known_ids or fp in known_fps:
                continue
            known_ids.add(rid)
            known_fps.add(fp)
            out.write(line + "\n")
            added += 1
            if added % CHUNK == 0:
                out.flush()
            if progress and done % 2000 == 0:
                progress(done, total, "import")
        out.flush()
        os.fsync(out.fileno())
    _invalidate()
    _mark(added, total, "manual")
    if progress:
        progress(total, total, "done")
    return added
