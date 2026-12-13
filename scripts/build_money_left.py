#!/usr/bin/env python3
"""The video 5 ranking: what two typical salaries really buy (tax year 2025).

left = gross - federal income tax - payroll tax - state/local tax - health premium - rent - daycare
buys = left / local price level of goods and services other than rent (BEA 2024, US = 100)

Family: married, two earners at the metro median wage, an infant and a four-year-old.
Usage: build_money_left.py [--check]
"""
import json, sys
from pathlib import Path
from build_state_tax_gap import TAX, brackets, philadelphia, INF

ROOT = Path(__file__).resolve().parent.parent
# KFF State Health Facts 2025 (MEPS-IC): average employee contribution, family coverage
PREMIUM = {'Washington': 8028, 'New York': 7075, 'Los Angeles': 7847, 'Phoenix': 8493, 'Chicago': 7838,
           'Philadelphia': 6720, 'Atlanta': 7224, 'Miami': 7976, 'Houston': 7913, 'Dallas': 7913}

def federal(wages):
    """2025 joint: $31,500 deduction, $2,200 per child, 20% care credit on $6,000."""
    tax = brackets(wages - 31500, [(23850, .10), (96950, .12), (206700, .22), (INF, .24)])
    return max(0, tax - 2 * 2200 - 1200)

def build():
    prices = json.loads((ROOT / 'data/price_levels.json').read_text())
    out = []
    for r in json.loads((ROOT / 'data/state_tax_inputs.json').read_text()):
        c = r['city']
        gross, premium = 2 * r['median_wage_2025'], PREMIUM[c]
        taxable = gross - premium                      # premiums are paid pre-tax
        fed, fica = federal(taxable), taxable * .0765
        state, local = TAX[c](taxable)
        if c == 'Philadelphia':                        # city wage tax applies to gross pay
            local = philadelphia(gross)[1]
        fed, fica, state_local = round(fed), round(fica), round(state + local)
        rent, care = round(12 * r['rent_monthly']), round(12 * r['daycare_monthly'])
        left = round((gross - fed - fica - state_local - premium - rent - care) / 12)
        index = round((prices[c]['goods'] + prices[c]['otherServices']) / 2, 1)
        out.append({'city': c, 'household_gross': gross, 'federal_tax': fed, 'payroll_tax': fica,
                    'state_local_tax': state_local, 'health_premium': premium,
                    'rent_monthly': r['rent_monthly'], 'daycare_monthly': r['daycare_monthly'],
                    'left_monthly': left, 'price_index': index, 'buys_monthly': round(left / index * 100)})
    for key, rank in (('left_monthly', 'rank_left'), ('buys_monthly', 'rank_buys')):
        for i, row in enumerate(sorted(out, key=lambda x: x[key]), 1):
            row[rank] = i
    return sorted(out, key=lambda x: x['rank_buys'])

def rows(data):
    return {'rows': [{'id': r['city'].lower().replace(' ', '-'), 'label': r['city'], 'value': r['buys_monthly'],
                      'detail': f"Left ${r['left_monthly']:,} a month · Price level {r['price_index']}"} for r in data]}

if __name__ == '__main__':
    data = build()
    for name, obj in {'data/money_left_all.json': data, 'data/money_left_rows.json': rows(data)}.items():
        path, text = ROOT / name, json.dumps(obj, indent=2, ensure_ascii=False) + '\n'
        if '--check' not in sys.argv:
            path.write_text(text)
        elif path.read_text() != text:
            sys.exit(f'{name} is out of date')
