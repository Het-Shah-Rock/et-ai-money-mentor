from models import TaxProfile

def compute_tax_old_regime(profile: TaxProfile) -> dict:
    gross = (profile.basic_salary + profile.hra_received + profile.other_allowances)
    
    # Simple HRA exemption proxy (min of HRA received, rent - 10% basic, 50% basic)
    hra_exemption = min(
        profile.hra_received,
        max(0, profile.rent_paid - 0.1 * profile.basic_salary),
        0.5 * profile.basic_salary # assuming metro
    )
    
    # 80C limit is 1.5L
    sec_80c = min(150000, profile.employee_pf + profile.section_80c_investments)
    
    # 80CCD(1B) limit is 50k
    nps_exemption = min(50000, profile.nps_self)
    
    # 80D limit is 25k (ignoring senior citizens limit of 50k for simplicity)
    sec_80d = min(25000, profile.section_80d_premium)
    
    # Standard deduction
    standard_deduction = 50000
    
    taxable_income = gross - hra_exemption - sec_80c - nps_exemption - sec_80d - standard_deduction
    taxable_income = max(0, taxable_income)
    
    # Slabs for Old Regime (simplified without surcharge/cess)
    tax = 0
    t = taxable_income
    if t > 1000000:
        tax += (t - 1000000) * 0.3
        t = 1000000
    if t > 500000:
        tax += (t - 500000) * 0.2
        t = 500000
    if t > 250000:
        tax += (t - 250000) * 0.05
    
    # Section 87A Rebate: if taxable income <= 5L, tax is zero
    if taxable_income <= 500000:
        tax = 0
        
    return {
        "gross_income": gross,
        "taxable_income": taxable_income,
        "tax": tax
    }

def compute_tax_new_regime(profile: TaxProfile) -> dict:
    gross = (profile.basic_salary + profile.hra_received + profile.other_allowances)
    
    # Standard deduction of 50000 is allowed in new regime starting FY 23-24
    standard_deduction = 50000
    taxable_income = max(0, gross - standard_deduction)
    
    # Section 87A Rebate up to 7L
    if taxable_income <= 700000:
        return {"gross_income": gross, "taxable_income": taxable_income, "tax": 0}
        
    # Slabs for New Regime (FY 23-24)
    tax = 0
    t = taxable_income
    
    if t > 1500000:
        tax += (t - 1500000) * 0.3
        t = 1500000
    if t > 1200000:
        tax += (t - 1200000) * 0.2
        t = 1200000
    if t > 900000:
        tax += (t - 900000) * 0.15
        t = 900000
    if t > 600000:
        tax += (t - 600000) * 0.1
        t = 600000
    if t > 300000:
        tax += (t - 300000) * 0.05
        
    return {
        "gross_income": gross,
        "taxable_income": taxable_income,
        "tax": tax
    }

def compare_tax(profile: TaxProfile) -> dict:
    old = compute_tax_old_regime(profile)
    new = compute_tax_new_regime(profile)
    
    better = "Old Regime" if old["tax"] <= new["tax"] else "New Regime"
    savings = abs(old["tax"] - new["tax"])
    
    # Simple unused 80C calculation
    used_80c = profile.employee_pf + profile.section_80c_investments
    unused_80c = max(0, 150000 - used_80c)
    
    return {
        "old_tax": old["tax"],
        "new_tax": new["tax"],
        "better_option": better,
        "tax_saving_if_switch": savings,
        "unused_80c_capacity": unused_80c,
        "old_taxable": old["taxable_income"],
        "new_taxable": new["taxable_income"]
    }
