import pandas as pd
import streamlit as st
import yfinance as yf
from datetime import date, timedelta
import mysql.connector
from hashlib import sha256

# Database Configuration
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="stocks"
    )

def create_tables():
    db=connect_db()
    cursor=db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id VARCHAR(50) PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    cursor.close()
    db.close()

# Nifty 50 Companies (Updated July 2024)
nifty50 = {
    "ADANIPORTS.NS": "Adani Ports",
    "ASIANPAINT.NS": "Asian Paints",
    "AXISBANK.NS": "Axis Bank",
    "BAJAJ-AUTO.NS": "Bajaj Auto",
    "BAJFINANCE.NS": "Bajaj Finance",
    "BAJAJFINSV.NS": "Bajaj Finserv",
    "BPCL.NS": "BPCL",
    "BHARTIARTL.NS": "Bharti Airtel",
    "BRITANNIA.NS": "Britannia",
    "CIPLA.NS": "Cipla",
    "COALINDIA.NS": "Coal India",
    "DIVISLAB.NS": "Divis Labs",
    "DRREDDY.NS": "Dr. Reddy's",
    "EICHERMOT.NS": "Eicher Motors",
    "GRASIM.NS": "Grasim",
    "HCLTECH.NS": "HCL Tech",
    "HDFCBANK.NS": "HDFC Bank",
    "HDFCLIFE.NS": "HDFC Life",
    "HEROMOTOCO.NS": "Hero MotoCorp",
    "HINDALCO.NS": "Hindalco",
    "HINDUNILVR.NS": "Hindustan Unilever",
    "ICICIBANK.NS": "ICICI Bank",
    "INDUSINDBK.NS": "IndusInd Bank",
    "INFY.NS": "Infosys",
    "ITC.NS": "ITC",
    "JSWSTEEL.NS": "JSW Steel",
    "KOTAKBANK.NS": "Kotak Mahindra Bank",
    "LT.NS": "L&T",
    "M&M.NS": "Mahindra & Mahindra",
    "MARUTI.NS": "Maruti Suzuki",
    "NESTLEIND.NS": "Nestle India",
    "NTPC.NS": "NTPC",
    "ONGC.NS": "ONGC",
    "POWERGRID.NS": "Power Grid",
    "RELIANCE.NS": "Reliance Industries",
    "SBILIFE.NS": "SBI Life",
    "SBIN.NS": "State Bank of India",
    "SUNPHARMA.NS": "Sun Pharma",
    "TATACONSUM.NS": "Tata Consumer",
    "TATAMOTORS.NS": "Tata Motors",
    "TATASTEEL.NS": "Tata Steel",
    "TCS.NS": "TCS",
    "TECHM.NS": "Tech Mahindra",
    "TITAN.NS": "Titan",
    "ULTRACEMCO.NS": "UltraTech Cement",
    "UPL.NS": "UPL",
    "WIPRO.NS": "Wipro",
    "ADANIENT.NS": "Adani Enterprises",
    "APOLLOHOSP.NS": "Apollo Hospitals",
    "BAJAJHLDNG.NS": "Bajaj Holdings",
    "BHARATFORG.NS": "Bharat Forge"
}

# Authentication Pages
def signup_page():
    st.title("🔐 Welcome to Nifty 50 Analyzer")
    user_id=st.text_input("Choose your unique User ID:")
    
    if st.button("Start Analyzing"):
        if not user_id:
            st.warning("Please enter a User ID!")
            return
            
        try:
            db=connect_db()
            cursor=db.cursor()
            cursor.execute("INSERT INTO users (user_id) VALUES (%s)", (user_id,))
            db.commit()
            st.session_state.user_id=user_id
            st.rerun()
        except mysql.connector.Error as err:
            st.error(f"Error: {err} (User ID may already exist)")
        finally:
            if 'db' in locals(): db.close()

# Stock Analyzer Main Functionality
def stock_analyzer():
    st.title("📊 Nifty 50 Stock Analyzer")
    st.subheader(f"Welcome back, {st.session_state.user_id}!")
    
    # Company Selection with Search
    search_term=st.text_input("🔍 Search Company:", "")
    filtered_companies=[
        (ticker, name) for ticker,name in sorted(nifty50.items(),key=lambda x:x[1]) 
        if search_term.upper() in name.upper()
    ]
    
    if not filtered_companies:
        st.warning("No companies match your search!")
        return
        
    symbol=st.selectbox(
        "Select Company:", 
        [ticker for ticker,name in filtered_companies],
        format_func=lambda x: next(name for ticker,name in filtered_companies if ticker==x)
    )
    
    # Date Selection
    col1,col2=st.columns(2)
    with col1:
        period_mode=st.radio("Time Range:",["Preset","Custom"])
    with col2:
        if period_mode=="Preset":
            selected_period=st.selectbox("Period:",["1M","3M","6M","1Y","5Y"])
            period_days={"1M":30,"3M":90,"6M":180,"1Y":365,"5Y":5*365}[selected_period]
            start_date=date.today()-timedelta(days=period_days)
            end_date=date.today()
        else:
            start_date=st.date_input("Start Date",date.today()-timedelta(days=30))
            end_date=st.date_input("End Date",date.today())
            if start_date>end_date:
                st.error("End date must be after start date!")
                return
    
    # Data Fetching and Display
    try:
        data=yf.Ticker(symbol).history(
            start=start_date,
            end=end_date+timedelta(days=1),
            interval="1d"
        )
        
        if data.empty:
            st.warning("No data for selected period (may include non-trading days)")
            return
            
        st.success(f"Showing {nifty50[symbol]} from {start_date} to {end_date}")
        
        # Main Charts
        tab1,tab2,tab3=st.tabs(["Price Trend","Volume","Raw Data"])
        
        with tab1:
            st.subheader("Closing Price (₹)")
            st.line_chart(data.Close)
            
        with tab2:
            st.subheader("Trading Volume")
            st.bar_chart(data.Volume)
            
        with tab3:
            st.subheader("Raw Historical Data")
            st.dataframe(data[["Open","High","Low","Close","Volume"]].sort_index(ascending=False))
            
    except Exception as e:
        st.error(f"Failed to fetch data: {str(e)}")

# Main App Flow
def main():
    create_tables()
    
    if "user_id" not in st.session_state:
        signup_page()
    else:
        stock_analyzer()

if __name__=="__main__":
    main()
