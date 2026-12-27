import os
import random
import streamlit as st
from decimal import Decimal
from engine.calculator import ProrationCalculator

st.set_page_config(page_title="Find the mistake", layout="centered")

st.title("Find the mistake behind the mistake")
st.caption("A practice task: work out the final payment when a customer ends a contract early.")

if "scenario" not in st.session_state:
    acv = float(random.randint(25, 85) * 1000)
    days_elapsed = random.randint(45, 110)
    discount = float(random.randint(2, 6) * 1000)
    
    st.session_state.scenario = {
        "acv": acv,
        "days_elapsed": days_elapsed,
        "discount": discount,
        "company": random.choice(["Acme Cloud Corp", "Apex Logistics", "Northfield Finance", "Starlight Media"])
    }
    st.session_state.audit_result = None

sc = st.session_state.scenario
calc = ProrationCalculator(acv=sc["acv"], days_elapsed=sc["days_elapsed"], discount=sc["discount"])

@st.cache_data(show_spinner="Preparing your task...")
def get_scenario_ticket(company, acv, days_elapsed, discount):
    # Standard clean enterprise fallback ticket
    fallback_ticket = f"""
**From:** Billing Escalations &lt;escalations@{company.lower().replace(' ', '')}.com&gt;  
**Subject:** Mid-Term Contract Cancellation & Settlement Request  

Hi Operations Team,  
**{company}** has requested immediate termination of contract **#CNT-88219** after **{days_elapsed} days** of service.  

* **Annual Contract Value (excl. VAT):** ${acv:,.2f}  
* **Contract Term:** 365 Days  
* **Signing Incentive:** ${discount:,.2f} onboarding credit (Subject to full 180-day retention clause)  
* **Early Termination Fee:** 20% on gross unearned balance  
* **Tax Jurisdiction:** 15% Standard VAT  

Please compute the exact final net payout due to the customer per standard operating procedures.
"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return fallback_ticket

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        prompt = f"""
Generate an internal corporate escalation ticket from a Customer Success Manager about a mid-term contract cancellation.
Use these EXACT values:
- Company Name: {company}
- Contract Length: 365 days
- Days Active: {days_elapsed} days
- Annual Contract Value: ${acv:,.2f}
- Early Termination Penalty: 20%
- Onboarding Credit: ${discount:,.2f} (clawed back in full if cancelled before 180 days)
- Tax: 15% VAT

Keep it professional, urgent, and concise. Do NOT do any math calculations. Format as markdown.
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception:
        # If the AI service fails, use the standard task
        return fallback_ticket

st.markdown("### Your task")
ticket_text = get_scenario_ticket(sc["company"], sc["acv"], sc["days_elapsed"], sc["discount"])
st.info(ticket_text)

st.markdown("---")
st.subheader("Your answer")
st.write("Work out the final payment due to the customer, including VAT. Round each step to the cent.")

user_payout = st.number_input(
    "Final payment ($)",
    min_value=0.0,
    max_value=200000.0,
    step=0.01,
    format="%.2f"
)

col1, col2 = st.columns([1, 2])

with col1:
    if st.button("Check my answer", type="primary"):
        st.session_state.audit_result = calc.audit(user_payout)

with col2:
    if st.button("New task"):
        st.session_state.clear()
        st.rerun()

if st.session_state.audit_result:
    res = st.session_state.audit_result
    st.markdown("---")
    st.subheader("Result")

    if res["verdict"] == "PASS":
        st.success("Correct. You used every rule in the right order.")
    else:
        st.error(f"Not right yet. Your answer is ${abs(res['variance']):,.2f} too {'high' if res['variance'] > 0 else 'low'}.")
        
        if res["error_code"] == "ERR_ML_01":
            st.warning("**You missed the signing credit.**  \nThe customer left before day 180, so the credit must be taken back.")
        elif res["error_code"] == "ERR_ML_02":
            st.warning("**Your steps are in the wrong order.**  \nWork out the 20% fee on the full unused amount first, then take off the credit.")
        elif res["error_code"] == "ERR_ML_03":
            st.warning("**You taxed the wrong amount.**  \nAdd VAT only to what is left at the end.")
        else:
            st.warning("**This doesn't match a common mistake.**  \nCheck the unused days first: 365 minus the days used.")
