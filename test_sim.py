#!/usr/bin/env python3
"""Sim tests for interest-cost-analyzer (no server). Run: python3 test_sim.py"""
import sys

import interest_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # P=100000, 12% p.a., 12 months, monthly compounding
    r = interest_engine.build(interest_engine.parse_inputs(
        {"principal": 100000, "annual_rate_pct": 12, "tenure_months": 12,
         "interest_type": "compound", "compounding": "monthly"}))
    check("compound interest 12682.50", abs(r["compound_interest"] - 12682.50) < 0.01,
          str(r["compound_interest"]))
    check("compound amount 112682.50", abs(r["compound_amount"] - 112682.50) < 0.01)
    check("simple interest 12000", r["simple_interest"] == 12000)
    check("EMI 8884.88", abs(r["emi"] - 8884.88) < 0.01, str(r["emi"]))
    check("EMI total interest 6618.56", abs(r["emi_total_interest"] - 6618.56) < 0.02,
          str(r["emi_total_interest"]))
    check("schedule 12 rows", len(r["schedule"]) == 12)
    check("schedule ends at 0", r["schedule"][-1]["balance"] == 0,
          str(r["schedule"][-1]["balance"]))
    check("schedule first interest 1000", r["schedule"][0]["interest"] == 1000,
          str(r["schedule"][0]["interest"]))
    check("schedule interest falls", r["schedule"][0]["interest"] > r["schedule"][-1]["interest"])
    check("schedule principal sums to P",
          abs(sum(s["principal"] for s in r["schedule"]) - 100000) < 0.02)
    # simple interest, 6 months at 10%: I = 100000*0.10*0.5 = 5000
    r = interest_engine.build(interest_engine.parse_inputs(
        {"principal": 100000, "annual_rate_pct": 10, "tenure_months": 6,
         "interest_type": "simple", "compounding": "monthly"}))
    check("simple 6mo 5000", r["simple_interest"] == 5000)
    check("primary is simple", r["primary_interest"] == 5000)
    # quarterly compounding: A = 100000*(1+0.12/4)^4 = 112550.88
    r = interest_engine.build(interest_engine.parse_inputs(
        {"principal": 100000, "annual_rate_pct": 12, "tenure_months": 12,
         "interest_type": "compound", "compounding": "quarterly"}))
    check("quarterly 112550.88", abs(r["compound_amount"] - 112550.88) < 0.01,
          str(r["compound_amount"]))
    # zero rate: no interest, EMI = P/n
    r = interest_engine.build(interest_engine.parse_inputs(
        {"principal": 12000, "annual_rate_pct": 0, "tenure_months": 12,
         "interest_type": "compound", "compounding": "monthly"}))
    check("zero rate EMI 1000", r["emi"] == 1000)
    check("zero rate interest 0", r["compound_interest"] == 0 and r["emi_total_interest"] == 0)
    # validation
    for bad, why in [
        ({"principal": 0, "annual_rate_pct": 10, "tenure_months": 12}, "zero principal"),
        ({"principal": -5, "annual_rate_pct": 10, "tenure_months": 12}, "negative principal"),
        ({"principal": 1000, "annual_rate_pct": -1, "tenure_months": 12}, "negative rate"),
        ({"principal": 1000, "annual_rate_pct": 101, "tenure_months": 12}, "rate > 100"),
        ({"principal": 1000, "annual_rate_pct": 10, "tenure_months": 0}, "zero tenure"),
        ({"principal": 1000, "annual_rate_pct": 10, "tenure_months": 12.5}, "fractional tenure"),
        ({"principal": 1000, "annual_rate_pct": 10, "tenure_months": 12, "interest_type": "flat"}, "bad interest type"),
        ({"principal": 1000, "annual_rate_pct": 10, "tenure_months": 12, "compounding": "daily"}, "bad compounding"),
        ("not a dict", "non-dict payload"),
    ]:
        try:
            interest_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    md = interest_engine.export_text(r, "md")
    check("export md has EMI", "1,000.00" in md)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
