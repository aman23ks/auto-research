from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def ensure_parent_dir(path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")[:80] or "report"


def write_text(path: str | Path, content: str) -> None:
    ensure_parent_dir(path)
    Path(path).write_text(content, encoding="utf-8")


def write_json(path: str | Path, payload: Any) -> None:
    ensure_parent_dir(path)
    Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
