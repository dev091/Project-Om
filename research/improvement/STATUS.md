# Self-improvement ledger status

Generated from `ledger.jsonl` by `python -m src.trimurti.selfimprove`. Do not edit by hand; `verify` replays every entry.

Champion (the spec the next cycle must beat): `slope_t(w=10,t>2.25)`

Production rule in `src/vishnu/memory.py`: `monotonic(w=3)`, unchanged. Adopting a champion is a reviewed commit, never a step this loop takes.

**Saturated:** the last 68 cycles found nothing that beats the champion on this benchmark. Further gain needs a harder declared benchmark (autocorrelated or heavy-tailed noise, or instrument data). Choosing the exam is an evaluator decision, so the loop reports this rather than changing its own benchmark.

| cycle | date | decision | baseline | dev pick | dev pick holdout detection | dev pick holdout false alarm |
|---|---|---|---|---|---|---|
| SELFIMPROVE-0001 | 2026-09-27 | REJECT | `monotonic(w=3)` | `slope_t(w=10,t>2)` | 1772/2000 = 88.60% [87.13%, 89.92%] | 96/2000 = 4.80% [3.95%, 5.83%] |
| SELFIMPROVE-0002 | 2026-09-28 | RETAIN | `monotonic(w=3)` | `slope_t(w=10,t>2.25)` | 1694/2000 = 84.70% [83.06%, 86.21%] | 49/2000 = 2.45% [1.86%, 3.22%] |
| SELFIMPROVE-0003 | 2026-09-29 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0004 | 2026-09-30 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0005 | 2026-10-01 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0006 | 2026-10-02 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0007 | 2026-10-03 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0008 | 2026-10-04 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0009 | 2026-10-05 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0010 | 2026-10-06 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0011 | 2026-10-07 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0012 | 2026-10-08 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0013 | 2026-10-09 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0014 | 2026-10-10 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0015 | 2026-10-11 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0016 | 2026-10-12 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0017 | 2026-10-13 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0018 | 2026-10-14 | REJECT | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2)` | 1777/2000 = 88.85% [87.40%, 90.16%] | 81/2000 = 4.05% [3.27%, 5.01%] |
| SELFIMPROVE-0019 | 2026-10-15 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0020 | 2026-10-16 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0021 | 2026-10-17 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0022 | 2026-10-18 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0023 | 2026-10-19 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0024 | 2026-10-20 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0025 | 2026-10-21 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0026 | 2026-10-22 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0027 | 2026-11-01 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0028 | 2026-11-02 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0029 | 2026-11-03 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0030 | 2026-11-04 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0031 | 2026-11-05 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0032 | 2026-11-06 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0033 | 2026-11-07 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0034 | 2026-11-08 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0035 | 2026-11-09 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0036 | 2026-11-10 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0037 | 2026-11-11 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0038 | 2026-11-12 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0039 | 2026-11-13 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0040 | 2026-11-14 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0041 | 2026-11-15 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0042 | 2026-11-16 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0043 | 2026-11-17 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0044 | 2026-11-18 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0045 | 2026-11-19 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0046 | 2026-11-20 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0047 | 2026-11-21 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0048 | 2026-11-22 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0049 | 2026-11-23 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0050 | 2026-11-24 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.75)` | — | — |
| SELFIMPROVE-0051 | 2026-11-25 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0052 | 2026-11-26 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0053 | 2026-11-27 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0054 | 2026-11-28 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0055 | 2026-11-29 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0056 | 2026-11-30 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0057 | 2026-12-02 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0058 | 2026-12-03 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0059 | 2026-12-04 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0060 | 2026-12-05 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0061 | 2026-12-06 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0062 | 2026-12-07 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0063 | 2026-12-08 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0064 | 2026-12-09 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0065 | 2026-12-10 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0066 | 2026-12-11 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0067 | 2026-12-12 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0068 | 2026-12-13 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0069 | 2026-12-15 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0070 | 2026-12-16 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0071 | 2026-12-17 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0072 | 2026-12-18 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0073 | 2026-12-19 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0074 | 2026-12-20 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0075 | 2026-12-21 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0076 | 2026-12-22 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0077 | 2026-12-23 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0078 | 2026-12-24 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0079 | 2026-12-25 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0080 | 2026-12-26 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0081 | 2026-12-27 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.75)` | — | — |
| SELFIMPROVE-0082 | 2026-12-28 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0083 | 2026-12-29 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0084 | 2026-12-30 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0085 | 2026-12-31 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
| SELFIMPROVE-0086 | 2027-01-01 | NO_CHANGE | `slope_t(w=10,t>2.25)` | `slope_t(w=10,t>2.5)` | — | — |
