#!/usr/bin/env python3
from __future__ import annotations

import importlib.machinery
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "runtime"
PYC_TAG = "cpython-312"


class OriginLoader(importlib.machinery.SourcelessFileLoader):
    """Read bytecode from a .pyc path while exposing a .py origin as __file__."""

    def __init__(self, fullname: str, pyc_path: Path, origin_py: Path) -> None:
        super().__init__(fullname, str(pyc_path))
        self._origin_py = str(origin_py)
        self._pyc_path = str(pyc_path)

    def get_filename(self, fullname: str) -> str:  # noqa: ARG002
        return self._origin_py

    def get_data(self, path: str) -> bytes:  # noqa: ARG002
        with open(self._pyc_path, "rb") as fh:
            return fh.read()


def load_pyc(name: str, package: str | None = None) -> types.ModuleType:
    fullname = f"{package}.{name}" if package else name
    pyc = CACHE / f"{name}.{PYC_TAG}.pyc"
    if not pyc.is_file():
        raise FileNotFoundError(pyc)
    origin = ROOT / f"{name}.py"
    loader = OriginLoader(fullname, pyc, origin)
    spec = importlib.util.spec_from_loader(fullname, loader, origin=str(origin))
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot build spec for {fullname}")
    module = importlib.util.module_from_spec(spec)
    # Module body may read __file__ at import time (e.g. help_text.txt beside it).
    module.__file__ = str(origin)
    module.__cached__ = str(pyc)
    sys.modules[fullname] = module
    if package:
        parent = sys.modules[package]
        setattr(parent, name, module)
    spec.loader.exec_module(module)
    module.__file__ = str(origin)
    module.__cached__ = str(pyc)
    return module


def ensure_tools_fmerge_status() -> None:
    if "tools" not in sys.modules:
        tools = types.ModuleType("tools")
        tools.__path__ = [str(ROOT)]  # type: ignore[attr-defined]
        sys.modules["tools"] = tools
    if "tools.fmerge_status" not in sys.modules:
        load_pyc("fmerge_status", package="tools")


def main() -> None:
    sys.path.insert(0, str(ROOT))
    # help_text.txt must sit beside the synthetic result_actions.py origin
    help_src = ROOT / "help_text.txt"
    if not help_src.is_file():
        raise SystemExit(f"missing {help_src}")

    ensure_tools_fmerge_status()

    runtime = None
    for name in (
        "theme",
        "audit",
        "index_snapshot",
        "config",
        "file_actions",
        "indexer",
        "search",
        "result_actions",
        "app",
    ):
        if name not in sys.modules:
            load_pyc(name)
        if name == "indexer":
            import fseek_incremental_runtime

            runtime = fseek_incremental_runtime.install_indexer(
                sys.modules["indexer"],
                sys.modules["index_snapshot"],
                sys.modules["config"],
            )
        elif name == "search" and runtime is not None:
            import fseek_incremental_runtime

            fseek_incremental_runtime.install_search(
                sys.modules["search"], sys.modules["indexer"], runtime
            )
        elif name == "app" and runtime is not None:
            import fseek_incremental_runtime

            fseek_incremental_runtime.install_app(sys.modules["app"], runtime)
            import fseek_update_reset

            fseek_update_reset.install_update_reset(sys.modules["app"])
            import asists_ui

            asists_ui.install(sys.modules["app"])

    app = sys.modules["app"]
    if hasattr(app, "main"):
        app.main()
        return
    raise SystemExit("app.main missing from recovered bytecode")


if __name__ == "__main__":
    main()
