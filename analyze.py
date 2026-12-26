# analyze.py
# Summary: km since last service, daily driving distance and load factor predict breakdowns;
# total mileage and car age do NOT (broken-down and fine cars average the same on both).
# The risk score (0-100) blends the three real predictors and ranks the fleet, highest first.
#
# Run it:  python3 analyze.py
# The scoring logic lives in radar.py so the web page (server.py) uses the very same code.

import radar


def main() -> None:
    """Print which columns separate the groups, then the fleet ranked by risk."""
    rows = radar.load_history()
    print("Separation between broken-down and fine cars (in standard deviations):")
    for column in radar.FEATURES:
        print(f"  {column:17s} {radar.separation(rows, column):+.2f}")

    weights, scored = radar.run()
    used = ", ".join(f"{c} {w:.0%}" for c, w in weights.items() if w)
    print(f"\nRisk score built from: {used}\n")

    print("Cars ranked by breakdown risk (top 15):")
    for c in scored[:15]:
        rule = "FLAGGED" if c["flagged_by_80_rule"] else "not flagged"
        print(f"  {c['id']}  risk {c['risk']:5.1f}  wear {c['wear']:6.1f}%  80% rule: {rule}")

    print("\nBacktest on this history (in-sample, 120 cars):")
    for name, value in radar.backtest(scored).items():
        print(f"  {name}: {value}")


if __name__ == "__main__":
    main()
