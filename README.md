# Interest Cost Analyzer

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Simple + compound interest on a borrowing, an EMI-style monthly reducing-balance breakdown, and total interest vs principal — so you can see what a loan really costs.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Local JSON storage under `data/`.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Simple interest: I = P x r x t; amount = P + I.
- Compound interest: A = P x (1 + r/m)^(m x t), r = annual rate as a decimal, m = compounding periods per year, t = years.
- EMI (reducing balance): EMI = P x r_m x (1+r_m)^n / ((1+r_m)^n - 1), r_m = annual rate / 12 / 100, n = months; zero rate gives EMI = P/n.
- Total interest (EMI) = EMI x n - principal. No rate is assumed anywhere — the annual rate is always your input.

Sources (11 Nov 2026 search): Goodreturns EMI calculator; toolmasta.com EMI formula guide; loanspaid.com methodology (zero-rate degeneration).