"""
ACME Corp Campaign Performance Dashboard
A Streamlit app for monitoring adtech campaign performance and KPIs
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import our custom modules
from data_generator import CampaignDataGenerator
from utils import MetricsCalculator, format_currency, format_percentage, format_number

# Page configuration
st.set_page_config(
    page_title="ACME Corp Campaign Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .metric-title {
        font-size: 0.9rem;
        color: #6c757d;
        margin: 0;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: bold;
        color: #212529;
        margin: 0;
    }
    .sidebar-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the campaign data"""
    generator = CampaignDataGenerator(impression_limit=5000)
    data = generator.generate_all_data()
    return data

@st.cache_data
def get_metrics_calculator(data):
    """Get cached metrics calculator"""
    return MetricsCalculator(data)

def main():
    # Load data
    with st.spinner("Loading campaign data..."):
        data = load_data()
        calculator = get_metrics_calculator(data)
    
    # Sidebar
    st.sidebar.markdown('<p class="sidebar-header">🎯 ACME Corp Dashboard</p>', unsafe_allow_html=True)
    
    # Page selection
    page = st.sidebar.selectbox(
        "Navigate to:",
        ["📈 Campaign Overview", "🔍 Detailed Analysis"]
    )
    
    # Date range filter
    st.sidebar.subheader("📅 Filters")
    
    # Get date range from impressions
    if not data['impressions'].empty:
        min_date = pd.to_datetime(data['impressions']['timestamp']).min().date()
        max_date = pd.to_datetime(data['impressions']['timestamp']).max().date()
        
        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            start_date, end_date = date_range
            # Filter data based on date range
            mask = (pd.to_datetime(data['impressions']['timestamp']).dt.date >= start_date) & \
                   (pd.to_datetime(data['impressions']['timestamp']).dt.date <= end_date)
            filtered_impressions = data['impressions'][mask]
            
            # Update data dict with filtered impressions
            filtered_data = data.copy()
            filtered_data['impressions'] = filtered_impressions
            
            # Filter related data
            impression_ids = set(filtered_impressions['impression_id'])
            filtered_data['clicks'] = data['clicks'][data['clicks']['impression_id'].isin(impression_ids)]
            
            campaign_ids = set(filtered_impressions['campaign_id'])
            filtered_data['conversions'] = data['conversions'][data['conversions']['campaign_id'].isin(campaign_ids)]
            
            calculator = MetricsCalculator(filtered_data)
    else:
        st.sidebar.warning("No impression data available")
        filtered_data = data
    
    # Campaign filter
    campaign_options = ['All Campaigns'] + list(data['campaigns']['campaign_name'].unique())
    selected_campaign = st.sidebar.selectbox("Campaign", campaign_options)
    
    # Device type filter  
    device_options = ['All Devices'] + list(data['impressions']['device_type'].unique()) if not data['impressions'].empty else ['All Devices']
    selected_device = st.sidebar.selectbox("Device Type", device_options)
    
    # Apply additional filters
    if selected_campaign != 'All Campaigns':
        campaign_id = data['campaigns'][data['campaigns']['campaign_name'] == selected_campaign]['campaign_id'].iloc[0]
        filtered_data['impressions'] = filtered_data['impressions'][filtered_data['impressions']['campaign_id'] == campaign_id]
    
    if selected_device != 'All Devices':
        filtered_data['impressions'] = filtered_data['impressions'][filtered_data['impressions']['device_type'] == selected_device]
    
    # Recalculate with final filters
    calculator = MetricsCalculator(filtered_data)
    
    # Display selected page
    if page == "📈 Campaign Overview":
        show_overview_page(calculator, filtered_data)
    elif page == "🔍 Detailed Analysis":
        show_analysis_page(calculator, filtered_data)

def show_overview_page(calculator, data):
    """Display the campaign overview page"""
    st.markdown('<h1 class="main-header">ACME Corp Campaign Performance</h1>', unsafe_allow_html=True)
    
    # Key metrics row
    st.subheader("📊 Key Performance Indicators")
    
    delivery_metrics = calculator.calculate_delivery_metrics()
    spend_metrics = calculator.calculate_spend_metrics()
    attribution_metrics = calculator.calculate_attribution_metrics()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Total Impressions</p>
            <p class="metric-value">{format_number(delivery_metrics['impressions_served'])}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Total Spend</p>
            <p class="metric-value">{format_currency(spend_metrics['spend'])}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Click-Through Rate</p>
            <p class="metric-value">{format_percentage(delivery_metrics['ctr'])}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Cost Per Click</p>
            <p class="metric-value">{format_currency(spend_metrics['cpc'])}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">ROAS</p>
            <p class="metric-value">{spend_metrics['roas']:.2f}x</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💰 Revenue by Channel")
        channel_revenue = calculator.get_revenue_by_channel()
        if not channel_revenue.empty:
            fig = px.bar(
                channel_revenue,
                x='device_type',
                y='spend',
                title="Spend by Device Type",
                color='spend',
                color_continuous_scale='viridis'
            )
            fig.update_layout(
                xaxis_title="Device Type",
                yaxis_title="Spend ($)",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No channel revenue data available")
    
    with col2:
        st.subheader("🤝 Revenue by Partner")
        partner_revenue = calculator.get_revenue_by_partner()
        if not partner_revenue.empty:
            top_partners = partner_revenue.head(10)
            fig = px.pie(
                top_partners,
                values='spend',
                names='publisher_id',
                title="Top 10 Publishers by Spend"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No partner revenue data available")
    
    # Trends over time
    st.subheader("📈 Performance Trends")
    
    trend_period = st.selectbox("Time Period", ["daily", "weekly", "monthly"], index=1)
    trends = calculator.get_trends_over_time(period=trend_period)
    
    if not trends.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            # Spend trend
            fig = px.line(
                trends,
                x='period',
                y='spend',
                title=f"Spend Trend ({trend_period.title()})",
                markers=True
            )
            fig.update_layout(xaxis_title="Date", yaxis_title="Spend ($)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # CTR trend
            fig = px.line(
                trends,
                x='period', 
                y='ctr',
                title=f"Click-Through Rate Trend ({trend_period.title()})",
                markers=True,
                color_discrete_sequence=['#ff7f0e']
            )
            fig.update_layout(xaxis_title="Date", yaxis_title="CTR (%)")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No trend data available for the selected period")

def show_analysis_page(calculator, data):
    """Display the detailed analysis page"""
    st.markdown('<h1 class="main-header">Detailed Campaign Analysis</h1>', unsafe_allow_html=True)
    
    # Margin Analysis
    st.subheader("💹 Margin Analysis")
    margin_data = calculator.get_margin_analysis()
    
    if not margin_data.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                margin_data,
                x='auction_type',
                y=['buy_side_cpm', 'win_price_cpm', 'sell_side_cpm'],
                title="CPM Comparison by Auction Type",
                barmode='group'
            )
            fig.update_layout(xaxis_title="Auction Type", yaxis_title="CPM ($)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                margin_data,
                x='auction_type', 
                y='platform_take_rate',
                title="Platform Take Rate by Auction Type",
                color='platform_take_rate',
                color_continuous_scale='reds'
            )
            fig.update_layout(xaxis_title="Auction Type", yaxis_title="Take Rate (%)")
            st.plotly_chart(fig, use_container_width=True)
        
        # Margin analysis table
        st.subheader("📋 Detailed Margin Breakdown")
        st.dataframe(margin_data, use_container_width=True)
    else:
        st.info("No margin analysis data available")
    
    # Pacing vs Budget Analysis
    st.subheader("⏱️ Pacing vs Budget Analysis")
    pacing_metrics = calculator.calculate_pacing_metrics()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Gauge chart for budget utilization
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = pacing_metrics['pct_budget_spent'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Budget Utilization %"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "gray"},
                    {'range': [80, 100], 'color': "darkgray"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90}}))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown(f"""
        **Daily Metrics:**
        - Daily Spend: {format_currency(pacing_metrics['daily_spend'])}
        - Daily Budget: {format_currency(pacing_metrics['daily_budget'])}
        - Budget Remaining: {format_currency(pacing_metrics['budget_remaining'])}
        """)
    
    with col3:
        st.markdown(f"""
        **Forecasting:**
        - 30-day Forecast: {format_currency(pacing_metrics['forecasted_spend'])}
        - Budget Utilization: {format_percentage(pacing_metrics['pct_budget_spent'])}
        """)
    
    # Attribution Analysis
    st.subheader("🎯 Attribution Analysis")
    attr_metrics = calculator.calculate_attribution_metrics()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Conversions by time window
        conversion_data = {
            'Time Window': ['1 Day', '7 Days', '30 Days'],
            'Conversions': [attr_metrics['conversions_1d'], attr_metrics['conversions_7d'], attr_metrics['conversions_30d']]
        }
        fig = px.bar(
            conversion_data,
            x='Time Window',
            y='Conversions',
            title="Conversions by Time Window",
            color='Conversions',
            color_continuous_scale='blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Attribution model breakdown
        attribution_data = {
            'Attribution Model': ['Click Attribution', 'View Attribution'],
            'Percentage': [attr_metrics['click_attribution_pct'], attr_metrics['view_attribution_pct']]
        }
        fig = px.pie(
            attribution_data,
            values='Percentage',
            names='Attribution Model',
            title="Attribution Model Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Cash Flow Health (Account Receivable/Payable simulation)
    st.subheader("💰 Cash Flow Health")
    st.info("💡 This section simulates account receivable/payable data for demonstration purposes")
    
    # Simulate cash flow data
    np.random.seed(42)
    days = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
    receivables = np.random.normal(50000, 15000, len(days))
    payables = np.random.normal(40000, 12000, len(days))
    
    cash_flow_data = pd.DataFrame({
        'date': days,
        'accounts_receivable': np.maximum(receivables, 0),
        'accounts_payable': np.maximum(payables, 0)
    })
    cash_flow_data['net_cash_flow'] = cash_flow_data['accounts_receivable'] - cash_flow_data['accounts_payable']
    
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Accounts Receivable vs Payable', 'Net Cash Flow'),
        vertical_spacing=0.15
    )
    
    # Top chart: Receivables vs Payables
    fig.add_trace(
        go.Scatter(
            x=cash_flow_data['date'],
            y=cash_flow_data['accounts_receivable'],
            name='Accounts Receivable',
            line=dict(color='green')
        ),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(
            x=cash_flow_data['date'], 
            y=cash_flow_data['accounts_payable'],
            name='Accounts Payable',
            line=dict(color='red')
        ),
        row=1, col=1
    )
    
    # Bottom chart: Net cash flow
    fig.add_trace(
        go.Scatter(
            x=cash_flow_data['date'],
            y=cash_flow_data['net_cash_flow'],
            name='Net Cash Flow',
            line=dict(color='blue'),
            fill='tonexty'
        ),
        row=2, col=1
    )
    
    fig.update_layout(height=600, title_text="Cash Flow Analysis")
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Amount ($)", row=1, col=1)
    fig.update_yaxes(title_text="Net Flow ($)", row=2, col=1)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_receivable = cash_flow_data['accounts_receivable'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Avg Accounts Receivable</p>
            <p class="metric-value">{format_currency(avg_receivable)}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_payable = cash_flow_data['accounts_payable'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Avg Accounts Payable</p>
            <p class="metric-value">{format_currency(avg_payable)}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_net_flow = cash_flow_data['net_cash_flow'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">Avg Net Cash Flow</p>
            <p class="metric-value">{format_currency(avg_net_flow)}</p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
