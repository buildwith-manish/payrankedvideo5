#!/usr/bin/env python3
"""Build data/state_tax_gap.json from data/state_tax_inputs.json (tax year 2025).

Model: married filing jointly, two dependent children, all income is wages.
income_needed = 2 x yearly (rent + daycare), rounded to $100 (same as video 4).
With tax, the needed gross G solves G - tax(G) = income_needed.
Includes standard deductions and personal/dependent exemptions (CA and AZ give
these as credits). Excludes all other credits, payroll deductions such as CA SDI,
federal tax, sales and property tax.
Each city assumes the household lives in the core city/state, not the wider metro.

Usage: build_state_tax_gap.py [--check]
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INF = float('inf')

def brackets(income, table):
    tax, low = 0.0, 0.0
    for top, rate in table:
        tax += max(0.0, min(income, top) - low) * rate
        low = top
    return tax

def washington(g):
    return brackets(g - 30000, [(10000, .04), (40000, .06), (60000, .065), (250000, .085),
                                (500000, .0925), (1000000, .0975), (INF, .1075)]), 0

def new_york(g):
    ti = max(0, g - 16050 - 2 * 1000)
    state = brackets(ti, [(17150, .04), (23600, .045), (27900, .0525), (161550, .055), (323200, .06)])
    # NY benefit recapture: phases out the lower brackets between $107,650 and $157,650 of AGI
    if g > 107650 and 27900 < ti <= 161550:
        state += min(1, (g - 107650) / 50000) * (ti * .055 - state)
    city = brackets(ti, [(21600, .03078), (45000, .03762), (90000, .03819), (INF, .03876)])
    return state, city

def los_angeles(g):
    tax = brackets(g - 11412, [(22158, .01), (52528, .02), (82904, .04), (115084, .06),
                               (145448, .08), (742958, .093)])
    return max(0, tax - 2 * 153 - 2 * 475), 0

def phoenix(g):      return max(0, max(0, g - 31500) * .025 - 2 * 100), 0
def chicago(g):      return max(0, g - 4 * 2850) * .0495, 0
def philadelphia(g): return g * .0307, g * .03745   # city: 3.75% Jan-Jun, 3.74% Jul-Dec
def atlanta(g):      return max(0, g - 24000 - 2 * 4000) * .0519, 0
def none(g):         return 0, 0

TAX = {'Washington': washington, 'New York': new_york, 'Los Angeles': los_angeles,
       'Phoenix': phoenix, 'Chicago': chicago, 'Philadelphia': philadelphia,
       'Atlanta': atlanta, 'Miami': none, 'Houston': none, 'Dallas': none}

def build():
    out = []
    for r in json.loads((ROOT / 'data/state_tax_inputs.json').read_text()):
        need = int(round(24 * (r['rent_monthly'] + r['daycare_monthly']), -2))
        f, gross = TAX[r['city']], need
        for _ in range(100):
            gross = need + sum(f(gross))
        state, local = (round(x) for x in f(gross))
        wage = r['median_wage_2025']
        out.append({'city': r['city'], 'income_needed_50pct': need, 'median_wage_2025': wage,
                    'state_tax_annual': state, 'local_tax_annual': local,
                    'total_state_local_tax_annual': state + local,
                    'income_needed_50pct_with_state_tax': need + state + local,
                    'gap_no_state_tax': need - wage, 'gap_with_state_tax': need + state + local - wage,
                    'gap_increase_from_state_tax': state + local})
    for key, rank in (('gap_with_state_tax', 'rank_gap_with_state_tax'), ('gap_no_state_tax', 'rank_gap_no_state_tax')):
        for i, row in enumerate(sorted(out, key=lambda x: -x[key]), 1):
            row[rank] = i
    return sorted(out, key=lambda x: x['rank_gap_with_state_tax'])

def rows(data):
    """Kit row format for the countdown scenes: largest gap first."""
    return {'rows': [{'id': r['city'].lower().replace(' ', '-'), 'label': r['city'],
                      'value': r['gap_with_state_tax'],
                      'detail': f"Needs ${r['income_needed_50pct_with_state_tax']:,} · Typical salary ${r['median_wage_2025']:,} · "
                                f"State + local tax ${r['total_state_local_tax_annual']:,}"} for r in data]}

if __name__ == '__main__':
    data = build()
    files = {'data/state_tax_gap.json': data, 'data/state_tax_rows.json': rows(data)}
    for name, obj in files.items():
        path, text = ROOT / name, json.dumps(obj, indent=2, ensure_ascii=False) + '\n'
        if '--check' not in sys.argv:
            path.write_text(text)
        elif path.read_text() != text:
            sys.exit(f'{name} is out of date')
