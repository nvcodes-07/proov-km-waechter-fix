# What I checked, and what the agent got wrong

## What the agent got wrong
- **Its first "fix" list was incomplete.** After the first round the agent reported the wear bug fixed and the report working, but `python verify.py` still showed the km-to-miles conversion failing. The inverted factor (1.609 is km per mile, not miles per km) had a comment saying "do not touch", and the agent only found it in the helper sweep, not in the tests. Lesson: the tests were green-able without catching it, only `verify.py` and reading the numbers did.
- **A "do not touch" comment was wrong.** The nightly UK partner report overstated distance by about 2.6 times (100 km printed as 160.9 miles) because of it.
- **"All eleven checks pass" was not true.** At hand-in time the repo was at 8 of 11, then 9 of 11. Running `verify.py` instead of trusting the summary showed it.
- **The new risk radar did not beat the 80% rule the way it first looked.** At the same list length (32 cars) both catch 17 of 26 breakdowns. The real gain is ranking quality (AUC 0.85 vs 0.79) and cars the rule misses, and that is in-sample. This was found by running the backtest before building the demo, and the page and PITCH.md say so.

## What I checked before I accepted its work
- Ran the tests before and after: 3 failed at first, 4 pass now (the 4th is the new missing-reading test).
- Checked the rules are untouched: `SERVICE_INTERVAL_KM = 15000` and `WARN_AT_PERCENT = 80` in the code, and `service_interval_km = 15000` and `warn_at_percent = 80` in settings.cfg. `verify.py` checks both and they pass.
- Confirmed the wear fix by hand: 14,900 of 15,000 km is 99.33%, not 0.
- Confirmed the miles fix by hand: 100 km is 62.1 miles.
- Compared each branch with GitHub after pushing: no commits ahead or behind.

## What the data actually said
Total mileage and car age do not predict breakdowns: cars that broke down and cars that did not average the same on both (about 53,400 vs 53,300 km, 5.9 vs 5.9 years). What does separate them is km since last service, average daily distance and load factor. Of 26 breakdowns in 120 cars, the 80% rule never flagged 9.
