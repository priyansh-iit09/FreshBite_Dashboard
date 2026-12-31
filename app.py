import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="FreshBite B2B", page_icon="🍪", layout="wide")


@st.cache_data
def load():
    con = sqlite3.connect(":memory:")
    con.executescript((Path(__file__).parent / "data.sql").read_text(encoding="utf-8"))
    sales = pd.read_sql("""
        SELECT o.order_id, o.order_date, c.client_name, c.city, r.rep_name,
               p.product_name, p.category, oi.quantity,
               oi.quantity * oi.unit_price AS revenue
        FROM order_items oi
        JOIN orders o     ON oi.order_id = o.order_id
        JOIN clients c    ON o.client_id = c.client_id
        JOIN sales_reps r ON c.rep_id = r.rep_id
        JOIN products p   ON oi.product_id = p.product_id
        WHERE o.status = 'Delivered'
    """, con, parse_dates=["order_date"])
    inv = pd.read_sql("""
        SELECT i.invoice_id, c.client_name, c.city, r.rep_name,
               i.invoice_date, i.due_date, i.amount,
               COALESCE(SUM(pay.amount_paid), 0) AS paid
        FROM invoices i
        JOIN orders o     ON i.order_id = o.order_id
        JOIN clients c    ON o.client_id = c.client_id
        JOIN sales_reps r ON c.rep_id = r.rep_id
        LEFT JOIN payments pay ON pay.invoice_id = i.invoice_id
        GROUP BY i.invoice_id
    """, con, parse_dates=["invoice_date", "due_date"])
    con.close()
    inv["pending"] = inv["amount"] - inv["paid"]
    return sales, inv


sales, inv = load()
first, last = sales["order_date"].min().date(), sales["order_date"].max().date()


def reset():
    for key in ["city", "rep", "category", "dates", "search"]:
        st.session_state.pop(key, None)


# Sidebar filters
st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(sales["city"].unique()), key="city")
rep = st.sidebar.selectbox("Sales rep", ["All"] + sorted(sales["rep_name"].unique()), key="rep")
cats = st.sidebar.multiselect("Product category", sorted(sales["category"].unique()), key="category")
start, end = st.sidebar.slider("Order dates", first, last, (first, last), key="dates")
search = st.sidebar.text_input("Search client", key="search")
st.sidebar.button("Reset filters", on_click=reset)


def common(df, date_col):
    keep = df[date_col].dt.date.between(start, end)
    if cities:
        keep &= df["city"].isin(cities)
    if rep != "All":
        keep &= df["rep_name"] == rep
    if search:
        keep &= df["client_name"].str.contains(search, case=False, regex=False)
    return df[keep]


s = common(sales, "order_date")
if cats:
    s = s[s["category"].isin(cats)]
i = common(inv, "invoice_date")
overdue = i[(i["pending"] > 0) & (i["due_date"].dt.date < date.today())]

st.markdown(
    "<div style='background:#5D4037;padding:20px 24px;"
    "border-radius:14px;color:#FFE8B0;border-bottom:4px solid #E08A1E;font-size:30px;font-weight:700;margin-bottom:8px'>"
    "🍪 FreshBite Foods: sales and payments</div>",
    unsafe_allow_html=True)
st.caption("Dummy data. The category filter applies to sales only, because invoices cover whole orders.")

def card(col, label, value, color):
    col.markdown(
        f"<div style='background:{color};padding:14px 16px;border-radius:12px;color:#fff;margin-bottom:8px'>"
        f"<div style='font-size:14px'>{label}</div>"
        f"<div style='font-size:26px;font-weight:700'>{value}</div></div>",
        unsafe_allow_html=True)


a, b, c, d, e = st.columns(5)
card(a, "💰 Sales", f"₹{s['revenue'].sum():,.0f}", "#4E342E")
card(b, "📦 Orders", s["order_id"].nunique(), "#6D4C41")
card(c, "✅ Collected", f"₹{i['paid'].sum():,.0f}", "#8D6E4A")
card(d, "⏳ Pending", f"₹{i['pending'].sum():,.0f}", "#B26A1B")
card(e, "🚨 Overdue", f"₹{overdue['pending'].sum():,.0f}", "#8C3B14")

tab1, tab2, tab3 = st.tabs(["📈 Sales", "🏢 Clients", "💳 Payments"])

with tab1:
    if s.empty:
        st.info("No sales match. Change or reset the filters.")
    else:
        group = st.radio("Group sales by", ["product_name", "category", "city", "rep_name"],
                         format_func=lambda x: x.replace("_", " ").capitalize(), horizontal=True)
        st.bar_chart(s.groupby(group, as_index=False)["revenue"].sum(), x=group, y="revenue", color="#D98E32")
        st.line_chart(s.groupby(s["order_date"].dt.strftime("%Y-%m"))["revenue"].sum(), color="#E3B23C")

with tab2:
    if s.empty:
        st.info("No clients match. Change or reset the filters.")
    else:
        top = s.groupby(["client_name", "city", "rep_name"], as_index=False)["revenue"].sum()
        n = st.slider("Number of top clients", 1, 10, 5)
        st.dataframe(top.nlargest(n, "revenue"), hide_index=True)

with tab3:
    minimum = st.slider("Minimum pending amount (₹)", 0, int(inv["pending"].max()), 0, step=100)
    table = overdue if st.toggle("Show overdue only") else i
    table = table[table["pending"] >= minimum].sort_values("pending", ascending=False)
    st.dataframe(table, hide_index=True,
                 column_config={"invoice_date": st.column_config.DateColumn(),
                                "due_date": st.column_config.DateColumn()})
    st.download_button("Download CSV", table.to_csv(index=False), "invoices.csv", "text/csv")

    st.subheader("Ageing of overdue payments")
    if overdue.empty:
        st.info("No overdue payments for these filters.")
    else:
        aged = overdue.copy()
        aged["days_late"] = (pd.Timestamp(date.today()) - aged["due_date"]).dt.days
        labels = ["1-30 days", "31-60 days", "60+ days"]
        aged["bucket"] = pd.cut(aged["days_late"], [0, 30, 60, float("inf")], labels=labels).astype(str)
        totals = aged.groupby("bucket")["pending"].sum().reindex(labels, fill_value=0)
        for col, label in zip(st.columns(3), labels):
            shade = {"1-30 days": "#A67C3D", "31-60 days": "#B26A1B", "60+ days": "#8C3B14"}[label]
            card(col, label, f"₹{totals[label]:,.0f}", shade)
        st.dataframe(aged.sort_values("days_late", ascending=False)
                     [["client_name", "rep_name", "pending", "days_late", "bucket"]], hide_index=True)
