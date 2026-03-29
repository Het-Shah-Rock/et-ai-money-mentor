import os
import json
import requests
from dotenv import load_dotenv

AVAILABLE_MODEL = None

def get_model_name(api_key: str) -> str:
    global AVAILABLE_MODEL
    if AVAILABLE_MODEL:
        return AVAILABLE_MODEL
    try:
        resp = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}")
        if resp.status_code == 200:
            models = resp.json().get("models", [])
            for m in models:
                name = m.get("name", "")
                methods = m.get("supportedGenerationMethods", [])
                if "gemini-1.5-flash" in name and "generateContent" in methods:
                    AVAILABLE_MODEL = name
                    return name
            for m in models:
                name = m.get("name", "")
                if "gemini" in name and "generateContent" in m.get("supportedGenerationMethods", []):
                    AVAILABLE_MODEL = name
                    return name
    except Exception:
        pass
    AVAILABLE_MODEL = "models/gemini-1.5-flash"
    return AVAILABLE_MODEL

def call_gemini(system_prompt: str, user_prompt: str) -> str:
    """
    Helper to call Google Gemini API using requests.
    """
    # Force reload of .env on every call so user doesn't need to restart Streamlit
    load_dotenv(override=True)
    
    # Check multiple possible variable names
    api_key = os.getenv("myapi") or os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY")
    
    if not api_key or api_key == "dummy_key":
        return "⚠️ You're almost there! Please ensure your Gemini API key is saved in the `.env` file."
        
    model_id = get_model_name(api_key)
    url = f"https://generativelanguage.googleapis.com/v1beta/{model_id}:generateContent?key={api_key}"
    headers = {
        "Content-Type": "application/json"
    }
    
    # We combine the system prompt and user prompt for the request
    combined_prompt = f"System Instructions:\n{system_prompt}\n\nUser Request:\n{user_prompt}"
    
    payload = {
        "contents": [{
            "parts": [{"text": combined_prompt}]
        }],
        "generationConfig": {
            "temperature": 0.3
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        # Provide some basic error info if it fails
        err_msg = str(e)
        if 'response' in locals() and hasattr(response, 'text'):
            err_msg += f" | {response.text}"
        return f"Error contacting Gemini AI Mentor: {err_msg}"

def generate_health_advice(scores: dict) -> str:
    system_prompt = "You are ET Money Mentor, an AI advisor for Indian salaried folk. Give short, direct, numeric-driven advice."
    user_prompt = f"""
    The user has an overall Money Health Score of {scores['overall']}/100.
    Sub-scores:
    - Emergency Fund: {scores['emergency']}
    - Insurance: {scores['insurance']}
    - Diversification: {scores['diversification']}
    - Debt Health: {scores['debt_health']}
    - Tax Efficiency: {scores['tax_efficiency']}
    - Retirement Readiness: {scores['retirement_readiness']}
    
    Please provide exactly 3 critical summary bulleted actions to improve their financial health based on these scores. Use India-specific context (e.g. PPF, ELSS, Term Insurance).
    """
    return call_gemini(system_prompt, user_prompt)

def generate_tax_advice(tax_result: dict) -> str:
    system_prompt = "You are ET Money Mentor, a tax optimization expert. Keep it crisp, localized to the Indian Income Tax context."
    user_prompt = f"""
    The user is comparing tax regimes.
    - Old Regime Tax: ₹{tax_result['old_tax']:,.0f}
    - New Regime Tax: ₹{tax_result['new_tax']:,.0f}
    - System suggests: {tax_result['better_option']}
    - Unused 80C capacity: ₹{tax_result['unused_80c_capacity']:,.0f}
    
    Write a brief 1-2 paragraph summary recommending their ideal setup and suggesting investments to max out Section 80C/80D if they chose Old Regime.
    """
    return call_gemini(system_prompt, user_prompt)
    
def generate_mf_advice(xirr: float, allocation: dict, overlap: dict) -> str:
    system_prompt = "You are ET Money Mentor, a precise Mutual Fund portfolio analyst."
    user_prompt = f"""
    User Portfolio metrics:
    - Estimated XIRR Proxy: {xirr}%
    - Category Allocation: {json.dumps(allocation)}
    - AMC Concentration Warning: {overlap['concentration_warning']}
    
    Give a 3-point diagnostic of this portfolio. Mention if returns are healthy, if allocation is broadly sensible, and gently warn about any AMC concentration risk if present.
    """
    return call_gemini(system_prompt, user_prompt)
