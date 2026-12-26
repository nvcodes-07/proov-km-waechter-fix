# radar.py
# BreakdownRadar: ranks cars by breakdown risk (0-100) from fleet_history.csv.
# Weights are learned from the data, not assumed: a column only counts if it clearly
# separates the cars that broke down from the ones that did not.

import csv
import statistics
from typing import Any

from km_wachter import needs_service, wear_percent, SERVICE_INTERVAL_KM

HISTORY_FILE = "fleet_history.csv"
FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_SEPARATION = 0.3  # a column must move the group averages by 0.3 std devs to count


def load_history(path: str = HISTORY_FILE) -> list[dict[str, Any]]:
    """Read the history file; numeric columns become numbers."""
    with open(path, newline="") as f:
        return [
            {k: (v if k == "car_id" else float(v)) for k, v in row.items()}
            for row in csv.DictReader(f)
        ]


def separation(rows: list[dict[str, Any]], column: str) -> float:
    """How far apart the broke-down and fine groups are in this column, in std devs."""
    broke = [r[column] for r in rows if r["broke_down"] == 1]
    fine = [r[column] for r in rows if r["broke_down"] == 0]
    spread = statistics.pstdev([r[column] for r in rows])
    return (statistics.mean(broke) - statistics.mean(fine)) / spread if spread else 0.0


def learn_weights(rows: list[dict[str, Any]]) -> dict[str, float]:
    """Weight each column by its separation; weak or negative columns get weight 0."""
    raw = {c: separation(rows, c) for c in FEATURES}
    kept = {c: s for c, s in raw.items() if s >= MIN_SEPARATION}
    total = sum(kept.values())
    return {c: (kept[c] / total if c in kept else 0.0) for c in FEATURES}


def score_cars(rows: list[dict[str, Any]], weights: dict[str, float]) -> list[dict[str, Any]]:
    """Return every car with a 0-100 risk score, highest risk first."""
    lo = {c: min(r[c] for r in rows) for c in FEATURES}
    hi = {c: max(r[c] for r in rows) for c in FEATURES}
    scored = []
    for r in rows:
        risk = 100 * sum(
            w * (r[c] - lo[c]) / (hi[c] - lo[c]) for c, w in weights.items() if w
        )
        car = {"id": r["car_id"], "odometer": r["odometer_km"],
               "last_service_km": r["odometer_km"] - r["km_since_service"]}
        scored.append({
            "id": r["car_id"],
            "risk": round(risk, 1),
            "wear": round(wear_percent(r["km_since_service"], SERVICE_INTERVAL_KM), 1),
            "flagged_by_80_rule": needs_service(car),
            "broke_down": int(r["broke_down"]),
            "odometer_km": int(r["odometer_km"]),
            "km_since_service": int(r["km_since_service"]),
            "avg_daily_km": int(r["avg_daily_km"]),
            "load_factor": r["load_factor"],
            "age_years": int(r["age_years"]),
        })
    return sorted(scored, key=lambda c: c["risk"], reverse=True)


def auc(scored: list[dict[str, Any]], key: str) -> float:
    """Chance that a random broken-down car outranks a random fine one (0.5 = coin flip)."""
    pos = [c[key] for c in scored if c["broke_down"]]
    neg = [c[key] for c in scored if not c["broke_down"]]
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def backtest(scored: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare the radar with the 80% rule on the same history (in-sample, 120 cars)."""
    n = sum(c["flagged_by_80_rule"] for c in scored)
    by_wear = sorted(scored, key=lambda c: c["wear"], reverse=True)
    missed = [c for c in scored if c["broke_down"] and not c["flagged_by_80_rule"]]
    return {
        "cars_listed": n,
        "breakdowns_total": sum(c["broke_down"] for c in scored),
        "caught_by_80_rule": sum(c["broke_down"] for c in scored if c["flagged_by_80_rule"]),
        "caught_by_radar": sum(c["broke_down"] for c in scored[:n]),
        "top10_hits_radar": sum(c["broke_down"] for c in scored[:10]),
        "top10_hits_wear": sum(c["broke_down"] for c in by_wear[:10]),
        "missed_by_rule": len(missed),
        "missed_but_in_radar_list": sum(1 for c in scored[:n] if c in missed),
        "auc_radar": round(auc(scored, "risk"), 2),
        "auc_wear": round(auc(scored, "wear"), 2),
    }


def run() -> tuple[dict[str, float], list[dict[str, Any]]]:
    """Load the history, learn weights, score the fleet."""
    rows = load_history()
    weights = learn_weights(rows)
    return weights, score_cars(rows, weights)


if __name__ == "__main__":
    rows = load_history()
    print("How strongly each column separates broken-down cars from fine ones:")
    for col in FEATURES:
        print(f"  {col:17s} {separation(rows, col):+.2f}")
    weights, scored = run()
    print("Weights used:", {c: round(w, 2) for c, w in weights.items() if w})
    print("Top 10 risk:")
    for c in scored[:10]:
        print(f"  {c['id']}  risk {c['risk']:5.1f}  wear {c['wear']:5.1f}%  broke_down={c['broke_down']}")
    print("Backtest:", backtest(scored))
