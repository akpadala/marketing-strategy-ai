import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Marketing Strategy Consultant",
    layout="wide"
)

st.markdown("""
    <style>
    .main {
        background-color: #f0f2f6;
    }
    /* This targets the container of the Metric */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        border: 1px solid #e1e4e8;
    }
    /* This forces the Label (e.g., "Total Revenue") to be Dark Grey */
    [data-testid="stMetricLabel"] {
        color: #31333F !important;
        font-weight: bold !important;
    }
    /* This forces the Value (e.g., "$1.5B") to be Dark Blue/Black */
    [data-testid="stMetricValue"] {
        color: #0e1117 !important;
    }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def load_default_data():
    return pd.read_csv('processed_marketing_data.csv')

st.sidebar.header("1. Data Source")
uploaded_file = st.sidebar.file_uploader("Upload your transaction CSV", type=['csv'])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.sidebar.success("✅ Custom Data Loaded!")
    except Exception as e:
        st.sidebar.error(f"Error loading file: {e}")
        df = load_default_data()
else:
    df = load_default_data()
    st.sidebar.info("Using Demo Dataset. Upload yours to see custom insights.")

df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
df = df.dropna(subset=['timestamp'])

if 'hour' not in df.columns:
    df['hour'] = df['timestamp'].dt.hour
if 'day_of_week' not in df.columns:
    df['day_of_week'] = df['timestamp'].dt.day_name()

st.title("Marketing Strategy Consultant")
st.markdown("Automated insights to optimize when, where, and how you engage your customers.")

st.sidebar.header("2. Industry Focus")
categories = sorted(df['merchant_category'].unique()) if 'merchant_category' in df.columns else ["All"]
selected_category = st.sidebar.selectbox("Select Category:", categories)

if selected_category != "All":
    filtered_df = df[df['merchant_category'] == selected_category]
else:
    filtered_df = df

st.subheader("Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_rev = filtered_df['amount'].sum()
avg_val = filtered_df['amount'].mean()
top_chan = filtered_df.groupby('channel')['amount'].sum().idxmax().upper() if 'channel' in df.columns else "N/A"
trans_count = len(filtered_df)

col1.metric("Total Revenue", f"${total_rev:,.0f}")
col2.metric("Avg. Order Value", f"${avg_val:,.2f}")
col3.metric("Top Channel", top_chan)
col4.metric("Total Transactions", f"{trans_count:,}")

st.divider()
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Peak Spending Hours")
    hourly_data = filtered_df.groupby('hour')['amount'].sum().reset_index()
    fig_hour = px.line(hourly_data, x='hour', y='amount', 
                        labels={'hour': 'Hour of Day (24h)', 'amount': 'Total Sales ($)'},
                        template="plotly_white", color_discrete_sequence=['#636EFA'])
    fig_hour.update_traces(mode='lines+markers', fill='tozeroy')
    st.plotly_chart(fig_hour, width='stretch')

with chart_col2:
    st.subheader("Channel Revenue Split")
    if 'channel' in filtered_df.columns:
        fig_pie = px.pie(filtered_df, values='amount', names='channel', 
                         hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_pie, width='stretch')
    else:
        st.info("Upload data with a 'channel' column to see this breakdown.")

st.divider()
st.header("Automated Marketing Audit")
st.markdown(f"**Current Strategy Analysis for: {selected_category}**")

hourly_sales = filtered_df.groupby('hour')['amount'].sum()
peak_h = hourly_sales.idxmax()
low_sales_hours = hourly_sales[hourly_sales < (hourly_sales.mean() * 0.3)].index.tolist()

audit_left, audit_right = st.columns(2)

with audit_left:
    st.subheader("Critical Improvements")
    
    if 'channel' in filtered_df.columns:
        mobile_rev = filtered_df[filtered_df['channel'] == 'mobile']['amount'].sum()
        mobile_pct = (mobile_rev / total_rev) * 100
        if mobile_pct < 40:
            st.error(f"**Low Mobile Conversion:** Only {mobile_pct:.1f}% of sales are Mobile. Action: Optimize mobile checkout UI.")
    
    if len(low_sales_hours) > 4:
        st.warning(f"**High Downtime Identified:** You have significant revenue drops during {len(low_sales_hours)} hours. Action: Run 'Happy Hour' promotions during off-peak times.")

with audit_right:
    st.subheader("Strategy Roadmap")
    
    st.success(f"**Capitalize on Peak:** Your biggest surge is at {peak_h}:00. Action: Trigger push notifications at {max(0, peak_h-1)}:30.")
    
    if avg_val > df['amount'].mean():
        st.info("**Premium Audience:** Your AOV is higher than average. Action: Shift marketing toward 'Quality' and 'Exclusivity' rather than 'Discounts'.")
    else:
        st.info("**Volume Play:** Your AOV is lower. Action: Implement 'Buy One Get One' or 'Bundle' deals to increase basket size.")

st.sidebar.divider()
st.sidebar.header("3. Export Results")
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="Download Analyzed Data",
    data=csv,
    file_name=f'{selected_category}_analysis.csv',
    mime='text/csv',
)