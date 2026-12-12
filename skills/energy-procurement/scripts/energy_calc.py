#!/usr/bin/env python3
"""Energy procurement arithmetic: load factor, demand-charge exposure,
total delivered cost comparison, PPA NPV and break-even escalation.
All money in the caller's currency; energy in kWh/MWh as labelled."""
import argparse, json, math, sys

def load_factor(avg_kw: float, peak_kw: float) -> float:
    if peak_kw <= 0:
        raise ValueError("peak_kw must be positive")
    return avg_kw / peak_kw

def annual_energy_mwh(avg_kw: float, hours: float = 8760) -> float:
    return avg_kw * hours / 1000.0

def demand_cost(peak_kw: float, rate_per_kw_month: float, ratchet_pct: float = 0.0,
                prior_peak_kw: float = 0.0) -> dict:
    billed = max(peak_kw, ratchet_pct / 100.0 * prior_peak_kw)
    return {"billed_kw": billed, "monthly": billed * rate_per_kw_month,
            "annual": billed * rate_per_kw_month * 12}

def delivered_cost(energy_mwh: float, energy_rate: float, peak_kw: float,
                   demand_rate: float, fixed_monthly: float = 0.0,
                   fees_pct: float = 0.0) -> dict:
    energy = energy_mwh * 1000 * energy_rate
    demand = peak_kw * demand_rate * 12
    fixed = fixed_monthly * 12
    subtotal = energy + demand + fixed
    total = subtotal * (1 + fees_pct / 100.0)
    return {"energy": energy, "demand": demand, "fixed": fixed,
            "total": total, "effective_per_kwh": total / (energy_mwh * 1000) if energy_mwh else None}

def npv(cashflows: list[float], discount_pct: float) -> float:
    r = discount_pct / 100.0
    return sum(cf / (1 + r) ** i for i, cf in enumerate(cashflows))

def ppa_compare(years: int, annual_mwh: float, ppa_rate: float, ppa_escalation_pct: float,
                grid_rate: float, grid_escalation_pct: float, discount_pct: float,
                degradation_pct: float = 0.5) -> dict:
    ppa, grid = [], []
    for y in range(years):
        vol = annual_mwh * (1 - degradation_pct / 100.0) ** y
        ppa.append(vol * 1000 * ppa_rate * (1 + ppa_escalation_pct / 100.0) ** y)
        grid.append(vol * 1000 * grid_rate * (1 + grid_escalation_pct / 100.0) ** y)
    return {"ppa_npv_cost": npv(ppa, discount_pct), "grid_npv_cost": npv(grid, discount_pct),
            "saving_npv": npv(grid, discount_pct) - npv(ppa, discount_pct),
            "year1_ppa": ppa[0], "year1_grid": grid[0]}

def breakeven_grid_escalation(years, annual_mwh, ppa_rate, ppa_esc, grid_rate, discount) -> float:
    lo, hi = -5.0, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        saving = ppa_compare(years, annual_mwh, ppa_rate, ppa_esc, grid_rate, mid, discount)["saving_npv"]
        if saving > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2

def mitigation_roi(peak_reduction_kw: float, demand_rate: float, capex: float,
                   annual_opex: float = 0.0, years: int = 10, discount_pct: float = 7.0) -> dict:
    annual_saving = peak_reduction_kw * demand_rate * 12 - annual_opex
    flows = [-capex] + [annual_saving] * years
    payback = capex / annual_saving if annual_saving > 0 else math.inf
    return {"annual_saving": annual_saving, "simple_payback_years": payback,
            "npv": npv(flows, discount_pct)}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("profile"); p.add_argument("--avg-kw", type=float, required=True); p.add_argument("--peak-kw", type=float, required=True)
    p = sub.add_parser("delivered"); p.add_argument("--mwh", type=float, required=True)
    p.add_argument("--energy-rate", type=float, required=True); p.add_argument("--peak-kw", type=float, required=True)
    p.add_argument("--demand-rate", type=float, required=True); p.add_argument("--fixed-monthly", type=float, default=0)
    p.add_argument("--fees-pct", type=float, default=0)
    p = sub.add_parser("ppa"); p.add_argument("--years", type=int, default=15)
    p.add_argument("--mwh", type=float, required=True); p.add_argument("--ppa-rate", type=float, required=True)
    p.add_argument("--ppa-esc", type=float, default=2.0); p.add_argument("--grid-rate", type=float, required=True)
    p.add_argument("--grid-esc", type=float, default=3.0); p.add_argument("--discount", type=float, default=7.0)
    p = sub.add_parser("mitigation"); p.add_argument("--kw", type=float, required=True)
    p.add_argument("--demand-rate", type=float, required=True); p.add_argument("--capex", type=float, required=True)
    p.add_argument("--opex", type=float, default=0)
    args = ap.parse_args()
    if args.cmd == "profile":
        out = {"load_factor": load_factor(args.avg_kw, args.peak_kw),
               "annual_mwh": annual_energy_mwh(args.avg_kw)}
    elif args.cmd == "delivered":
        out = delivered_cost(args.mwh, args.energy_rate, args.peak_kw, args.demand_rate, args.fixed_monthly, args.fees_pct)
    elif args.cmd == "ppa":
        out = ppa_compare(args.years, args.mwh, args.ppa_rate, args.ppa_esc, args.grid_rate, args.grid_esc, args.discount)
        out["breakeven_grid_escalation_pct"] = breakeven_grid_escalation(
            args.years, args.mwh, args.ppa_rate, args.ppa_esc, args.grid_rate, args.discount)
    else:
        out = mitigation_roi(args.kw, args.demand_rate, args.capex, args.opex)
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
