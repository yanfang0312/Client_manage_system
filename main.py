"""本地开发入口：``python main.py`` 或 ``.venv/bin/python -m uvicorn main:app --reload``。

PyCharm 默认可能使用系统 Python（没有安装项目依赖）。
直接运行本文件时，会自动切换到项目内的 ``.venv``，避免
``ModuleNotFoundError: No module named 'jwt'`` 之类的启动失败。
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
VENV_PYTHON = (
    PROJECT_ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
)


def _has_runtime_dependencies() -> bool:
    required = ("fastapi", "uvicorn", "tortoise", "aiomysql", "jwt", "pydantic_settings")
    return all(importlib.util.find_spec(name) is not None for name in required)


def _use_project_venv() -> None:
    """当前解释器缺少依赖时，用项目 .venv 重新执行本脚本。"""
    if os.environ.get("CMS_SKIP_VENV") == "1":
        return
    if not VENV_PYTHON.exists():
        return
    if Path(sys.prefix).resolve() == (PROJECT_ROOT / ".venv").resolve():
        return
    if _has_runtime_dependencies():
        return
    if sys.gettrace() is not None:
        print("[提示] 调试模式下检测到依赖缺失，将切换到 .venv 启动；如需断点调试，请把 IDE 解释器设为 .venv。")
    try:
        os.execv(
            str(VENV_PYTHON),
            [str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]],
        )
    except OSError as exc:
        print(f"[提示] 自动切换 .venv 失败：{exc}")


if __name__ == "__main__":
    _use_project_venv()

try:
    from app.main import app
except ModuleNotFoundError as exc:
    if __name__ == "__main__":
        print(f"\n[启动失败] 缺少 Python 依赖：{exc.name}")
        print("请执行以下命令安装：")
        print(f"  {VENV_PYTHON} -m pip install -r {PROJECT_ROOT / 'requirements.txt'}")
    raise

if __name__ == "__main__":
    import uvicorn

    os.chdir(PROJECT_ROOT)

    # 调试模式下关闭 reload：
    # reload 会再开子进程执行接口，PyCharm 的断点容易挂不上。
    # PyCharm 调试时会注入 pydevd，此时 sys.gettrace() 通常也不为 None。
    debugging = sys.gettrace() is not None or "pydevd" in sys.modules
    reload_enabled = not debugging and os.environ.get("CMS_RELOAD", "1") != "0"

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=reload_enabled,
        reload_dirs=[str(PROJECT_ROOT / "app")] if reload_enabled else None,
    )
