import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="E-Commerce Analytics Dashboard", layout="wide")

# Data load karo
@st.cache_data
def load_data():
    df = pd.read_csv('cleaned_sales_data.csv', parse_dates=['InvoiceDate'])
    rfm = pd.read_csv('rfm_data.csv')
    return df, rfm

df, rfm = load_data()

st.title("📊 E-Commerce Sales & Customer Analytics Dashboard")

# --- Sidebar Filters ---
st.sidebar.header("Filters")
countries = st.sidebar.multiselect("Select Country", options=df['Country'].unique(), default=df['Country'].unique())
date_range = st.sidebar.date_input("Date Range", [df['InvoiceDate'].min(), df['InvoiceDate'].max()])

filtered_df = df[(df['Country'].isin(countries)) & 
                  (df['InvoiceDate'] >= pd.to_datetime(date_range[0])) & 
                  (df['InvoiceDate'] <= pd.to_datetime(date_range[1]))]

# --- KPI Cards ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"£{filtered_df['TotalPrice'].sum():,.2f}")
col2.metric("Total Orders", f"{filtered_df['Invoice'].nunique():,}")
col3.metric("Total Customers", f"{filtered_df['Customer ID'].nunique():,}")

st.markdown("---")

# --- Monthly Revenue Trend ---
st.subheader("Monthly Revenue Trend")
monthly = filtered_df.copy()
monthly['Month'] = monthly['InvoiceDate'].dt.to_period('M').astype(str)
monthly_revenue = monthly.groupby('Month')['TotalPrice'].sum().reset_index()
fig1 = px.line(monthly_revenue, x='Month', y='TotalPrice', markers=True)
st.plotly_chart(fig1, use_container_width=True)

# --- Two column layout for charts ---
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Top 10 Products by Revenue")
    top_products = filtered_df.groupby('Description')['TotalPrice'].sum().nlargest(10).reset_index()
    fig2 = px.bar(top_products, x='TotalPrice', y='Description', orientation='h')
    st.plotly_chart(fig2, use_container_width=True)

with col_b:
    st.subheader("Revenue by Country")
    country_revenue = filtered_df.groupby('Country')['TotalPrice'].sum().nlargest(10).reset_index()
    fig3 = px.bar(country_revenue, x='Country', y='TotalPrice')
    st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

# --- Customer Segmentation ---
st.subheader("Customer Segments (RFM Analysis)")
segment_counts = rfm['Segment'].value_counts().reset_index()
segment_counts.columns = ['Segment', 'Count']
fig4 = px.pie(segment_counts, names='Segment', values='Count', title="Customer Segment Distribution")
st.plotly_chart(fig4, use_container_width=True)

st.dataframe(rfm[['CustomerID', 'Recency', 'Frequency', 'Monetary', 'Segment']].sort_values('Monetary', ascending=False).head(20))