#!/usr/bin/env python3
"""平台差异集中在这里：字体、修饰键名、DPI、用系统方式打开文件/目录。

macOS 与 Windows 共用同一套界面代码，只有这几处需要按系统分流：
- ``UI_FONT`` / ``MONO_FONT``：Windows 用微软雅黑 UI 与 Consolas，中文不发虚、
  等宽处不落回衬线；macOS 用系统默认字体与 Menlo。
- ``MOD_KEY``：界面提示里的多选修饰键（Mac 是 Command，Windows 是 Ctrl）。
- ``setup_process()``：Windows 启动前声明 DPI 感知，高分屏不糊。
- ``configure_fonts(root)``：Windows 把 Tk 命名字体统一到微软雅黑 UI。
- ``open_path()``：Windows 用 ``os.startfile``，macOS 用 ``open``，Linux 用 ``xdg-open``。
"""
from __future__ import annotations

import os
import subprocess
import sys

IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"

UI_FONT = "Microsoft YaHei UI" if IS_WIN else ""
MONO_FONT = "Consolas" if IS_WIN else "Menlo"
MOD_KEY = "Command" if IS_MAC else "Ctrl"


def setup_process() -> None:
    """进程级初始化：Windows 声明 DPI 感知；其它平台不做任何事。"""
    if not IS_WIN:
        return
    try:
        import ctypes
        try:
            # PROCESS_SYSTEM_DPI_AWARE：按系统 DPI 缩放，Tk 自己会换算字体与控件
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:  # noqa: BLE001 —— Windows 7 没有 shcore，退到 user32
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:  # noqa: BLE001 —— 拿不到也不影响运行
        pass


def configure_fonts(root) -> None:
    """Windows：把 Tk 命名字体统一成微软雅黑 UI（默认 Segoe UI 的中文回退不统一）。"""
    if not IS_WIN:
        return
    try:
        import tkinter.font as tkfont
    except Exception:  # noqa: BLE001
        return
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont",
                 "TkCaptionFont", "TkSmallCaptionFont", "TkIconFont", "TkTooltipFont"):
        try:
            tkfont.nametofont(name).configure(family=UI_FONT)
        except Exception:  # noqa: BLE001
            pass


def open_path(path: str) -> None:
    """用系统默认程序打开文件或目录；失败静默（与旧实现一致）。"""
    try:
        if IS_WIN:
            os.startfile(path)  # type: ignore[attr-defined]  # noqa: S606
        elif IS_MAC:
            subprocess.run(["open", path], check=False)
        else:
            subprocess.run(["xdg-open", path], check=False)
    except Exception:  # noqa: BLE001
        pass
