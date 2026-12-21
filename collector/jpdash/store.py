"""data/ 以下の JSON の読み書き。"""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("JPDASH_DATA_DIR", ROOT / "data"))
CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "indicators.yaml"
SOURCES_PATH = Path(__file__).resolve().parents[1] / "config" / "news_sources.yaml"


def read_json(name: str, default=None):
    path = DATA_DIR / name
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(name: str, data) -> Path:
    path = DATA_DIR / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path
