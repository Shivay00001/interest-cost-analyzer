#!/usr/bin/env python3
"""Interest Cost Analyzer — free-ai-apps #38.

Verified formulas (see README for sources):
  Simple interest:  I = P x r x t;  Amount = P + I
  Compound interest: A = P x (1 + r/m)^(m x t)
    (r = annual rate as a decimal, m = compounding periods per year,
     t = years)
  EMI (reducing balance): EMI = P x r_m x (1+r_m)^n / ((1+r_m)^n - 1)
    (r_m = annual rate / 12 / 100, n = months; rate 0 -> EMI = P/n)
  Total interest (EMI) = EMI x n - P
No rate is assumed: the annual rate is always the user's input.
"""
import math

COMPOUNDING = {"monthly": 12, "quarterly": 4, "half-yearly": 2, "annually": 1}
MAX_MONTHS = 600


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    principal = _num(payload.get("principal"), "principal", minimum=0,
                     maximum=1e12)
    if principal <= 0:
        raise ValueError("principal must be > 0")
    rate = _num(payload.get("annual_rate_pct"), "annual_rate_pct",
                minimum=0, maximum=100)
    months_raw = payload.get("tenure_months")
    try:
        months = int(months_raw)
    except (TypeError, ValueError):
        raise ValueError("tenure_months must be a whole number of months")
    if isinstance(months_raw, float) and months_raw != months:
        raise ValueError("tenure_months must be a whole number of months")
    if months < 1 or months > MAX_MONTHS:
        raise ValueError("tenure_months must be between 1 and %d" % MAX_MONTHS)
    itype = str(payload.get("interest_type", "compound")).strip().lower()
    if itype not in ("simple", "compound"):
        raise ValueError("interest_type must be 'simple' or 'compound'")
    comp = str(payload.get("compounding", "monthly")).strip().lower()
    if comp not in COMPOUNDING:
        raise ValueError("compounding must be one of %s"
                         % ", ".join(COMPOUNDING))
    return {"principal": principal, "annual_rate_pct": rate,
            "tenure_months": months, "interest_type": itype,
            "compounding": comp}


def _emi(principal, annual_rate_pct, months):
    if annual_rate_pct == 0:
        return round(principal / months, 2)
    r = annual_rate_pct / 100.0 / 12.0
    factor = (1 + r) ** months
    return round(principal * r * factor / (factor - 1), 2)


def build(inp):
    p = inp["principal"]
    rate = inp["annual_rate_pct"]
    n = inp["tenure_months"]
    years = n / 12.0
    r = rate / 100.0
    simple_interest = round(p * r * years, 2)
    m = COMPOUNDING[inp["compounding"]]
    compound_amount = round(p * (1 + r / m) ** (m * years), 2)
    compound_interest = round(compound_amount - p, 2)
    emi = _emi(p, rate, n)
    # Amortisation schedule (reducing balance, monthly).
    schedule = []
    balance = p
    r_m = r / 12.0
    total_interest_paid = 0.0
    for month in range(1, n + 1):
        interest = round(balance * r_m, 2)
        principal_part = round(emi - interest, 2)
        if month == n:  # final month clears rounding residue
            principal_part = round(balance, 2)
            interest = round(emi - principal_part, 2)
            if interest < 0:
                interest = 0.0
                principal_part = round(emi, 2)
        balance = round(balance - principal_part, 2)
        if balance < 0:
            balance = 0.0
        total_interest_paid = round(total_interest_paid + interest, 2)
        schedule.append({"month": month, "emi": emi, "interest": interest,
                         "principal": principal_part, "balance": balance})
    emi_total = round(emi * n, 2)
    emi_interest = round(emi_total - p, 2)
    primary_interest = simple_interest if inp["interest_type"] == "simple" else compound_interest
    primary_amount = round(p + primary_interest, 2)
    return {
        "title": "Interest on Rs %s at %s%% p.a. for %d months: Rs %s (%s)"
                 % (_inr(p), _fmt_rate(rate), n, _inr(primary_interest),
                    inp["interest_type"]),
        "inputs": {"principal": p, "annual_rate_pct": rate,
                   "tenure_months": n, "interest_type": inp["interest_type"],
                   "compounding": inp["compounding"]},
        "principal": round(p, 2),
        "simple_interest": simple_interest,
        "simple_amount": round(p + simple_interest, 2),
        "compound_amount": compound_amount,
        "compound_interest": compound_interest,
        "compounding": inp["compounding"],
        "primary_interest": primary_interest,
        "primary_amount": primary_amount,
        "emi": emi,
        "emi_total_payable": emi_total,
        "emi_total_interest": emi_interest,
        "schedule_total_interest": total_interest_paid,
        "schedule": schedule,
        "breakdown": [
            "Principal: Rs %s; rate: %s%% p.a.; tenure: %d months (%.2f years)"
            % (_inr(p), _fmt_rate(rate), n, years),
            "Simple interest = P x r x t = Rs %s; amount Rs %s"
            % (_inr(simple_interest), _inr(p + simple_interest)),
            "Compound interest (%s) = Rs %s; amount Rs %s"
            % (inp["compounding"], _inr(compound_interest), _inr(compound_amount)),
            "EMI (reducing balance) = Rs %s/month; total payable Rs %s; total interest Rs %s"
            % (_inr(emi), _inr(emi_total), _inr(emi_interest)),
            "EMI interest vs principal: total interest is %.1f%% of the principal"
            % ((emi_interest / p * 100) if p else 0),
        ],
        "footnotes": [
            "Simple vs compound differ only in whether interest itself earns interest; the EMI schedule always uses the reducing-balance method banks use.",
            "Fees, processing charges and the lender's day-count convention are NOT included — confirm the final figure with your lender.",
            "Rate is your input, not a market rate — no 'standard' rate is assumed anywhere.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def _fmt_rate(rate):
    return ("%g" % rate)


def export_text(result, fmt):
    lines = [("# " if fmt == "md" else "") + result["title"], ""]
    for b in result["breakdown"]:
        lines.append(("- " if fmt == "md" else "") + b)
    lines.append("")
    lines.append("Month | EMI | Interest | Principal | Balance")
    for s in result["schedule"]:
        lines.append("%d | %s | %s | %s | %s" % (
            s["month"], _inr(s["emi"]), _inr(s["interest"]),
            _inr(s["principal"]), _inr(s["balance"])))
    lines.append("")
    for f in result["footnotes"]:
        lines.append(("- " if fmt == "md" else "") + f)
    return "\n".join(lines) + "\n"
