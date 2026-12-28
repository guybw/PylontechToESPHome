"""Pure helpers for per-module serial (barcode) repair issues."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

# The console `pwr` table has 16 module slots (1..16).
MAX_MODULES = 16


def issue_id(entry_id: str, module: int) -> str:
    """Return the repair issue id for a module's missing-barcode repair."""
    return f"{entry_id}_no_barcode_{module}"


def has_identity(info: Mapping[str, Any] | None) -> bool:
    """True if an ``info N`` reply identifies a real module.

    An empty or error reply parses to ``{}`` (no manufacturer/model) and must
    not be mistaken for a pack with a blank barcode.
    """
    return bool(info and (info.get("manufacturer") or info.get("model")))


def has_barcode(info: Mapping[str, Any] | None) -> bool:
    """True if the parsed module identity contains a non-blank barcode."""
    return bool(info and info.get("barcode"))


def stale_modules(
    present: Iterable[int],
    known: Iterable[int],
    *,
    sweep_all_slots: bool = False,
    max_modules: int = MAX_MODULES,
) -> set[int]:
    """Return module numbers whose stale no_barcode repair must be deleted.

    ``known`` is the cached module_info keys, which can contain a module that
    is no longer in the stack. On the first poll after startup
    ``sweep_all_slots`` also clears issues for all other slots 1..max_modules,
    including repairs that outlived the in-memory cache.
    """
    present_set = set(present)
    missing = {num for num in known if num not in present_set}
    if sweep_all_slots:
        missing.update(set(range(1, max_modules + 1)) - present_set)
    return missing
