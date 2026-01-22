import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set page config
st.set_page_config(
    page_title="NEXTera Stock Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling with dark mode support
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    @media (prefers-color-scheme: dark) {
        .main {background-color: #0e1117;}
    }
    
    .metric-card {background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);}
    @media (prefers-color-scheme: dark) {
        .metric-card {background-color: #161b22; color: #c9d1d9;}
    }
    
    h1 {color: #1f77b4; text-align: center; margin-bottom: 30px;}
    h2 {color: #1f77b4; margin-top: 30px;}
    
    .logo-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    .logo-img {
        max-width: 300px;
        height: auto;
        filter: brightness(1);
        transition: filter 0.3s ease;
    }
    
    @media (prefers-color-scheme: dark) {
        .logo-img {
            filter: brightness(0.9) contrast(1.1);
        }
    }
    </style>
    """, unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("NEXTera_stocks_data_1973_2026.csv")
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date')
    return df

df = load_data()

# Display NEXTera Logo at the top
col_logo1, col_logo2, col_logo3 = st.columns([1, 2, 1])

with col_logo2:
    st.markdown("""
    <div style="text-align: center; padding: 20px; border-radius: 10px; background: linear-gradient(135deg, #1f77b4 0%, #2ca02c 100%); box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px;">
        <h1 style="color: white; margin: 0; font-size: 48px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">⚡ NEXTera</h1>
        <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 16px;">Energy Stock Analysis Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

# Title and Description
st.title("📈 NEXTera Stocks Professional Dashboard")
st.markdown("### Comprehensive Stock Analysis and Visualization (1973-2026)")
st.markdown("---")

# Sidebar filters
st.sidebar.header("📊 Dashboard Controls")
st.sidebar.markdown("---")

# Filter mode selection
filter_mode = st.sidebar.radio(
    "Select Filter Mode",
    ["Date Range", "Specific Month"],
    horizontal=False
)

st.sidebar.markdown("---")

# Additional Control Options
st.sidebar.subheader("📈 Display Options")

show_candlestick = st.sidebar.checkbox(
    "Show Candlestick Chart",
    value=True,
    help="Display candlestick chart for last 252 trading days"
)

show_returns_analysis = st.sidebar.checkbox(
    "Show Returns Analysis",
    value=True,
    help="Display daily returns distribution"
)

show_summary_stats = st.sidebar.checkbox(
    "Show Summary Statistics",
    value=True,
    help="Display detailed statistical analysis"
)

st.sidebar.markdown("---")
st.sidebar.subheader("🎨 Chart Preferences")

data_window = st.sidebar.selectbox(
    "Data Window Size",
    options=["Last 10 Days", "Last 30 Days", "Last 50 Days", "Last 100 Days", "All Data"],
    index=2,
    help="Select how much historical data to display"
)

window_map = {
    "Last 10 Days": 10,
    "Last 30 Days": 30,
    "Last 50 Days": 50,
    "Last 100 Days": 100,
    "All Data": None
}
window_size = window_map[data_window]

st.sidebar.markdown("---")

if filter_mode == "Date Range":
    # Date range selector
    date_range = st.sidebar.slider(
        "Select Date Range",
        min_value=df['Date'].min().date(),
        max_value=df['Date'].max().date(),
        value=(df['Date'].min().date(), df['Date'].max().date()),
        format="YYYY-MM-DD"
    )
    filtered_df = df[(df['Date'].dt.date >= date_range[0]) & (df['Date'].dt.date <= date_range[1])].copy()

else:  # Specific Month mode
    month_names = ["January", "February", "March", "April", "May", "June", 
                   "July", "August", "September", "October", "November", "December"]
    month_numbers = list(range(1, 13))
    month_display = [f"{i:02d} - {name}" for i, name in zip(month_numbers, month_names)]
    
    selected_month_display = st.sidebar.selectbox(
        "Select Month",
        options=month_display,
        index=0
    )
    
    # Extract month number from selection
    selected_month = int(selected_month_display.split(" - ")[0])
    selected_month_name = month_names[selected_month - 1]
    
    # Display the selected month information
    st.sidebar.markdown(f"### 📅 {selected_month_name}")
    
    # Show statistics for selected month
    month_data = df[df['Date'].dt.month == selected_month]
    if len(month_data) > 0:
        st.sidebar.markdown(f"**Data Points:** {len(month_data)}")
        st.sidebar.markdown(f"**Avg Price:** ${month_data['Close'].mean():.2f}")
        st.sidebar.markdown(f"**Year Range:** {month_data['Date'].dt.year.min()}-{month_data['Date'].dt.year.max()}")
    
    st.sidebar.markdown(f"*Showing all {selected_month_name} records from 1973-2026*")
    
    # Filter data by the selected month across all years
    filtered_df = df[df['Date'].dt.month == selected_month].copy()

# Key Metrics Section
st.markdown("## 📌 Key Performance Indicators")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    current_price = filtered_df['Close'].iloc[-1]
    st.metric("Current Price", f"${current_price:.2f}")

with col2:
    highest_price = filtered_df['High'].max()
    st.metric("Highest Price", f"${highest_price:.2f}")

with col3:
    lowest_price = filtered_df['Low'].min()
    st.metric("Lowest Price", f"${lowest_price:.2f}")

with col4:
    avg_volume = filtered_df['Volume'].mean()
    st.metric("Avg Volume", f"{avg_volume:,.0f}")

with col5:
    price_change = ((filtered_df['Close'].iloc[-1] - filtered_df['Close'].iloc[0]) / filtered_df['Close'].iloc[0]) * 100
    st.metric("Period Change %", f"{price_change:.2f}%", delta=f"{price_change:.2f}%")

st.markdown("---")

# Stock Price Trend
st.markdown("## 📈 Stock Price Trend")
fig_price = go.Figure()

fig_price.add_trace(go.Scatter(
    x=filtered_df['Date'],
    y=filtered_df['Close'],
    mode='lines',
    name='Close Price',
    line=dict(color='#1f77b4', width=2),
    fill='tozeroy',
    fillcolor='rgba(31, 119, 180, 0.1)'
))

fig_price.add_trace(go.Scatter(
    x=filtered_df['Date'],
    y=filtered_df['High'],
    mode='lines',
    name='High Price',
    line=dict(color='#2ca02c', width=1, dash='dash'),
    opacity=0.7
))

fig_price.add_trace(go.Scatter(
    x=filtered_df['Date'],
    y=filtered_df['Low'],
    mode='lines',
    name='Low Price',
    line=dict(color='#d62728', width=1, dash='dash'),
    opacity=0.7
))

fig_price.update_layout(
    title="Stock Price Movement Over Time",
    xaxis_title="Date",
    yaxis_title="Price ($)",
    hovermode='x unified',
    template='plotly_white',
    height=500,
    font=dict(size=11)
)

st.plotly_chart(fig_price, use_container_width=True)

# Two-column layout for volume and OHLC analysis
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("## 📊 Trading Volume")
    fig_volume = go.Figure()
    
    colors = ['#1f77b4' if filtered_df['Close'].iloc[i] >= filtered_df['Open'].iloc[i] else '#d62728' 
              for i in range(len(filtered_df))]
    
    fig_volume.add_trace(go.Bar(
        x=filtered_df['Date'],
        y=filtered_df['Volume'],
        name='Volume',
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate='<b>Date:</b> %{x|%Y-%m-%d}<br><b>Volume:</b> %{y:,.0f}<extra></extra>'
    ))
    
    fig_volume.update_layout(
        xaxis_title="Date",
        yaxis_title="Volume",
        hovermode='x',
        template='plotly_white',
        height=400,
        font=dict(size=11)
    )
    
    st.plotly_chart(fig_volume, use_container_width=True)

with col_right:
    st.markdown("## 🕯️ OHLC Box Plot")
    
    # Prepare monthly data for better visualization
    filtered_df['YearMonth'] = filtered_df['Date'].dt.to_period('M')
    monthly_data = filtered_df.groupby('YearMonth').agg({
        'Open': 'first',
        'High': 'max',
        'Low': 'min',
        'Close': 'last',
        'Volume': 'sum'
    }).reset_index()
    monthly_data['YearMonth'] = monthly_data['YearMonth'].astype(str)
    
    fig_ohlc = go.Figure(data=[
        go.Box(y=filtered_df['Close'], name='Close', marker_color='#1f77b4'),
        go.Box(y=filtered_df['Open'], name='Open', marker_color='#2ca02c'),
        go.Box(y=filtered_df['High'], name='High', marker_color='#ff7f0e'),
        go.Box(y=filtered_df['Low'], name='Low', marker_color='#d62728')
    ])
    
    fig_ohlc.update_layout(
        title="Price Distribution Analysis",
        yaxis_title="Price ($)",
        hovermode='y unified',
        template='plotly_white',
        height=400,
        font=dict(size=11)
    )
    
    st.plotly_chart(fig_ohlc, use_container_width=True)

# Candlestick Chart
if show_candlestick:
    st.markdown("## 🕯️ Candlestick Chart (Last 252 Trading Days)")

    # Get last 252 days (approximately 1 year of trading)
    recent_df = filtered_df.tail(252).copy()

    fig_candle = go.Figure(data=[go.Candlestick(
        x=recent_df['Date'],
        open=recent_df['Open'],
        high=recent_df['High'],
        low=recent_df['Low'],
        close=recent_df['Close'],
        increasing_line_color='#2ca02c',
        decreasing_line_color='#d62728',
        hovertext=[f"Date: {d.strftime('%Y-%m-%d')}<br>O: ${o:.2f}<br>H: ${h:.2f}<br>L: ${l:.2f}<br>C: ${c:.2f}" 
                   for d, o, h, l, c in zip(recent_df['Date'], recent_df['Open'], recent_df['High'], recent_df['Low'], recent_df['Close'])],
        hoverinfo='text'
    )])

    fig_candle.update_layout(
        title="Candlestick Chart - Last Year",
        yaxis_title="Price ($)",
        xaxis_rangeslider_visible=False,
        hovermode='x',
        template='plotly_white',
        height=500,
        font=dict(size=11)
    )

    st.plotly_chart(fig_candle, use_container_width=True)

# Price Statistics
st.markdown("## 📊 Statistical Analysis")
col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)

with col_stat1:
    st.metric("Mean Price", f"${filtered_df['Close'].mean():.2f}")

with col_stat2:
    st.metric("Std Dev", f"${filtered_df['Close'].std():.2f}")

with col_stat3:
    st.metric("Min Price", f"${filtered_df['Close'].min():.2f}")

with col_stat4:
    st.metric("Max Price", f"${filtered_df['Close'].max():.2f}")

# Return Distribution
if show_returns_analysis:
    st.markdown("## 📈 Daily Returns Distribution")
    returns_df = filtered_df[['Date', 'Close']].copy()
    returns_df['Daily_Return'] = returns_df['Close'].pct_change() * 100
    returns_df = returns_df.dropna(subset=['Daily_Return'])

    # Calculate statistics for the distribution
    mean_return = returns_df['Daily_Return'].mean()
    std_return = returns_df['Daily_Return'].std()

    fig_returns = px.histogram(
        returns_df,
        x='Daily_Return',
        nbins=60,
        title="Distribution of Daily Returns (%)",
        labels={'Daily_Return': 'Daily Return (%)'},
        color_discrete_sequence=['#1f77b4']
    )

    # Add mean line
    fig_returns.add_vline(x=mean_return, line_dash="dash", line_color="red", 
                          annotation_text=f"Mean: {mean_return:.2f}%", annotation_position="top right")

    fig_returns.update_layout(
        template='plotly_white',
        height=400,
        hovermode='x',
        showlegend=False,
        font=dict(size=11),
        xaxis_title="Daily Return (%)",
        yaxis_title="Frequency"
    )

    st.plotly_chart(fig_returns, use_container_width=True)

    # Show return statistics
    col_ret1, col_ret2, col_ret3 = st.columns(3)
    with col_ret1:
        st.metric("Mean Daily Return", f"{mean_return:.4f}%")
    with col_ret2:
        st.metric("Std Dev Return", f"{std_return:.4f}%")
    with col_ret3:
        positive_days = (returns_df['Daily_Return'] > 0).sum()
        win_rate = (positive_days / len(returns_df)) * 100
        st.metric("Positive Days %", f"{win_rate:.2f}%")

# Data Table and Category Analysis
st.markdown("## 📋 Latest Data & Category Analysis")

# Create two columns - data table (left) and chart (right)
col_table, col_chart = st.columns([1, 1.2])

with col_table:
    st.markdown("### Recent Records (Last 10)")
    display_df = filtered_df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].tail(10).copy()
    display_df['Date'] = display_df['Date'].dt.strftime('%Y-%m-%d')
    display_df['Open'] = display_df['Open'].apply(lambda x: f"${x:.2f}")
    display_df['High'] = display_df['High'].apply(lambda x: f"${x:.2f}")
    display_df['Low'] = display_df['Low'].apply(lambda x: f"${x:.2f}")
    display_df['Close'] = display_df['Close'].apply(lambda x: f"${x:.2f}")
    display_df['Volume'] = display_df['Volume'].apply(lambda x: f"{x/1e6:.1f}M")
    
    st.dataframe(display_df, use_container_width=True, height=350)

with col_chart:
    st.markdown("### Price Category Analysis")
    
    # Category selector
    selected_category = st.selectbox(
        "Select Price Category to Analyze",
        options=['Open', 'High', 'Low', 'Close'],
        index=3,
        key='price_category'
    )
    
    # Create comparison chart based on selected category
    category_data = filtered_df[['Date', 'Open', 'High', 'Low', 'Close']].tail(50).copy()
    
    fig_category = go.Figure()
    
    # Add selected category as main line
    fig_category.add_trace(go.Scatter(
        x=category_data['Date'],
        y=category_data[selected_category],
        mode='lines+markers',
        name=selected_category,
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=6)
    ))
    
    # Add other categories as lighter lines for reference
    other_categories = ['Open', 'High', 'Low', 'Close']
    other_categories.remove(selected_category)
    colors = ['#2ca02c', '#ff7f0e', '#d62728']
    
    for idx, cat in enumerate(other_categories):
        fig_category.add_trace(go.Scatter(
            x=category_data['Date'],
            y=category_data[cat],
            mode='lines',
            name=cat,
            line=dict(color=colors[idx], width=1, dash='dot'),
            opacity=0.5
        ))
    
    fig_category.update_layout(
        title=f"{selected_category} Price Trend (Last 50 Days)",
        xaxis_title="Date",
        yaxis_title="Price ($)",
        hovermode='x unified',
        template='plotly_white',
        height=380,
        font=dict(size=10),
        margin=dict(l=50, r=50, t=40, b=40)
    )
    
    st.plotly_chart(fig_category, use_container_width=True)

# Summary Statistics
if show_summary_stats:
    st.markdown("## 📊 Summary Statistics & Analysis")
    
    col_stats_table, col_stats_chart = st.columns([1, 1.2])
    
    with col_stats_table:
        st.markdown("### Statistics Table")
        summary_stats = pd.DataFrame({
            'Metric': ['Count', 'Mean', 'Std Dev', 'Min', 'Median', 'Max'],
            'Close Price': [
                int(filtered_df['Close'].count()),
                f"${filtered_df['Close'].mean():.2f}",
                f"${filtered_df['Close'].std():.2f}",
                f"${filtered_df['Close'].min():.2f}",
                f"${filtered_df['Close'].median():.2f}",
                f"${filtered_df['Close'].max():.2f}"
            ],
            'Volume (M)': [
                int(filtered_df['Volume'].count()),
                f"{filtered_df['Volume'].mean()/1e6:.2f}M",
                f"{filtered_df['Volume'].std()/1e6:.2f}M",
                f"{filtered_df['Volume'].min()/1e6:.2f}M",
                f"{filtered_df['Volume'].median()/1e6:.2f}M",
                f"{filtered_df['Volume'].max()/1e6:.2f}M"
            ]
        })
        
        st.dataframe(summary_stats, use_container_width=True, height=350)
    
    with col_stats_chart:
        st.markdown("### Price Distribution Analysis")
        
        stat_category = st.selectbox(
            "Select Analysis Type",
            options=['Close Price Distribution', 'Price Range Analysis', 'Volume Analysis'],
            index=0,
            key='stat_category'
        )
        
        if stat_category == 'Close Price Distribution':
            fig_stat = go.Figure()
            
            fig_stat.add_trace(go.Box(
                y=filtered_df['Close'],
                name='Close Price',
                marker_color='#1f77b4',
                boxmean='sd'
            ))
            
            fig_stat.update_layout(
                title="Close Price Distribution",
                yaxis_title="Price ($)",
                showlegend=False,
                template='plotly_white',
                height=350,
                margin=dict(l=50, r=50, t=40, b=40)
            )
        
        elif stat_category == 'Price Range Analysis':
            price_ranges = pd.DataFrame({
                'Range': ['Open', 'High', 'Low', 'Close'],
                'Min': [filtered_df['Open'].min(), filtered_df['High'].min(), filtered_df['Low'].min(), filtered_df['Close'].min()],
                'Max': [filtered_df['Open'].max(), filtered_df['High'].max(), filtered_df['Low'].max(), filtered_df['Close'].max()],
                'Mean': [filtered_df['Open'].mean(), filtered_df['High'].mean(), filtered_df['Low'].mean(), filtered_df['Close'].mean()]
            })
            
            fig_stat = go.Figure()
            
            fig_stat.add_trace(go.Bar(
                name='Min',
                x=price_ranges['Range'],
                y=price_ranges['Min'],
                marker_color='#d62728'
            ))
            fig_stat.add_trace(go.Bar(
                name='Mean',
                x=price_ranges['Range'],
                y=price_ranges['Mean'],
                marker_color='#1f77b4'
            ))
            fig_stat.add_trace(go.Bar(
                name='Max',
                x=price_ranges['Range'],
                y=price_ranges['Max'],
                marker_color='#2ca02c'
            ))
            
            fig_stat.update_layout(
                title="OHLC Price Range",
                yaxis_title="Price ($)",
                barmode='group',
                template='plotly_white',
                height=350,
                margin=dict(l=50, r=50, t=40, b=40)
            )
        
        else:  # Volume Analysis
            fig_stat = go.Figure()
            
            fig_stat.add_trace(go.Box(
                y=filtered_df['Volume']/1e6,
                name='Volume',
                marker_color='#ff7f0e',
                boxmean='sd'
            ))
            
            fig_stat.update_layout(
                title="Trading Volume Distribution",
                yaxis_title="Volume (Millions)",
                showlegend=False,
                template='plotly_white',
                height=350,
                margin=dict(l=50, r=50, t=40, b=40)
            )
        
        st.plotly_chart(fig_stat, use_container_width=True)

st.markdown("---")
st.markdown("*Dashboard updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*")
