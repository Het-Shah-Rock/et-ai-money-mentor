from models import UserProfile

def compute_health_score(user: UserProfile) -> dict:
    """
    Computes a 6-dimensional Money Health Score.
    Returns a dictionary with sub-scores and an overall score.
    Scores are on a scale of 0 to 100.
    """
    
    # 1. Emergency Fund Health (0-100)
    # Rule of thumb: 6 months of expenses is ideal (100)
    if user.monthly_expenses > 0:
        months_saved = user.emergency_fund_amount / user.monthly_expenses
    else:
        months_saved = 6 if user.emergency_fund_amount > 0 else 0
        
    emergency_score = min(100, int((months_saved / 6.0) * 100))
    
    # 2. Insurance Coverage (0-100)
    # Life insurance target: 10x annual income is ideal (score 100)
    # Health insurance target: Base cover of 10L is ideal (score 100)
    annual_income = user.monthly_income * 12
    if annual_income > 0:
        life_ins_ratio = user.life_insurance_cover / (annual_income * 10)
    else:
        life_ins_ratio = 1.0 if user.life_insurance_cover > 0 else 0
        
    health_ins_ratio = user.health_insurance_cover / 1000000.0 # 10 Lakhs
    
    # Capping individual ratios at 1.0 so excess doesn't skew
    insurance_score = min(100, int(((min(1.0, life_ins_ratio) * 0.5) + (min(1.0, health_ins_ratio) * 0.5)) * 100))
    
    # 3. Investment Diversification (0-100)
    # Simple rule: Equity proportion should roughly align with (100 - age) rule
    total_investments = user.total_investments_equity + user.total_investments_debt
    if total_investments > 0:
        equity_ratio = user.total_investments_equity / total_investments
    else:
        # If no investments, we dock points but give a base score
        equity_ratio = 0.0
        
    target_equity_ratio = max(0, min(100, 100 - user.age)) / 100.0
    
    if total_investments == 0:
        diversification_score = 0
    else:
        diff = abs(equity_ratio - target_equity_ratio)
        diversification_score = max(0, min(100, int((1.0 - diff) * 100)))
    
    # 4. Debt Health (0-100)
    # Simplification: Look at total loans vs annual income. 
    # Ideal is 0 loans (100). If loans > 1x income, score becomes very low.
    if annual_income > 0:
        debt_to_income = user.loans_outstanding / annual_income
        debt_score = max(0, int((1.0 - min(1.0, debt_to_income)) * 100))
    else:
        debt_score = 0 if user.loans_outstanding > 0 else 100
        
    # 5. Tax Efficiency (0-100)
    # We will compute a more exact score later with Tax Wizard, but for now we look at basic proxy like 80C usage or just assign a high proxy if no data.
    tax_efficiency_score = 75 # Static proxy for now until Tax Wizard runs
    
    # 6. Retirement Readiness (0-100)
    # Heuristic: Savings rate vs age. If they have some investments and are young, it's ok.
    # We'll use a simple proxy score based on net worth / income
    if annual_income > 0:
        nw_to_income = (total_investments + user.emergency_fund_amount - user.loans_outstanding) / annual_income
        # Target multiplier increases with age (very rough)
        target_multiplier = max(0.1, (user.age - 25) * 0.5) 
        score_ratio = nw_to_income / target_multiplier if target_multiplier > 0 else 1.0
        retirement_score = min(100, max(0, int(score_ratio * 100)))
    else:
        retirement_score = 50
    
    # Overall Score
    overall_score = int(
        (emergency_score + insurance_score + diversification_score +
         debt_score + tax_efficiency_score + retirement_score) / 6
    )
    
    return {
        "overall": overall_score,
        "emergency": emergency_score,
        "insurance": insurance_score,
        "diversification": diversification_score,
        "debt_health": debt_score,
        "tax_efficiency": tax_efficiency_score,
        "retirement_readiness": retirement_score
    }
