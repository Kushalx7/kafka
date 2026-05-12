import streamlit as st
import pandas as pd
import plotly.express as px
from pymongo import MongoClient
from app.utils.config import MONGO_URI, MONGO_DB, MONGO_COLLECTION

st.set_page_config(page_title="Stock Dashboard", layout="wide")
st.title("Real-Time Stock Market Dashboard")

client = MongoClient(MONGO_URI)
collection = client[MONGO_DB][MONGO_COLLECTION]

data = list(collection.find({}, {"_id": 0}))
df = pd.DataFrame(data)

if df.empty:
    st.warning("No live data available yet.")
else:
    st.subheader("Live Prices")
    st.dataframe(df.tail(20))

    if "timestamp" in df.columns and "price" in df.columns:
        fig = px.line(df, x="timestamp", y="price", color="symbol", title="Live Stock Prices")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Statistics")
    
    # Show basic statistics
    if not df.empty:
        st.write(df.describe())
