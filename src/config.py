from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class Config:
    def __init__(self, data: dict[str, Any], base_dir: Path) -> None:
        self._data = data
        self.base_dir = base_dir

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> "Config":
        path = Path(config_path).resolve()
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return cls(data=data, base_dir=path.parent.parent)

    def get(self, *keys: str, default: Any = None) -> Any:
        current: Any = self._data
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return default
            current = current[key]
        return current

    def path(self, *keys: str, default: str | None = None) -> Path:
        value = self.get(*keys, default=default)
        if value is None:
            raise ValueError(f"Missing config value for {'.'.join(keys)}")
        return (self.base_dir / str(value)).resolve()
