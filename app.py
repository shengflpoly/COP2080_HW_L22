import streamlit as st
import requests
import pandas as pd

st.title("Cryptocurrency Data")

@st.cache_data
def fetch_data(api_url, params = None):
    response = requests.get(api_url, params, timeout = 10)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Status code: {response.status_code}")
        return None

# Example: fetch top 10 coins from CoinGecko
url = "https://api.coingecko.com/api/v3/coins/markets"
params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 10}
data = fetch_data(url, params)
if data is None:
    st.error("Failed to fetch cryptocurrency data")
    st.stop()
else:
    df = pd.DataFrame(data)
    st.dataframe(df)

coin = st.selectbox("Select Coin", df["id"])
day = st.selectbox("Select Day", [1, 7, 30, 180, 365])
price_url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart"
st.subheader(f"{coin} Price {day} day(s)")
day_params = {"vs_currency": "usd", "days": day}
dayPrice_data = fetch_data(price_url, day_params)

if dayPrice_data is None:
    st.error("Failed to fetch day price data")
else:
    dfPrice = pd.DataFrame(dayPrice_data["prices"], columns = ["timestamp", "price"])
    # Assuming dfPrice has 'timestamp' and 'price' columns
    dfPrice['timestamp'] = pd.to_datetime(dfPrice['timestamp'], unit='ms')
    dfPrice = dfPrice.set_index('timestamp')
    st.line_chart(dfPrice['price'])

st.sidebar.header("Coin Comparison")
names = st.sidebar.multiselect("Select Coins to Compare", df["id"])

if st.sidebar.button("Compare"):
    if len(names) < 2:
        st.warning("Please select at least two coins")
    else:
        selected = df[df["id"].isin(names)]

        st.sidebar.subheader("Market Cap Change Percentage 24h Comparison")
        chartData = selected.set_index("id")
        st.sidebar.bar_chart(chartData["market_cap_change_percentage_24h"])

        st.sidebar.subheader("Price Change Percentage 24h Comparison")
        st.sidebar.bar_chart(chartData["price_change_percentage_24h"])

if st.sidebar.button("Clear"):
    st.rerun()

