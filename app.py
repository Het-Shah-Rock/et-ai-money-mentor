import streamlit as st
from models import UserProfile, RiskProfile, TaxProfile
from health_score import compute_health_score
from tax_engine import compare_tax
from mf_analytics import load_portfolio, compute_allocation, compute_overlap, compute_xirr_proxy
from advice_agent import generate_health_advice, generate_tax_advice, generate_mf_advice
import pandas as pd
import plotly.express as px
import os

def main():
    st.set_page_config(
        page_title="ET Money Mentor",
        page_icon="💸",
        layout="wide"
    )

    st.markdown("## ET Money Mentor – Hackathon Prototype")
    
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Overview", "Tax Wizard", "MF Portfolio X-Ray"])
    st.sidebar.markdown("---")
    st.sidebar.caption("Educational prototype for ET AI Hackathon. Not SEBI‑registered advice.")

    if page == "Overview":
        st.title("Money Health Score")
        st.write("Enter your details to get a comprehensive financial wellness score.")

        with st.form("health_score_form"):
            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("Age", min_value=18, max_value=100, value=30)
                city = st.selectbox("City Tier", ["Tier 1", "Tier 2", "Tier 3"])
                monthly_income = st.number_input("Monthly Income (₹)", min_value=0, value=100000, step=5000)
                monthly_expenses = st.number_input("Monthly Expenses (₹)", min_value=0, value=60000, step=5000)
                emergency_fund = st.number_input("Emergency Fund Savings (₹)", min_value=0, value=150000, step=10000)
                risk_profile = st.selectbox("Risk Profile", [RiskProfile.CONSERVATIVE.value, RiskProfile.MODERATE.value, RiskProfile.AGGRESSIVE.value])
                
            with col2:
                life_insurance = st.number_input("Life Insurance Cover (₹)", min_value=0, value=5000000, step=500000)
                health_insurance = st.number_input("Health Insurance Cover (₹)", min_value=0, value=500000, step=100000)
                equity_inv = st.number_input("Total Equity Investments (₹)", min_value=0, value=500000, step=50000)
                debt_inv = st.number_input("Total Debt Investments (₹)", min_value=0, value=200000, step=50000)
                loans = st.number_input("Outstanding Loans (₹)", min_value=0, value=500000, step=50000)
                
            submitted = st.form_submit_button("Calculate My Score")
            
        if submitted:
            user = UserProfile(
                age=age,
                city=city,
                monthly_income=monthly_income,
                monthly_expenses=monthly_expenses,
                emergency_fund_amount=emergency_fund,
                life_insurance_cover=life_insurance,
                health_insurance_cover=health_insurance,
                total_investments_equity=equity_inv,
                total_investments_debt=debt_inv,
                loans_outstanding=loans,
                risk_profile=RiskProfile(risk_profile)
            )
            scores = compute_health_score(user)
            
            st.markdown("### Your Financial Health Results")
            st.metric(label="Overall Score", value=f"{scores['overall']}/100")
            
            # Show sub-scores in columns
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Emergency Fund", f"{scores['emergency']}/100")
                st.metric("Debt Health", f"{scores['debt_health']}/100")
            with sc2:
                st.metric("Insurance", f"{scores['insurance']}/100")
                st.metric("Tax Efficiency", f"{scores['tax_efficiency']}/100")
            with sc3:
                st.metric("Diversification", f"{scores['diversification']}/100")
                st.metric("Retirement Readiness", f"{scores['retirement_readiness']}/100")
                
            st.divider()
            st.subheader("Mentor's View")
            with st.spinner("Analyzing your financial health..."):
                advice = generate_health_advice(scores)
                st.write(advice)

    elif page == "Tax Wizard":
        st.title("Tax Wizard")
        st.write("Compare Old vs New Tax Regimes and find your missing deductions.")
        
        with st.form("tax_form"):
            col1, col2 = st.columns(2)
            with col1:
                basic = st.number_input("Basic Salary (₹)", min_value=0, value=600000, step=50000)
                hra = st.number_input("HRA Received (₹)", min_value=0, value=250000, step=10000)
                rent = st.number_input("Annual Rent Paid (₹)", min_value=0, value=300000, step=10000)
                other = st.number_input("Other Allowances (₹)", min_value=0, value=150000, step=10000)
            with col2:
                epf = st.number_input("Employee PF (₹)", min_value=0, value=72000, step=5000)
                sec80c = st.number_input("Other 80C Investments (₹)", min_value=0, value=50000, step=5000)
                nps = st.number_input("NPS Under 80CCD(1B) (₹)", min_value=0, value=0, step=5000)
                sec80d = st.number_input("Health Insurance 80D (₹)", min_value=0, value=15000, step=5000)
                
            submitted_tax = st.form_submit_button("Compare Regimes")
            
        if submitted_tax:
            tax_profile = TaxProfile(
                basic_salary=basic,
                hra_received=hra,
                rent_paid=rent,
                other_allowances=other,
                employee_pf=epf,
                nps_self=nps,
                nps_employer=0,
                section_80c_investments=sec80c,
                section_80d_premium=sec80d
            )
            
            result = compare_tax(tax_profile)
            
            st.markdown("### Tax Comparison Results")
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Tax Under Old Regime", f"₹{result['old_tax']:,.0f}")
            with sc2:
                st.metric("Tax Under New Regime", f"₹{result['new_tax']:,.0f}")
            with sc3:
                st.metric("Better Option", result['better_option'], delta=f"₹{result['tax_saving_if_switch']:,.0f} savings")
                
            if result['unused_80c_capacity'] > 0:
                st.warning(f"You still have ₹{result['unused_80c_capacity']:,.0f} unused 80C limit. Consider investing in ELSS or PPF to lower old regime tax further.")
            else:
                st.success("You have fully utilized your 80C limit (₹1.5L)!")
                
            st.divider()
            st.subheader("Mentor's View")
            with st.spinner("Analyzing tax optimization paths..."):
                advice = generate_tax_advice(result)
                st.write(advice)

    elif page == "MF Portfolio X-Ray":
        st.title("MF Portfolio X-Ray")
        st.write("Analyze your mutual fund portfolio for true performance and hidden risks.")
        
        sample_file = "sample_data/mf_portfolio_sample1.csv"
        if os.path.exists(sample_file):
            if st.button("Load Sample Portfolio"):
                holdings = load_portfolio(sample_file)
                
                # Show dataframe
                df = pd.read_csv(sample_file)
                st.dataframe(df, use_container_width=True)
                
                # Analytics
                st.markdown("### Portfolio Metrics")
                xirr = compute_xirr_proxy(holdings)
                st.metric("Estimated XIRR", f"{xirr}%")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### Asset Allocation")
                    alloc = compute_allocation(holdings)
                    fig_alloc = px.pie(values=list(alloc.values()), names=list(alloc.keys()), hole=0.4)
                    st.plotly_chart(fig_alloc, use_container_width=True)
                    
                with col2:
                    st.markdown("#### Overlap & Concentration")
                    overlap = compute_overlap(holdings)
                    st.write("**AMC Distribution:**")
                    for amc, count in overlap['amc_distribution'].items():
                        st.write(f"- {amc}: {count} funds")
                    
                    if overlap['concentration_warning']:
                        st.warning("You have multiple funds from the same AMC. This might reduce true diversification.")
                    else:
                        st.success("AMC diversification looks good.")
                
                st.divider()
                st.subheader("Mentor's View")
                with st.spinner("Generating mutual fund insight..."):
                    advice = generate_mf_advice(xirr, alloc, overlap)
                    st.write(advice)
        else:
            st.error(f"Sample data file not found at {sample_file}")

if __name__ == "__main__":
    main()
