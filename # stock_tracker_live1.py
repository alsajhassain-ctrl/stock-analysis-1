# stock_tracker_live.py

import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import time

# ----------------------------
# App Title
# ----------------------------
st.set_page_config(page_title="Indian Stock Market Tracker", layout="wide")
st.title("📈 Indian Stock Market Tracker")
st.write("Track live stock prices, historical charts, latest news, and get investment suggestions.")

# ----------------------------
# Initial Watchlist
# ----------------------------
if "stocks" not in st.session_state:
    st.session_state.stocks = [
        "ADANIPORTS.NS",  # Adani Ports
        "GOLDBEES.NS",    # Gold ETF
        "HINDALCO.NS",    # Hindalco
        "IRCTC.NS",       # IRCTC
        "NMDC.NS",        # NMDC
        "TATASTEEL.NS",   # Tata Steel
        "CUMMINSIND.NS"   # Cummins India
    ]

# ----------------------------
# Watchlist Management
# ----------------------------
st.sidebar.header("📋 Watchlist")
new_stock = st.sidebar.text_input("Add stock (e.g., RELIANCE.NS)")
if st.sidebar.button("Add"):
    if new_stock.strip() != "":
        st.session_state.stocks.append(new_stock.strip().upper())
        st.success(f"{new_stock.strip().upper()} added to watchlist.")

if st.sidebar.button("Clear Watchlist"):
    st.session_state.stocks = []
    st.success("Watchlist cleared.")

# ----------------------------
# Fetch Stock Data
# ----------------------------
def get_stock_data(symbol):
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="1y")  # 1 year historical data
        info = stock.info
        return hist, info
    except:
        return None, None

# ----------------------------
# Display Live Prices & Suggestions
# ----------------------------
st.subheader("💹 Live Prices & Suggestions")
refresh_interval = st.sidebar.slider("Auto-refresh interval (seconds)", 10, 120, 30)

live_data_placeholder = st.empty()

def update_live_data():
    live_data = []
    for stock in st.session_state.stocks:
        hist, info = get_stock_data(stock)
        if hist is not None and len(hist) > 1:
            current_price = hist['Close'][-1]
            prev_close = hist['Close'][-2]
            change = current_price - prev_close
            change_pct = (change / prev_close) * 100

            # Simple Buy/Hold/Sell suggestion based on trend
            if current_price > hist['Close'].rolling(20).mean()[-1]:
                suggestion = "Buy"
                color = "green"
            elif current_price < hist['Close'].rolling(20).mean()[-1]:
                suggestion = "Sell"
                color = "red"
            else:
                suggestion = "Hold"
                color = "orange"

            live_data.append({
                "Stock": stock,
                "Price": round(current_price, 2),
                "Change": round(change, 2),
                "Change (%)": round(change_pct, 2),
                "Suggestion": suggestion,
                "Color": color
            })

    if live_data:
        with live_data_placeholder.container():
            for row in live_data:
                st.markdown(f"**{row['Stock']}**: ₹{row['Price']} | Change: {row['Change']} ({row['Change (%)']}%) | "
                            f"Suggestion: <span style='color:{row['Color']}'>{row['Suggestion']}</span>",
                            unsafe_allow_html=True)

# ----------------------------
# Display Historical Chart
# ----------------------------
st.subheader("📊 Historical Chart")
selected_stock = st.selectbox("Select Stock for Chart", st.session_state.stocks)
hist, _ = get_stock_data(selected_stock)
if hist is not None:
    st.line_chart(hist['Close'])

# ----------------------------
# Latest News
# ----------------------------
st.subheader("📰 Latest News")
def fetch_news(stock_name):
    url = f"https://www.moneycontrol.com/news/tags/{stock_name.lower()}.html"
    try:
        r = requests.get(url)
        soup = BeautifulSoup(r.text, 'html.parser')
        articles = soup.find_all('h2', class_="clearfix")
        news_list = []
        for a in articles[:5]:  # top 5 news
            title = a.text.strip()
            link = a.find('a')['href']
            news_list.append((title, link))
        return news_list
    except:
        return []

news = fetch_news(selected_stock.replace(".NS", ""))
if news:
    for title, link in news:
        st.markdown(f"[{title}]({link})")
else:
    st.write("No recent news found.")

# ----------------------------
# Auto-refresh loop
# ----------------------------
st.info(f"Auto-refreshing every {refresh_interval} seconds...")
while True:
    update_live_data()
    time.sleep(refresh_interval)