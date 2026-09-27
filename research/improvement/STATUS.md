# Self-improvement ledger status

Generated from `ledger.jsonl` by `python -m src.trimurti.selfimprove`. Do not edit by hand; `verify` replays every entry.

Champion (the spec the next cycle must beat): `monotonic(w=3)`

Production rule in `src/vishnu/memory.py`: `monotonic(w=3)`, unchanged. Adopting a champion is a reviewed commit, never a step this loop takes.

| cycle | date | decision | baseline | dev pick | dev pick holdout detection | dev pick holdout false alarm |
|---|---|---|---|---|---|---|
| SELFIMPROVE-0001 | 2026-09-27 | REJECT | `monotonic(w=3)` | `slope_t(w=10,t>2)` | 1772/2000 = 88.60% [87.13%, 89.92%] | 96/2000 = 4.80% [3.95%, 5.83%] |
