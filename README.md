# ET AI Money Mentor

**Problem Statement:**
95% of Indians don't have a financial plan. This app is an AI-powered personal finance mentor that lives inside ET, turning confused savers into confident investors.

## Features implemented
- **Money Health Score**: 6-dimensional financial wellness score covering emergency preparedness, insurance, diversification, debt health, tax efficiency, and retirement readiness.
- **Tax Wizard**: Compares Old vs New tax regimes and suggests better option based on user-provided deductions.
- **MF Portfolio X-Ray**: True XIRR proxy estimation, asset allocation overlap analysis, and AMC concentration checks.
- **Mentor's View**: Context-aware AI-generated guidance from OpenAI based on live user data metrics.

## Architecture & Stack
- **Frontend/UI**: Streamlit
- **Data Models**: Pydantic
- **Data processing**: pandas, numpy
- **LLM Engine**: OpenAI API (`gpt-3.5-turbo`)

## Setup instructions
1. Clone the repo: `git clone https://github.com/yourusername/et-ai-money-mentor.git`
2. Create virtual environment: `python -m venv venv`
3. Activate: 
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate.bat`
4. Install requirements: `pip install -r requirements.txt`
5. Duplicate or create `.env` and fill the variables:
   `OPENAI_API_KEY=your_key_here`
6. Run application: `streamlit run app.py`

*Note: This is an educational prototype and does not constitute SEBI-registered financial advice.*
