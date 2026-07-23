"""Load the vendored PrompterKit library (MIT — Snap Synapse / spieldbergo)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

_MODULE: ModuleType | None = None


def load_kit() -> ModuleType:
    global _MODULE
    if _MODULE is not None:
        return _MODULE
    path = Path(__file__).resolve().parent / "vendor" / "prompter_kit.py"
    if not path.exists():
        raise RuntimeError(f"Vendored PrompterKit missing at {path}")
    spec = importlib.util.spec_from_file_location("prompter_vendor_prompter_kit", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load vendored PrompterKit")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _MODULE = module
    return module
