# test_fleet_report.py
from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_summary_survives_missing_service_reading():
    # VOS-7788 has no "last_service_km": it must not crash the report, must not count as due,
    # and must not drag the average (only VOS-4471's ~99.33% wear counts).
    fleet = [
        {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
        {"id": "VOS-7788", "odometer": 92000},
    ]
    summary = fleet_summary(fleet)
    assert summary["count"] == 2
    assert summary["due"] == 1
    assert abs(summary["average_wear"] - 99.33) < 0.01
