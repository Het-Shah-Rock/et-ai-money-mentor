import pandas as pd
from models import MFHolding
from typing import List

def load_portfolio(file_path: str) -> List[MFHolding]:
    df = pd.read_csv(file_path)
    holdings = []
    for _, row in df.iterrows():
        holdings.append(MFHolding(
            scheme_name=row['scheme_name'],
            category=row['category'],
            amc=row['amc'],
            invested_amount=float(row['invested_amount']),
            current_value=float(row['current_value']),
            units=0.0,
            start_date=row['start_date']
        ))
    return holdings

def compute_allocation(holdings: List[MFHolding]) -> dict:
    allocation = {}
    total_val = 0
    for h in holdings:
        cat = h.category
        val = h.current_value
        allocation[cat] = allocation.get(cat, 0) + val
        total_val += val
        
    for cat in allocation:
        allocation[cat] = round((allocation[cat] / total_val) * 100, 2)
        
    return allocation

def compute_overlap(holdings: List[MFHolding]) -> dict:
    amc_count = {}
    for h in holdings:
        amc = h.amc
        amc_count[amc] = amc_count.get(amc, 0) + 1
        
    concentrated_amcs = {amc: count for amc, count in amc_count.items() if count > 1}
    
    return {
        "amc_distribution": amc_count,
        "concentration_warning": len(concentrated_amcs) > 0,
        "concentrated_amcs": concentrated_amcs
    }

def compute_xirr_proxy(holdings: List[MFHolding]) -> float:
    # A rapid approximation since exact cashflow dates mock isn't sufficient for real XIRR
    total_inv = sum(h.invested_amount for h in holdings)
    total_val = sum(h.current_value for h in holdings)
    
    if total_inv == 0:
        return 0.0
        
    abs_return = (total_val - total_inv) / total_inv
    annualized = ((1 + abs_return) ** (1/3)) - 1 # Assuming ~3 year avg holding
    return round(annualized * 100, 2)
