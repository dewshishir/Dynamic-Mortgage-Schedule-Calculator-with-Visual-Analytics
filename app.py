import streamlit as st
import pandas as pd
import math

# Set page configuration
st.set_page_config(page_title="Mortgage Calculator", layout="wide")

# Title and description
st.title("🏠 Dynamic Mortgage Schedule Calculator with Visual Analytics")
st.markdown("""
This app calculates your monthly mortgage payments based on your loan details and provides a year-wise breakdown of interest and principal with interactive visualizations.
""")

# Input section
st.sidebar.header("Enter Loan Details")
home_value = st.sidebar.number_input("🏡 Home Value ($)", min_value=0, value=500000, step=10000)
deposit = st.sidebar.number_input("💰 Deposit ($)", min_value=0, value=100000, step=5000)
interest_rate = st.sidebar.number_input("📈 Interest Rate (%)", min_value=0.0, value=5.5, step=0.1)
loan_term = st.sidebar.number_input("📅 Loan Term (Years)", min_value=1, value=30, step=1)

# Main content
if deposit > home_value:
    st.error("🚫 Deposit cannot be greater than home value.")
else:
    loan_amount = home_value - deposit
    monthly_interest_rate = (interest_rate / 100) / 12
    number_of_payments = loan_term * 12

    if interest_rate == 0:
        monthly_payment = loan_amount / number_of_payments
    else:
        monthly_payment = (
            loan_amount
            * (monthly_interest_rate * (1 + monthly_interest_rate) ** number_of_payments)
            / ((1 + monthly_interest_rate) ** number_of_payments - 1)
        )

    total_payments = monthly_payment * number_of_payments
    total_interest = total_payments - loan_amount

    # Display key metrics
    st.subheader("📊 Mortgage Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Monthly Payment", f"${monthly_payment:,.2f}")
    col2.metric("Total Repayment", f"${total_payments:,.0f}")
    col3.metric("Total Interest", f"${total_interest:,.0f}")

    # Build amortization schedule
    schedule = []
    remaining_balance = loan_amount

    for month in range(1, number_of_payments + 1):
        interest_payment = remaining_balance * monthly_interest_rate
        principal_payment = monthly_payment - interest_payment
        remaining_balance -= principal_payment
        remaining_balance = max(0, remaining_balance)
        year = math.ceil(month / 12)
        schedule.append(
            [month, monthly_payment, principal_payment, interest_payment, remaining_balance, year]
        )

    df = pd.DataFrame(
        schedule,
        columns=["Month", "Payment", "Principal", "Interest", "Remaining Balance", "Year"],
    )

    # Payment schedule and visualizations
    st.subheader("📅 Amortization Schedule")
    st.dataframe(df.style.format({
        "Payment": "${:,.2f}",
        "Principal": "${:,.2f}",
        "Interest": "${:,.2f}",
        "Remaining Balance": "${:,.2f}"
    }), use_container_width=True)

    # Line chart of remaining balance over years
    st.subheader("📉 Loan Balance Over Time")
    payments_df = df[["Year", "Remaining Balance"]].groupby("Year").min()
    st.line_chart(payments_df)

    # Bar chart comparing yearly principal vs interest
    st.subheader("📊 Yearly Principal vs Interest Paid")
    yearly_summary = df.groupby("Year").agg({"Principal": "sum", "Interest": "sum"})
    st.bar_chart(yearly_summary)
