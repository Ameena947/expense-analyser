import io
import pandas as pd
import streamlit as st

CATEGORIES = {
    "Food": ["swiggy", "zomato", "canteen", "cafe", "restaurant"],
    "Travel": ["train", "bus", "metro", "uber", "petrol"],
    "Shopping": ["amazon", "flipkart", "myntra"],
    "Bills": ["recharge", "electricity", "wifi", "rent"],
    "Education": ["book", "course", "exam", "stationery"],
    "Entertainment": ["movie", "netflix", "spotify"],
}

SAMPLE = """Date,Description,Amount
2026-10-02,Train season ticket,450
2026-10-05,College canteen,120
2026-10-09,Amazon headphones,1299
2026-10-21,Polity reference book,380
2026-11-07,Movie tickets,400
2026-11-18,WiFi bill,600
2026-11-23,Exam fee,1500
2026-12-08,Swiggy order,310
"""


def categorise(description):
    text = str(description).lower()
    for category, keywords in CATEGORIES.items():
        if any(word in text for word in keywords):
            return category
    return "Other"


st.title("💰 Personal Expense Analyser")
file = st.file_uploader("Upload CSV (Date, Description, Amount)", type="csv")

df = pd.read_csv(file if file else io.StringIO(SAMPLE))
if not {"Date", "Description", "Amount"}.issubset(df.columns):
    st.error("CSV needs these columns: Date, Description, Amount")
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
df = df.dropna(subset=["Date", "Amount"])
if df.empty:
    st.warning("No valid rows found.")
    st.stop()

df["Category"] = df["Description"].apply(categorise)
df["Month"] = df["Date"].dt.strftime("%Y-%m")

by_category = df.groupby("Category")["Amount"].sum()
by_month = df.groupby("Month")["Amount"].sum()

col1, col2 = st.columns(2)
col1.metric("Total spent", f"₹{df['Amount'].sum():,.0f}")
col2.metric("Top category", by_category.idxmax())

st.subheader("Spending by category")
for name, total in by_category.sort_values(ascending=False).items():
    share = max(0.0, min(total / by_category.max(), 1.0))
    st.progress(share, text=f"{name}: ₹{total:,.0f}")

st.subheader("Monthly trend")
for month, total in by_month.items():
    share = max(0.0, min(total / by_month.max(), 1.0))
    st.progress(share, text=f"{month}: ₹{total:,.0f}")

budget = st.number_input("Monthly budget (₹)", min_value=0, value=2000, step=500)
for month, total in by_month.items():
    if total > budget:
        st.warning(f"{month}: over budget by ₹{total - budget:,.0f}")

st.subheader("Transactions")
table = df[["Date", "Description", "Category", "Amount"]]
st.markdown(table.to_html(index=False), unsafe_allow_html=True)