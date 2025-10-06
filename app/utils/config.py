"""Configuration loader for centralized base data in data/config.yaml

Provides a lightweight ConfigLoader class with caching and convenience getters
for common option lists used across the app (political_statuses, ethnicities,
positions, education_levels, departments, militia_positions, military_branches,
military_ranks, weather_options, units).

This module intentionally does not change any existing code that consumes
hard-coded lists. It's a backward-compatible way to centralize configuration
so callers can migrate to use ConfigLoader gradually.
"""
from __future__ import annotations

import os
import threading
from typing import Any, Dict, List, Optional

import yaml

_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "config.yaml"
)
_lock = threading.Lock()


class ConfigLoader:
    """Loads YAML config from `data/config.yaml` and provides access helpers.

    Usage:
        cfg = ConfigLoader()
        political = cfg.get("political_statuses")
        or
        cfg.get_political_statuses()

    The loader caches the loaded data. Call `reload()` to force re-read.
    """

    _instance: Optional["ConfigLoader"] = None

    def __new__(cls, path: Optional[str] = None):
        # simple singleton to avoid repeated parsing
        with _lock:
            if cls._instance is None:
                cls._instance = super(ConfigLoader, cls).__new__(cls)
                cls._instance._initialized = False
        return cls._instance

    def __init__(self, path: Optional[str] = None):
        if getattr(self, "_initialized", False):
            return
        self.path = path or _CONFIG_PATH
        self._data: Dict[str, Any] = {}
        self._initialized = True
        self.reload()

    def reload(self) -> None:
        """Force reloading the YAML file from disk."""
        if not os.path.exists(self.path):
            # keep empty data but do not crash; callers can handle missing keys
            self._data = {}
            return
        with open(self.path, "r", encoding="utf-8") as f:
            self._data = yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """Generic getter for top-level keys in the config."""
        return self._data.get(key, default)

    # Convenience typed getters
    def get_political_statuses(self) -> List[str]:
        return list(self.get("political_statuses", []) or [])

    def get_ethnicities(self) -> List[str]:
        return list(self.get("ethnicities", []) or [])

    def get_positions(self) -> List[str]:
        return list(self.get("positions", []) or [])

    def get_education_levels(self) -> List[str]:
        return list(self.get("education_levels", []) or [])

    def get_departments(self) -> List[str]:
        return list(self.get("departments", []) or [])

    def get_militia_positions(self) -> List[str]:
        return list(self.get("militia_positions", []) or [])

    def get_military_branches(self) -> List[str]:
        return list(self.get("military_branches", []) or [])

    def get_military_ranks(self) -> List[str]:
        return list(self.get("military_ranks", []) or [])

    def get_weather_options(self) -> List[str]:
        return list(self.get("weather_options", []) or [])

    def get_units(self) -> List[str]:
        return list(self.get("units", []) or [])
    # Persistence helpers
    def save(self) -> None:
        """Persist current in-memory config back to the YAML file."""
        directory = os.path.dirname(self.path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            yaml.safe_dump(self._data, f, allow_unicode=True, sort_keys=False)

    def set_list(self, key: str, items: List[str]) -> None:
        """Replace a top-level list in the config and save."""
        self._data[key] = list(items)
        self.save()

    def add_item(self, key: str, item: str) -> None:
        """Add item to a list if not present and save."""
        lst = list(self._data.get(key, []) or [])
        if item not in lst:
            lst.append(item)
            self._data[key] = lst
            self.save()

    def update_item(self, key: str, index: int, new_value: str) -> None:
        """Update list item by index and save."""
        lst = list(self._data.get(key, []) or [])
        if 0 <= index < len(lst):
            lst[index] = new_value
            self._data[key] = lst
            self.save()

    def remove_items_by_indices(self, key: str, indices: List[int]) -> None:
        """Remove items from list by their indices (indices may be in any order)."""
        lst = list(self._data.get(key, []) or [])
        for i in sorted(set(indices), reverse=True):
            if 0 <= i < len(lst):
                lst.pop(i)
        self._data[key] = lst
        self.save()


# Module-level helper for quick access
_default_loader: Optional[ConfigLoader] = None


def get_config_loader() -> ConfigLoader:
    global _default_loader
    if _default_loader is None:
        _default_loader = ConfigLoader()
    return _default_loader
