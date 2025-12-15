import streamlit as st
import pandas as pd
import crypto_api
import time

# Page Configuration
st.set_page_config(
    page_title="Crypto Price Tracker",
    page_icon="📈",
    layout="wide"
)

# Title and Description
st.title("📈 Crypto Price Tracker")
st.markdown("Track live cryptocurrency prices and trends.")

# Sidebar for controls
st.sidebar.header("Settings")
auto_refresh = st.sidebar.checkbox("Enable Auto-Refresh (30s)", value=False)

# Main Data Display
st.subheader("Live Prices")

# Create a placeholder for the data
data_placeholder = st.empty()

def load_data():
    """Fetches data and returns a DataFrame"""
    data = crypto_api.get_crypto_prices()
    if data:
        df = pd.DataFrame(data)
        # Select and rename columns for better display
        display_df = df[['id', 'name', 'symbol', 'current_price', 'price_change_percentage_24h', 'market_cap']]
        display_df.columns = ['id', 'Name', 'Symbol', 'Price (USD)', '24h Change (%)', 'Market Cap']
        return display_df
    else:
        return pd.DataFrame()

# Initial load
df = load_data()

if not df.empty:
    # Display the dataframe in the placeholder
    with data_placeholder.container():
        # Format the Price column
        st.dataframe(
            df.style.format({
                'Price (USD)': '${:,.2f}',
                '24h Change (%)': '{:+.2f}%',
                'Market Cap': '${:,.0f}'
            })
        )
else:
    st.error("Failed to load data. Please check your internet connection or API limits.")

# Visualization Section
st.subheader("Price Trends")
selected_coin = st.selectbox("Select Coin for Trend", df['Name'].tolist() if not df.empty else [])

if selected_coin and not df.empty:
    # Get the ID of the selected coin
    coin_id = df[df['Name'] == selected_coin]['id'].values[0]
    
    # Fetch historical data
    hist_data = crypto_api.get_historical_data(coin_id)
    
    if not hist_data.empty:
        st.line_chart(hist_data['price'])
    else:
        st.warning("Could not fetch historical data.")
    
else:
    st.warning("Could not fetch historical data.")

# Alert Section
st.sidebar.header("Alerts")
alert_coin = st.sidebar.selectbox("Select Coin for Alert", df['Name'].tolist() if not df.empty else [])
alert_threshold = st.sidebar.number_input("Target Price ($)", min_value=0.0, value=0.0, step=10.0)

if st.sidebar.button("Set Alert"):
    if alert_threshold > 0:
        st.sidebar.success(f"Alert set for {alert_coin} at ${alert_threshold:,.2f}")
        # In a real app, we'd save this to a database.
        # Here we just check it in the current session loop if auto-refresh is on.
        st.session_state['alert_coin'] = alert_coin
        st.session_state['alert_threshold'] = alert_threshold
    else:
        st.sidebar.error("Please enter a valid price.")

# Check for alerts
if 'alert_coin' in st.session_state and 'alert_threshold' in st.session_state:
    target_coin = st.session_state['alert_coin']
    target_price = st.session_state['alert_threshold']
    
    # Find current price
    if not df.empty:
        current_data = df[df['Name'] == target_coin]
        if not current_data.empty:
            current_price = current_data['Price (USD)'].values[0]
            
            # Simple logic: Alert if price is ABOVE threshold (for taking profit) 
            # or BELOW (for buying dip). Let's just say "crossed".
            # For simplicity, let's just check if it's *above* for now.
            if current_price >= target_price:
                st.toast(f"🔔 Alert! {target_coin} is ${current_price:,.2f} (>= ${target_price:,.2f})")
                
                # Send Email (Only once per session to avoid spamming)
                if 'email_sent' not in st.session_state:
                    import alerts
                    success = alerts.send_email_alert(target_coin, current_price, target_price)
                    if success:
                        st.toast("📧 Email sent!")
                        st.session_state['email_sent'] = True

# Auto-refresh logic
if auto_refresh:
    time.sleep(30)
    st.rerun()

# Manual Refresh Button
if st.button("Refresh Now"):
    st.rerun()
