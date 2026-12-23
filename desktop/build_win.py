#!/usr/bin/env python3
"""把桌面工作台打成 Windows 免安装 zip（在 macOS 或 Windows 上都能执行）。

结构：
    output/K12QuestionBank-windows/
        K12QuestionBank.bat        # 双击启动（找 pythonw / pyw，不弹黑框）
        README.txt                 # 使用说明（含来源与许可、自检命令）
        desktop/src/*.py           # 应用源码（跨平台同一套）
        desktop/seed/              # 内置样题库（gzip 约 19MB，首启动自动导入）
        desktop/original/          # 82 册 / 1693 点出厂快照
        knowledge-map/ src/ assets/  # 知识点地图、生成管道、Logo
    output/K12-Question-Bank-v<ver>-windows.zip

运行要求：目标机器装有 python.org 的 Python 3.9+（自带 tkinter）。
不需要管理员权限、不写注册表，解压到任意目录即可；用户数据在 %APPDATA%\\K12题库工厂\\。
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")
STAGE_NAME = "K12QuestionBank-windows"
STAGE_DIR = os.path.join(OUTPUT_DIR, STAGE_NAME)

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store",
                                "output", "backups", "build", "*.app")

COPY_DIRS = ("desktop/src", "desktop/seed", "desktop/original",
             "knowledge-map", "src", "assets")

BAT = r"""@echo off
setlocal
set "APP=%~dp0desktop\src\app.py"
where pythonw >nul 2>nul
if not errorlevel 1 (
  start "" pythonw "%APP%"
  exit /b 0
)
where pyw >nul 2>nul
if not errorlevel 1 (
  start "" pyw -3 "%APP%"
  exit /b 0
)
echo.
echo Python 3 was not found. Please install Python 3.9+ from:
echo   https://www.python.org/downloads/windows/
echo and tick "Add python.exe to PATH" during setup.
echo.
pause
exit /b 1
"""

README = """K12 题库工厂 · Windows 版（v{version}）
==========================================

一、这是什么
  开源的 K12 选择题题库 + 出题桌面工具（Windows 版）。
  安装包已内置 130,591 道单选题（小学 / 初中 × 语文 / 数学 / 英语），
  首次启动、且「全部题库」为空时会自动导入，约 1~2 秒，不需要联网，也不需要 API Key。

二、怎么用
  1. 先装 Python 3.9 或更高版本（python.org 官方安装包，自带 tkinter）：
     https://www.python.org/downloads/windows/
     安装时勾选 "Add python.exe to PATH"。
  2. 解压本压缩包到任意目录（路径可以带中文），双击 K12QuestionBank.bat 启动。
     （窗口不会自动关闭：若一闪而过，请在该目录打开 cmd，运行
       python desktop\\src\\app.py  查看报错。）
  3. 首次启动会自动导入内置题库，状态栏会显示「全部题库 130591 题」。

三、数据放在哪
  配置、题库、任务都在：%APPDATA%\\K12题库工厂\\
  （资源管理器地址栏输入 %APPDATA% 回车即可看到）
  卸载 = 删除解压出来的目录；如需彻底清除配置再删上面这个数据目录。

四、自检（可选，用于排查环境）
  在本目录打开 cmd：
      python desktop\\src\\app.py --self-test
  全部 PASS 且退出码为 0 说明环境与题库导入、导入导出链路正常。

五、题库来源与许可（使用前必读）
  来源：K12 题库工厂  https://github.com/mtvtopcom/k12-question-bank
  许可：题库内容 CC BY 4.0；软件代码 MIT。
  使用、转载、改编或再分发题库内容时须注明来源，建议照抄：
    本题库来自「K12 题库工厂」（https://github.com/mtvtopcom/k12-question-bank），
    按 CC BY 4.0 许可使用。

六、常见问题
  * 提示找不到 Python：没装 Python，或安装时没勾选 Add to PATH；重装并勾选即可。
  * 提示 No module named tkinter：请使用 python.org 官方安装包（默认带 tcl/tk）。
  * macOS 版请到 Releases 下载 K12-Question-Bank-<版本>-macos.zip。
"""


def app_version() -> str:
    with open(os.path.join(HERE, "src", "app.py"), encoding="utf-8") as f:
        m = re.search(r'^VERSION\s*=\s*"([^"]+)"', f.read(), re.M)
    return m.group(1) if m else "0.0.0"


def stage() -> str:
    shutil.rmtree(STAGE_DIR, ignore_errors=True)
    os.makedirs(STAGE_DIR, exist_ok=True)
    for rel in COPY_DIRS:
        src = os.path.join(PROJECT_ROOT, rel)
        if not os.path.isdir(src):
            raise SystemExit(f"打包失败，缺少目录：{rel}")
        shutil.copytree(src, os.path.join(STAGE_DIR, rel), ignore=IGNORE)

    # 运行必需文件校验
    required = [
        os.path.join(STAGE_DIR, "desktop", "src", "app.py"),
        os.path.join(STAGE_DIR, "desktop", "seed", "all_questions.jsonl.gz"),
        os.path.join(STAGE_DIR, "desktop", "original", "library.json.gz"),
        os.path.join(STAGE_DIR, "knowledge-map", "volumes"),
        os.path.join(STAGE_DIR, "assets", "logo.png"),
    ]
    missing = [p for p in required if not os.path.exists(p)]
    if missing:
        raise SystemExit("打包失败，缺少运行文件：" + ", ".join(missing))

    ver = app_version()
    with open(os.path.join(STAGE_DIR, "K12QuestionBank.bat"), "w",
              encoding="ascii", newline="\r\n") as f:
        f.write(BAT)
    with open(os.path.join(STAGE_DIR, "README.txt"), "w",
              encoding="utf-8-sig", newline="\r\n") as f:
        f.write(README.format(version=ver))
    return ver


def make_zip(ver: str) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out = os.path.join(OUTPUT_DIR, f"K12-Question-Bank-v{ver}-windows.zip")
    if os.path.exists(out):
        os.remove(out)
    files = []
    for dirpath, _dirs, names in os.walk(STAGE_DIR):
        for name in names:
            files.append(os.path.join(dirpath, name))
    files.sort()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in files:
            arc = os.path.relpath(path, os.path.dirname(STAGE_DIR))
            arc = arc.replace(os.sep, "/")           # zip 内统一用 /
            info = zipfile.ZipInfo.from_file(path, arc)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o644 & 0xFFFF) << 16
            with open(path, "rb") as f:
                zf.writestr(info, f.read(), compresslevel=6)
    return out


def main() -> int:
    ver = stage()
    out = make_zip(ver)
    size_mb = os.path.getsize(out) / 1e6
    print(f"已生成 {out}")
    print(f"  版本: {ver} · 大小: {size_mb:.1f} MB · 文件数: "
          f"{sum(len(n) for _, _, n in os.walk(STAGE_DIR))}")
    print("  解压后双击 K12QuestionBank.bat 启动（需 python.org 的 Python 3.9+）。")
    print("  自检：python desktop/src/app.py --self-test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
