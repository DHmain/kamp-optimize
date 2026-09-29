import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from services.time_series_audit import audit_time_series_15m


def test_time_series_audit_counts_continuous_windows() -> None:
    audit = audit_time_series_15m(Path(__file__).resolve().parents[1])

    assert audit["canonical_slot_count"] == audit["canonical_day_count"] * 96
    assert audit["continuity_gap_count"] == 2
    assert audit["valid_window_count"] < audit["candidate_window_count"]
    assert audit["excluded_window_count"] > 0
