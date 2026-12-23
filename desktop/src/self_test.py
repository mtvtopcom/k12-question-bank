#!/usr/bin/env python3
"""应用自检（`app.py --self-test`）：不需要人点界面，跑完给出退出码。

用途：没有 Windows 机器时，让 GitHub Actions 的 windows-latest（或任何一台
Windows / macOS 机器）真实启动一次应用并验证核心链路：

1. 清空临时数据目录 → 启动 App → 等「新装首启动自动导入内置样题库」跑完 →
   核对「全部题库」正好 130,591 题、导入标记已写入；
2. 再次判断「是否需要自动导入」必须为 False（不会重复导入）；
3. 构造一道中文表头的题写成 `.json.gz`，走「导入题库」同一入口导入两次：
   第一次新增 1 题，第二次新增 0、重复 1（排重生效）；
4. 五种格式（JSON / TXT / CSV / TSV / XLSX）各导出一次，核对文件非空、
   JSON 可解析、XLSX 是合法 zip；
5. 真实刷新「全部题库」页，核对题量统计与关键词筛选能看到刚导入的题；
6. 核对五科接入：82 册 / 1693 点、树形目录含地理/历史/生物/物理/化学、
   五科提示词与内容感知出题可用。

弹框在自检里被替换成记录器，不会卡住无头环境。全部通过退出码 0，否则 1。
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import sys
import tempfile
import time
import tkinter as tk


def run() -> int:
    # Windows 控制台默认 cp1252/cp936，直接 print 中文会抛 UnicodeEncodeError
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass
    # 数据目录必须在调用任何 api_config 之前指到临时目录（隔离本机真实题库）
    tmp = tempfile.mkdtemp(prefix="k12-selftest-")
    os.environ["K12_DATA_DIR"] = tmp
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    os.environ["K12_SELFTEST"] = "1"

    import api_bank
    import api_config
    import bank_import
    import plat
    import seed_bank
    import app as app_mod

    results = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok)))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

    # 自检期间所有弹框改为记录，避免无头 CI 卡在模态框
    popups = []
    for attr in ("showinfo", "showwarning", "showerror"):
        setattr(app_mod.messagebox, attr,
                lambda *a, _attr=attr, **k: popups.append((_attr, a)))
    app_mod.messagebox.askyesno = lambda *a, **k: (popups.append(("askyesno", a)), False)[1]

    root = None
    app = None
    try:
        plat.setup_process()
        root = tk.Tk()
        plat.configure_fonts(root)
        t0 = time.time()
        app = app_mod.App(root)

        # 1) 等首启动自动导入完成（后台线程 + 主线程轮询队列）
        deadline = time.time() + 240
        while time.time() < deadline and (app._seed_running or not seed_bank.is_done()):
            root.update()
            time.sleep(0.05)
        elapsed = time.time() - t0
        count0 = seed_bank.bank_count()
        check("首启动自动导入内置题库", count0 == 130591, f"{count0:,} 题，用时 {elapsed:.1f}s")
        check("导入标记已写入", seed_bank.is_done(), seed_bank.marker().get("mode", ""))
        check("状态栏题量为 130,591", "130591" in app.lbl_stat.cget("text").replace(",", ""),
              app.lbl_stat.cget("text")[:80])
        check("有题库后不会再次自动导入", seed_bank.should_auto_seed()[0] is False)

        # 1b) 五科接入：82 册 / 1693 点、树形目录五科齐全、提示词与内容感知出题可用
        import store
        st = store.stats()
        check("知识点地图 82 册 / 1693 点", st["volumes"] == 82 and st["points"] == 1693,
              f"{st['volumes']} 册 / {st['points']} 点")
        new_subjects = ("geography", "history", "biology", "physics", "chemistry")
        check("树形目录含初中五科",
              all(app.tree.exists(f"subject::junior::{s}") for s in new_subjects),
              "、".join(store.SUBJECT_NAMES.get(s, s) for s in new_subjects))
        check("学科映射含五科中文名",
              all(api_bank.SUBJECT_NAMES.get(s) and bank_import.SUBJECT_TO_CODE.get(api_bank.SUBJECT_NAMES[s]) == s
                  for s in new_subjects))
        try:
            p_text = store.build_point_prompt("junior-g7-s1-geography-K007", 3)
            check("地理知识点提示词含地理示例", "地球公转" in p_text and "地理" in p_text,
                  f"{len(p_text)} 字")
        except Exception as exc:  # noqa: BLE001
            check("地理知识点提示词含地理示例", False, f"{type(exc).__name__}: {exc}")
        try:
            qs = store.generate_for_point("junior-g7-s1-geography-K007", 5)
            check("地理知识点内容感知出题", len(qs) >= 3, f"{len(qs)} 题")
        except Exception as exc:  # noqa: BLE001
            check("地理知识点内容感知出题", False, f"{type(exc).__name__}: {exc}")

        # 2) 中文表头 .json.gz 导入 + 排重：用同一入口 import_paths 跑两次
        sample = {
            "题目ID": "selftest-0000000000000001",
            "知识点ID": "primary-g5-s1-math-K001",
            "知识点": "自检知识点",
            "学科": "数学", "年级": "五年级上册", "学段": "小学",
            "册": "五年级上册数学", "单元": "自检", "领域": "数与代数",
            "难度": "中等", "认知层级": "理解", "题型": "单选题",
            "题干": "【自检】下列各数中，是质数的是（ ）",
            "选项A": "21", "选项B": "29", "选项C": "35", "选项D": "49",
            "答案": "B", "答案内容": "29", "解析": "29 只有 1 和它本身两个因数，是质数。",
            "来源": "自检", "模型": "self-test", "生成时间": "2026-01-01T00:00:00",
        }
        sample_path = os.path.join(tmp, "自检样例.json.gz")
        with open(sample_path, "wb") as f:
            f.write(gzip.compress(json.dumps([sample], ensure_ascii=False).encode("utf-8")))
        r1 = bank_import.import_paths([sample_path])
        check("导入 .json.gz 新增 1 题", r1.added == 1, f"added={r1.added} dup={r1.duplicate} invalid={r1.invalid}")
        r2 = bank_import.import_paths([sample_path])
        check("重复导入被排重", r2.added == 0 and r2.duplicate == 1,
              f"added={r2.added} dup={r2.duplicate}")
        check("题库总数变为 130,592", api_bank.stats(api_bank.BANK_ALL)["total"] == 130592)

        # 3) 五种格式导出
        rows = api_bank.load(api_bank.BANK_ALL)[:5]
        check("读取题库前 5 题", len(rows) == 5)
        for fmt in ("json", "txt", "csv", "tsv", "xlsx"):
            path = os.path.join(tmp, f"out.{fmt}")
            try:
                n = api_bank.export(path, fmt, rows)
                size = os.path.getsize(path) if os.path.exists(path) else 0
                ok = n == len(rows) and size > 0
                if fmt == "json":
                    with open(path, encoding="utf-8") as f:
                        ok = ok and isinstance(json.load(f), list)
                elif fmt == "xlsx":
                    with open(path, "rb") as f:
                        ok = ok and f.read(2) == b"PK"
                check(f"导出 {fmt.upper()}", ok, f"{size:,} 字节")
            except Exception as exc:  # noqa: BLE001
                check(f"导出 {fmt.upper()}", False, f"{type(exc).__name__}: {exc}")

        # 4) 关键词筛选
        try:
            hit = api_bank.query(q="【自检】", bank=api_bank.BANK_ALL)
            check("关键词筛选命中自检题", len(hit) == 1, f"{len(hit)} 条")
        except Exception as exc:  # noqa: BLE001
            check("关键词筛选命中自检题", False, f"{type(exc).__name__}: {exc}")

        # 5) 真实刷新「全部题库」页（列表 + 统计条）
        try:
            app.bank_all_page.refresh()
            deadline = time.time() + 20
            while time.time() < deadline:
                root.update()
                time.sleep(0.05)
                txt = app.bank_all_page.lbl_stats.cget("text")
                if "130592" in txt.replace(",", ""):
                    break
            txt = app.bank_all_page.lbl_stats.cget("text")
            check("全部题库页刷新显示 130,592 题", "130592" in txt.replace(",", ""), txt[:80])
            root.update()
        except Exception as exc:  # noqa: BLE001
            check("全部题库页刷新显示 130,592 题", False, f"{type(exc).__name__}: {exc}")

        bad_popups = [p for p in popups if p[0] in ("showerror", "showwarning")]
        check("自检期间没有错误弹框", not bad_popups, str(bad_popups[:2]) if bad_popups else "")
        check("运行平台", True, f"{sys.platform} / Python {sys.version.split()[0]} / Tk {tk.TkVersion}")
    except Exception as exc:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check("自检执行未抛异常", False, f"{type(exc).__name__}: {exc}")
    finally:
        try:
            if root is not None:
                root.destroy()
        except Exception:  # noqa: BLE001
            pass
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for _, ok in results if ok)
    print(f"\nSELF-TEST {'OK' if passed == len(results) else 'FAILED'} ({passed}/{len(results)})")
    return 0 if passed == len(results) and results else 1


if __name__ == "__main__":
    sys.exit(run())
