# streamlit_app.py
import streamlit as st
import pandas as pd
from fx_model import FXParams, CashflowParams, HedgeParams, run_simulation
import altair as alt

THEME_COLORS = {
    "primary": "#ee160aa9",
    "background": "#2b2b30ff",
    "secondary_background": "#848484ff",
    "text": "#e5e7eb"
}


st.set_page_config(page_title="FX Monte Carlo", layout="centered", initial_sidebar_state="auto", page_icon="💱")

st.title("FX Monte Carlo Simulator")


with st.expander("About this model", expanded=False):
    st.write(
        """
        -Geometric Brownian Motion Model:

Quant Start:

Simply, time-evolution of asset price is given by this stochastic differential equation:

dS(t)=S(t)dt + S(t)dB(T)
 = drift (Expected long-term direction or trend of an asset’s price)
 = volatility (Magnitude of price fluctuations)

This is the solution for the stochastic differential equation, and what I’ve coded in the program. 
S(t) = S(0) exp((-122)t+B(t))

        """
    )

# ------- Inputs -------
col1, col2 = st.columns(2, gap="large")

st.subheader("Distribution of USD outcomes")


with col1:
    st.subheader("Revenues & EUR leg")
    rev_eur = st.number_input("Annual revenue (EUR)", min_value=0.0, value=250000.0, step=1000.0)
    spot_eur = st.number_input("EURUSD spot", min_value=0.0001, value=1.10, step=0.0001, format="%.4f")
    vol_eur = st.number_input("EUR vol (annual)", min_value=0.0, max_value=1.0, value=0.15, step=0.01, format="%.2f")
    mu_eur = st.number_input("EUR drift (annual)", min_value=-1.0, max_value=1.0, value=0.00, step=0.01, format="%.2f")
    hedge_eur = st.slider("Hedge ratio EUR", 0.0, 1.0, 0.0, 0.1)

with col2:
    st.subheader("INR leg")
    rev_inr = st.number_input("Annual revenue (INR)", min_value=0.0, value=20000000.0, step=100000.0, format="%.0f")
    spot_inr = st.number_input("INRUSD spot", min_value=0.000001, value=0.012, step=0.0001, format="%.4f")
    vol_inr = st.number_input("INR vol (annual)", min_value=0.0, max_value=1.0, value=0.12, step=0.01, format="%.2f")
    mu_inr = st.number_input("INR drift (annual)", min_value=-1.0, max_value=1.0, value=0.00, step=0.01, format="%.2f")
    hedge_inr = st.slider("Hedge ratio INR", 0.0, 1.0, 0.0, 0.1)

st.subheader("Correlation, horizon, and seasonality")
rho = st.slider("Correlation (EUR↔INR, ρ)", -0.9, 0.9, 0.2, 0.1)
months = st.select_slider("Months", options=[6, 12, 18, 24], value=12)
sims = st.select_slider("Simulations", options=[1000, 2000, 5000, 10000], value=5000)
seasonality = st.selectbox("Seasonality", options=["even", "front", "back"], index=0)

st.subheader("Rates (for forwards)")
rcol1, rcol2, rcol3 = st.columns(3)
with rcol1:
    usd_rate = st.number_input("USD rate (annual)", min_value=0.0, max_value=1.0, value=0.04, step=0.005, format="%.3f")
with rcol2:
    eur_rate = st.number_input("EUR rate (annual)", min_value=0.0, max_value=1.0, value=0.02, step=0.005, format="%.3f")
with rcol3:
    inr_rate = st.number_input("INR rate (annual)", min_value=0.0, max_value=1.0, value=0.06, step=0.005, format="%.3f")

run = st.button("Run simulation")

# ------- Simulation -------
if run:
    fx = FXParams(
        spot_eur=spot_eur, spot_inr=spot_inr,
        vol_eur=vol_eur, vol_inr=vol_inr,
        mu_eur=mu_eur, mu_inr=mu_inr,
        rho=rho,
    )
    cf = CashflowParams(
        rev_eur=rev_eur, rev_inr=rev_inr,
        months=months, seasonality=seasonality,
    )
    hedge = HedgeParams(
        hedge_eur=hedge_eur, hedge_inr=hedge_inr,
        usd_rate=usd_rate, eur_rate=eur_rate, inr_rate=inr_rate,
    )

    summary, samples = run_simulation(fx, cf, hedge, sims=sims, seed=42)
    st.subheader("Distribution of USD outcomes")

    chart = alt.Chart(samples).mark_bar(color=THEME_COLORS["primary"]).encode(
        x=alt.X("usd", bin=alt.Bin(maxbins=50), title="USD revenue"),
        y=alt.Y("count()", title="Frequency")
    ).properties(height=300)

    st.altair_chart(chart, use_container_width=True)


    
#     st.subheader("Summary (USD)")
#     st.dataframe(summary, use_container_width=True)

#     st.subheader("Distribution of USD outcomes")
#     st.bar_chart(samples["usd"], use_container_width=True)

#     st.download_button(
#         "Download per-simulation USD outcomes (CSV)",
#         data=samples.to_csv(index=False),
#         file_name="samples.csv",
#         mime="text/csv",
#     )
# else:
#     st.info("Set your parameters and click **Run simulation** to generate results.")
