from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from . import ROOT


def load_config(path: Path | None = None) -> dict[str, Any]:
    return yaml.safe_load((path or ROOT / "config.yaml").read_text())
