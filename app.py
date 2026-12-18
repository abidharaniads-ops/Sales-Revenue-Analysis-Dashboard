
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
h1 {
    color: #17365D;
}
h2, h3 {
    color: #24476B;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dce3ed;
    box-shadow: 0 2px 5px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

@st.cache_data
def load_data():
    data = pd.read_csv("sales_data.csv")
    data["Date"] = pd.to_datetime(data["Date"])
    data["Revenue"] = data["Quantity"] * data["Price"]
    data["Month"] = data["Date"].dt.strftime("%b %Y")
    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# ---------------- TITLE ----------------

st.title("📊 Sales & Revenue Analysis Dashboard")
st.write("Analyze sales performance and generate business insights.")
st.divider()

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("🔍 Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

products = st.sidebar.multiselect(
    "Select Product",
    options=sorted(df["Product"].unique()),
    default=sorted(df["Product"].unique())
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ---------------- FILTER DATA ----------------

filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Product"].isin(products))
].copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]

# ---------------- KPI CALCULATIONS ----------------

total_revenue = filtered_df["Revenue"].sum()
total_orders = filtered_df["Order_ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()
total_sales = filtered_df["Revenue"].sum()

average_order_value = (
    total_revenue / total_orders if total_orders > 0 else 0
)

# ---------------- KPI CARDS ----------------

st.subheader("📌 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"₹{total_revenue:,.0f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Quantity",
    f"{total_quantity:,}"
)

col4.metric(
    "Average Order Value",
    f"₹{average_order_value:,.0f}"
)

st.divider()

if filtered_df.empty:
    st.warning("No sales records found for the selected filters.")
    st.stop()

# ---------------- MONTHLY REVENUE ----------------

st.subheader("📈 Monthly Revenue Trend")

monthly_data = (
    filtered_df
    .groupby("Month", sort=False)["Revenue"]
    .sum()
    .reset_index()
)

monthly_data["Month_Date"] = pd.to_datetime(
    monthly_data["Month"], format="%b %Y"
)

monthly_data = monthly_data.sort_values("Month_Date")

fig_monthly = px.line(
    monthly_data,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue",
    text="Revenue"
)

fig_monthly.update_traces(
    line=dict(width=3),
    texttemplate="₹%{text:,.0f}",
    textposition="top center"
)

fig_monthly.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue (₹)",
    hovermode="x unified"
)

st.plotly_chart(fig_monthly, use_container_width=True)

# ---------------- PRODUCT PERFORMANCE ----------------

col5, col6 = st.columns(2)

with col5:
    st.subheader("🏆 Top Performing Products")

    top_products = (
        filtered_df
        .groupby("Product")["Revenue"]
        .sum()
        .nlargest(5)
        .reset_index()
        .sort_values("Revenue")
    )

    fig_products = px.bar(
        top_products,
        x="Revenue",
        y="Product",
        orientation="h",
        title="Top 5 Products by Revenue",
        text="Revenue"
    )

    fig_products.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside"
    )

    st.plotly_chart(
        fig_products,
        use_container_width=True
    )

# ---------------- CATEGORY ANALYSIS ----------------

with col6:
    st.subheader("📦 Category-wise Sales")

    category_data = (
        filtered_df
        .groupby("Category")["Revenue"]
        .sum()
        .reset_index()
    )

    fig_category = px.pie(
        category_data,
        names="Category",
        values="Revenue",
        hole=0.4,
        title="Revenue by Category"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

# ---------------- REGION ANALYSIS ----------------

st.subheader("🌍 Region-wise Revenue")

region_data = (
    filtered_df
    .groupby("Region")["Revenue"]
    .sum()
    .reset_index()
    .sort_values("Revenue", ascending=False)
)

fig_region = px.bar(
    region_data,
    x="Region",
    y="Revenue",
    color="Region",
    title="Revenue by Region",
    text="Revenue"
)

fig_region.update_traces(
    texttemplate="₹%{text:,.0f}",
    textposition="outside"
)

st.plotly_chart(
    fig_region,
    use_container_width=True
)

# ---------------- SALES DATA TABLE ----------------

st.subheader("📋 Detailed Sales Records")

st.dataframe(
    filtered_df.sort_values("Date", ascending=False),
    use_container_width=True,
    hide_index=True
)

# ---------------- DOWNLOAD REPORT ----------------

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Sales Report",
    data=csv_data,
    file_name="sales_report.csv",
    mime="text/csv"
)

# ---------------- BUSINESS INSIGHTS ----------------

st.divider()
st.subheader("💡 Business Insights")

best_product = (
    filtered_df.groupby("Product")["Revenue"].sum().idxmax()
)

best_region = (
    filtered_df.groupby("Region")["Revenue"].sum().idxmax()
)

best_category = (
    filtered_df.groupby("Category")["Revenue"].sum().idxmax()
)

st.write(f"🏆 Best Performing Product: **{best_product}**")
st.write(f"🌍 Highest Revenue Region: **{best_region}**")
st.write(f"📦 Best Performing Category: **{best_category}**")

st.success("Sales Dashboard Generated Successfully!")

st.caption("Sales & Revenue Analysis Dashboard | Built using Python, Streamlit, Pandas and Plotly")