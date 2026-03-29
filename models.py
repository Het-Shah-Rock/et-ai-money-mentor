from pydantic import BaseModel
from enum import Enum
from typing import Optional

class RiskProfile(str, Enum):
    CONSERVATIVE = "Conservative"
    MODERATE = "Moderate"
    AGGRESSIVE = "Aggressive"

class UserProfile(BaseModel):
    age: int
    city: str
    monthly_income: float
    monthly_expenses: float
    emergency_fund_amount: float
    life_insurance_cover: float
    health_insurance_cover: float
    total_investments_equity: float
    total_investments_debt: float
    loans_outstanding: float
    risk_profile: RiskProfile

class TaxProfile(BaseModel):
    basic_salary: float
    hra_received: float
    rent_paid: float
    other_allowances: float
    employee_pf: float
    nps_self: float
    nps_employer: float
    section_80c_investments: float
    section_80d_premium: float

class MFHolding(BaseModel):
    scheme_name: str
    category: str
    amc: str
    current_value: float
    invested_amount: float
    units: float
    start_date: str
