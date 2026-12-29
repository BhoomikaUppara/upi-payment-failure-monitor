import os
import pandas as pd
import streamlit as st
import mysql.connector
import ollama
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="UPI Pulse", layout="wide")
st.title("UPI Pulse: Live Payment Monitor")
st.caption("Simulated data")


def run_query(sql):
    conn = mysql.connector.connect(
        host="localhost", user="root",
        password=os.getenv("DB_PASSWORD"), database="upi_monitor"
    )
    cur = conn.cursor(dictionary=True)
    cur.execute(sql)
    df = pd.DataFrame(cur.fetchall())
    conn.close()
    return df


def recent_data():
    df = run_query("SELECT bank, amount, status FROM transactions "
                   "WHERE txn_time >= NOW() - INTERVAL 5 MINUTE")
    if not df.empty:
        df["failed"] = df["status"] == "FAILED"
    return df


@st.fragment(run_every=5)
def live():
    df = run_query("SELECT * FROM transactions")
    if df.empty:
        st.info("No data yet. Run generator.py")
        return

    df["amount"] = df["amount"].astype(float)
    df["failed"] = df["status"] == "FAILED"

    c1, c2, c3 = st.columns(3)
    c1.metric("Transactions", len(df))
    c2.metric("Success Rate", f"{100 - df['failed'].mean()*100:.2f}%")
    c3.metric("Failed Value", f"Rs {df.loc[df['failed'], 'amount'].sum():,.0f}")

    recent = df[df["txn_time"] >= pd.Timestamp.now() - pd.Timedelta(minutes=5)]
    if recent.empty:
        st.warning("No transactions in last 5 minutes. Is the generator running?")
    elif recent["failed"].mean() > 0.10:
        st.error(f"ALERT: failure rate {recent['failed'].mean()*100:.1f}% in last 5 min")
    else:
        st.success(f"Normal: {recent['failed'].mean()*100:.1f}% failures in last 5 min")

    stats = recent.groupby("bank")["failed"].agg(["mean", "count"])
    for bank, row in stats.iterrows():
        if row["count"] >= 20 and row["mean"] > 0.15:
            st.error(f"{bank}: {row['mean']*100:.1f}% failures in last 5 min. Check bank server.")

    left, right = st.columns(2)
    left.subheader("Failure rate by bank (%)")
    left.bar_chart(df.groupby("bank")["failed"].mean() * 100)
    right.subheader("Failed amount by city")
    right.bar_chart(df[df["failed"]].groupby("city")["amount"].sum())

    st.subheader("Latest transactions")
    st.dataframe(df.sort_values("txn_id", ascending=False)
                   .head(10).drop(columns="failed"), hide_index=True)


live()

st.subheader("Why are failures high?")
if st.button("Analyze last 5 minutes"):
    df = recent_data()
    if df.empty:
        st.warning("No recent data. Is the generator running?")
    else:
        rates = df.groupby("bank")["failed"].mean() * 100
        worst = rates.idxmax()
        others = df[df["bank"] != worst]["failed"].mean() * 100
        lost = df[(df["bank"] == worst) & df["failed"]]["amount"].astype(float).sum()
        if rates[worst] > 15:
            st.write(f"{worst} is driving failures: {rates[worst]:.1f}% vs {others:.1f}% for other banks.")
            st.write(f"Failed value at {worst}: Rs {lost:,.0f}")
            st.write(f"Action: check {worst} server status and inform customer support.")
        else:
            st.write(f"No major issue. Highest is {worst} at {rates[worst]:.1f}%.")

st.subheader("AI assistant")
if st.button("Explain with AI"):
    df = recent_data()
    if df.empty:
        st.warning("No recent data. Is the generator running?")
    else:
        rates = df.groupby("bank")["failed"].mean() * 100
        worst = rates.idxmax()
        # Python decides, AI only explains
        if rates[worst] > 15:
            fact = f"{worst} failure rate is {rates[worst]:.1f}%, above the 15% limit."
        else:
            fact = f"No problem. Highest is {worst} at {rates[worst]:.1f}%, within the 15% limit."
        st.write(fact)
        if rates[worst] > 15:
            prompt = ("You support a UPI payments operations team. This is about failed payments. "
                      f"{fact} In 2 short sentences, suggest next steps. Do not mention other numbers.")
            with st.spinner("Thinking..."):
                reply = ollama.chat(model="llama3.2", messages=[{"role": "user", "content": prompt}])
            st.write(reply["message"]["content"])