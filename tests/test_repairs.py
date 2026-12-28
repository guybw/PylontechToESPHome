"""Tests for the pure no_barcode repair bookkeeping helpers."""

from __future__ import annotations

import importlib.util
import pathlib

# Load repairs.py directly (it has no Home Assistant imports) so these tests
# run without a HA install, like test_protocol.py.
_REPAIRS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "custom_components"
    / "pylontech_esphome"
    / "repairs.py"
)
_spec = importlib.util.spec_from_file_location("pylontech_repairs", _REPAIRS)
assert _spec is not None and _spec.loader is not None
repairs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(repairs)


def test_issue_id_uses_entry_and_module():
    assert repairs.issue_id("abc123", 10) == "abc123_no_barcode_10"


def test_has_identity_accepts_manufacturer_or_model():
    assert repairs.has_identity({"manufacturer": "Pylon", "model": "US2000C"}) is True
    assert repairs.has_identity({"manufacturer": "Pylon"}) is True
    assert repairs.has_identity({"model": "US2000C"}) is True
    # Parsed empty/error `info` reply must not be treated as a real pack.
    assert repairs.has_identity({}) is False
    assert repairs.has_identity(None) is False
    assert repairs.has_identity({"manufacturer": "", "model": ""}) is False


def test_has_barcode_requires_non_empty_barcode():
    assert repairs.has_barcode({"barcode": "H22D015C32240283"}) is True
    assert repairs.has_barcode({"barcode": ""}) is False
    assert repairs.has_barcode({}) is False
    assert repairs.has_barcode(None) is False


def test_stale_modules_clears_ghost_module_in_known_cache():
    # module_info contained a phantom module 10 from a corrupted pwr reply.
    stale = repairs.stale_modules({1, 2, 3, 4, 5}, {1, 2, 3, 4, 5, 10})
    assert stale == {10}


def test_stale_modules_sweeps_all_unused_slots_on_first_poll():
    # Regression: `range(1, 17) - present` raised TypeError at runtime.
    stale = repairs.stale_modules(
        {1, 2, 3, 4, 5}, {1, 2, 3, 4, 5}, sweep_all_slots=True
    )
    assert stale == set(range(6, 17))


def test_stale_modules_without_sweep_keeps_present_modules():
    stale = repairs.stale_modules({1, 2, 3}, {1, 2, 3}, sweep_all_slots=False)
    assert stale == set()


def test_stale_modules_with_sweep_and_ghost_does_not_drop_present_modules():
    stale = repairs.stale_modules(
        {1, 2, 3, 4, 5}, {1, 2, 3, 4, 5, 10}, sweep_all_slots=True
    )
    assert stale == set(range(6, 17))
