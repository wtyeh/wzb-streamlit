"""Key helper utilities for building Streamlit widget keys with a common page prefix.

Usage:
    from app.utils.key_helpers import mk
    key = mk(prefix, "save_button")

Optionally, for multiple dynamic parts:
    mk(prefix, f"row_{row_id}")

If you need to frequently build keys inside a class, you can also assign:
    self.k = lambda s: mk(self.key_prefix, s)

This keeps key generation logic centralized for easier future changes (e.g.,
adding hashing or validation logic).
"""

from __future__ import annotations

from typing import Iterable

__all__ = ["mk", "mks"]


def mk(prefix: str, suffix: str) -> str:
    """Build a single widget key using a prefix and a suffix.

    Parameters
    ----------
    prefix: Page-level unique prefix (e.g., "veteran_roster").
    suffix: Logical component name (e.g., "add_button").
    """
    return f"{prefix}_{suffix}" if suffix else prefix


def mks(prefix: str, *parts: Iterable[str]) -> str:
    """Join multiple parts after the prefix for a composite key.

    Example:
        mks("militia_training_record", "dialog", f"row_{row_id}")
    """
    tail = "_".join(str(p) for p in parts if p is not None)
    return f"{prefix}_{tail}" if tail else prefix
