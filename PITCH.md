# BreakdownRadar

*Built on KM-Waechter (Vossberg Mobility is a fictional company from a training brief).*

## Who it is for
Fleet operators, leasing firms and car-sharing companies that service cars by a single rule
("service at 80% of the interval") and still get surprise breakdowns.

## What it does
It ranks every car by breakdown risk from 0 to 100 and shows which cars the 80% rule stays
quiet about. It runs on the repo's real code: `km_wachter.py` for wear and the 80% rule,
`radar.py` for the score, `server.py` plus `index.html` for the one-page app.

## What the data showed
On 120 cars, 26 of which broke down:
- **Total mileage and car age do not predict breakdowns.** Broken-down and fine cars average
  the same on both (about 53,400 km vs 53,300 km, 5.9 vs 5.9 years).
- **Three things do:** km since last service, daily driving distance, and load factor.
  The score is built from exactly those, with weights learned from the data.
- **Ranking is better than wear alone:** AUC 0.85 vs 0.79; 7 of the top 10 cars actually broke
  down, against 5 of 10 when ranking by wear only.
- **It surfaces cars the rule misses:** the 80% rule never flagged 9 of the 26 breakdowns, and
  the radar's list (same length as the rule's list, 32 cars) contains 4 of them.
- **What it does not do:** at the same list length both catch 17 of 26 breakdowns. The gain is
  ranking quality and visibility, not a bigger catch count.

These numbers are in-sample (weights learned and tested on the same 120 cars). They need
validation on new data before anyone relies on them.

## What it is worth
Value per fleet = (breakdowns avoided per year) x (cost of one roadside breakdown, minus the
cost of one planned service). Example with clearly made-up inputs: 6,000 cars, 22% breakdown
rate in the history file, if better ranking avoided even 1 in 10 of those, that is about 130
breakdowns a year; at an assumed 400 per avoided breakdown that is about 52,000 per year.
Replace the assumptions with the customer's real costs. The 22% rate comes from the sample
file, not from a real company.

## Run it
```
python3 analyze.py     # ranking and backtest in the terminal
python3 server.py      # then open http://127.0.0.1:8000
```
No installs needed: standard library only.
