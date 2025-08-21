import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="Indian Stock Market Expert",
    page_icon="🇮🇳",
    layout="wide"
)

# --- Caching Data ---
# Cache data fetching to improve performance. The data will be refreshed every 15 minutes.
@st.cache_data(ttl=900)
def get_stock_data(ticker_symbol, period="1y"):
    """Fetches historical stock data from Yahoo Finance."""
    ticker = yf.Ticker(ticker_symbol)
    hist = ticker.history(period=period)
    return hist

@st.cache_data(ttl=900)
def get_ticker_info(ticker_symbol):
    """Fetches general information about a stock ticker."""
    return yf.Ticker(ticker_symbol).info

# --- Nifty 50 Tickers (for the prediction/screener page) ---
# A predefined list for faster screening. You can expand this list.
NIFTY50_TICKERS = [
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS', 'HINDUNILVR.NS',
    'BHARTIARTL.NS', 'ITC.NS', 'SBIN.NS', 'LICI.NS', 'BAJFINANCE.NS', 'HCLTECH.NS',
    'KOTAKBANK.NS', 'LT.NS', 'MARUTI.NS', 'SUNPHARMA.NS', 'ADANIENT.NS', 'AXISBANK.NS',
    'TITAN.NS', 'ONGC.NS', 'TATAMOTORS.NS', 'NTPC.NS', 'POWERGRID.NS', 'ULTRACEMCO.NS',
    'NESTLEIND.NS', 'COALINDIA.NS', 'BAJAJFINSV.NS', 'WIPRO.NS', 'TATASTEEL.NS', 'M&M.NS',
    'ADANIPORTS.NS', 'JSWSTEEL.NS', 'GRASIM.NS', 'HDFCLIFE.NS', 'SBILIFE.NS', 'INDUSINDBK.NS',
    'CIPLA.NS', 'DRREDDY.NS', 'HINDALCO.NS', 'EICHERMOT.NS', 'DIVISLAB.NS', 'BPCL.NS',
    'ASIANPAINT.NS', 'BAJAJ-AUTO.NS', 'TECHM.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS',
    'HEROMOTOCO.NS', 'UPL.NS', 'SHREECEM.NS'
]


# ==================================================================================================
# --- PAGE 1: LIVE MARKET INFO ---
# ==================================================================================================
def render_live_market_page():
    st.title("Live Indian Stock Market")
    st.subheader(f"Data as of: {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}")

    # Define tickers for indices
    indices = {
        "Nifty 50": "^NSEI",
        "BSE Sensex": "^BSESN",
        "Nifty Bank": "^NSEBANK",
        "India VIX": "^INDIAVIX"
    }
    
    cols = st.columns(len(indices))

    for i, (name, ticker) in enumerate(indices.items()):
        with cols[i]:
            try:
                info = get_ticker_info(ticker)
                current_price = info.get('regularMarketPrice', 'N/A')
                previous_close = info.get('previousClose', 'N/A')
                
                if isinstance(current_price, (int, float)) and isinstance(previous_close, (int, float)):
                    change = current_price - previous_close
                    change_percent = (change / previous_close) * 100
                    delta_str = f"{change:+.2f} ({change_percent:+.2f}%)"
                else:
                    delta_str = "N/A"

                st.metric(
                    label=name,
                    value=f"{current_price:,.2f}",
                    delta=delta_str
                )
            except Exception as e:
                st.error(f"Could not fetch data for {name}. Error: {e}")

    st.markdown("---")
    st.subheader("Indices Performance Chart (Last 30 Days)")
    
    # Charting
    index_to_chart = st.selectbox("Select Index to Chart", list(indices.keys()))
    ticker_to_chart = indices[index_to_chart]
    
    try:
        hist_data = get_stock_data(ticker_to_chart, period="1mo")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_data.index, y=hist_data['Close'], mode='lines', name='Close Price'))
        fig.update_layout(
            title=f'{index_to_chart} - 1 Month Performance',
            xaxis_title='Date',
            yaxis_title='Price',
            template='plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Could not plot chart for {index_to_chart}. Error: {e}")


# ==================================================================================================
# --- PAGE 2: STOCK PREDICTION / SCREENER ---
# ==================================================================================================
def render_stock_prediction_page():
    st.title("📈 Stock Screener & Prediction")
    st.warning("**Disclaimer:** This is not financial advice. The predictions are based on a simple technical analysis strategy (Moving Average Crossover) and should be used for informational purposes only.")

    st.header("Strategy: The Golden Cross")
    st.markdown("""
    This screener looks for stocks that have recently experienced a **"Golden Cross"**.
    A Golden Cross is a bullish technical signal that occurs when a short-term moving average (e.g., 50-day SMA) crosses above a long-term moving average (e.g., 200-day SMA).
    This often indicates a potential upward trend in the stock's price.
    
    - **Short-term SMA:** 50 days
    - **Long-term SMA:** 200 days
    """)

    if st.button("Scan Nifty 50 Stocks for Golden Cross", type="primary"):
        bullish_stocks = []
        progress_bar = st.progress(0, text="Scanning stocks...")

        for i, ticker in enumerate(NIFTY50_TICKERS):
            try:
                df = get_stock_data(ticker, period="300d") # Need at least 200 days of data
                if len(df) > 200:
                    df['SMA50'] = df['Close'].rolling(window=50).mean()
                    df['SMA200'] = df['Close'].rolling(window=200).mean()
                    
                    # Check if the 50-day SMA just crossed above the 200-day SMA
                    if df['SMA50'].iloc[-1] > df['SMA200'].iloc[-1] and df['SMA50'].iloc[-2] <= df['SMA200'].iloc[-2]:
                        bullish_stocks.append(ticker)
            except Exception as e:
                # Silently ignore errors for single stocks to not halt the process
                pass
            
            progress_bar.progress((i + 1) / len(NIFTY50_TICKERS), text=f"Scanning: {ticker}")
        
        progress_bar.empty()

        if bullish_stocks:
            st.success(f"Found {len(bullish_stocks)} stocks with a recent Golden Cross signal!")
            st.write(bullish_stocks)
            st.info("You can now go to the 'Detailed Stock Analysis' page to inspect these stocks further.")
        else:
            st.info("No stocks in the Nifty 50 list currently show a Golden Cross signal. Market conditions might be bearish or neutral.")


# ==================================================================================================
# --- PAGE 3: DETAILED STOCK ANALYSIS ---
# ==================================================================================================
def render_stock_analysis_page():
    st.title("🔍 Detailed Stock Analysis")

    col1, col2 = st.columns([3, 1])
    with col1:
        stock_symbol_input = st.text_input("Enter Stock Symbol (e.g., RELIANCE, TCS)", "RELIANCE").upper()
    with col2:
        exchange = st.selectbox("Select Exchange", ["NSE", "BSE"])

    ticker_suffix = ".NS" if exchange == "NSE" else ".BO"
    full_ticker = stock_symbol_input + ticker_suffix

    if st.button("Analyze Stock", type="primary"):
        try:
            info = get_ticker_info(full_ticker)

            if not info or info.get('regularMarketPrice') is None:
                st.error(f"Invalid Ticker or No Data Found for: {full_ticker}")
                return

            # --- Display Company Info ---
            st.header(f"{info.get('longName', 'N/A')} ({info.get('symbol', 'N/A')})")
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Market Price", f"₹{info.get('regularMarketPrice', 'N/A'):,.2f}", f"{info.get('regularMarketChange', 0):+.2f} ({info.get('regularMarketChangePercent', 0)*100:+.2f}%)")
            c2.metric("Market Cap", f"₹{info.get('marketCap', 'N/A'):,}")
            c3.metric("P/E Ratio", f"{info.get('trailingPE', 'N/A'):.2f}")

            with st.expander("Company Profile", expanded=True):
                st.write(f"**Sector:** {info.get('sector', 'N/A')}")
                st.write(f"**Industry:** {info.get('industry', 'N/A')}")
                st.write(f"**Website:** {info.get('website', 'N/A')}")
                st.markdown(f"**Business Summary:**")
                st.write(info.get('longBusinessSummary', 'No summary available.'))

            # --- Plotting ---
            st.header("Price Chart with Moving Averages")
            hist_data = get_stock_data(full_ticker, period="2y")
            
            # Calculate SMAs
            hist_data['SMA50'] = hist_data['Close'].rolling(window=50).mean()
            hist_data['SMA200'] = hist_data['Close'].rolling(window=200).mean()

            fig = go.Figure()

            # Candlestick
            fig.add_trace(go.Candlestick(x=hist_data.index,
                                         open=hist_data['Open'],
                                         high=hist_data['High'],
                                         low=hist_data['Low'],
                                         close=hist_data['Close'],
                                         name='Price'))

            # Moving Averages
            fig.add_trace(go.Scatter(x=hist_data.index, y=hist_data['SMA50'], mode='lines', name='50-Day SMA', line=dict(color='orange', width=1.5)))
            fig.add_trace(go.Scatter(x=hist_data.index, y=hist_data['SMA200'], mode='lines', name='200-Day SMA', line=dict(color='cyan', width=1.5)))

            fig.update_layout(
                title=f'{info.get("longName")} Price Chart (2 Years)',
                xaxis_title='Date',
                yaxis_title='Stock Price (INR)',
                xaxis_rangeslider_visible=False,
                template='plotly_dark'
            )
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"An error occurred: {e}. Please check the ticker symbol and try again.")


# ==================================================================================================
# --- MAIN APP LOGIC & SIDEBAR NAVIGATION ---
# ==================================================================================================
def main():
    st.sidebar.title("Navigation")
    pages = {
        "🏠 Live Market": render_live_market_page,
        "📈 Stock Screener": render_stock_prediction_page,
        "🔍 Detailed Analysis": render_stock_analysis_page,
    }
    
    selection = st.sidebar.radio("Go to", list(pages.keys()))

    # Call the function corresponding to the selection
    page_function = pages[selection]
    page_function()
    
if __name__ == "__main__":
    main()