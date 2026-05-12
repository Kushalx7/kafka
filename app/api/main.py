from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

app = FastAPI(title="Stock Market API")

class StockResponse(BaseModel):
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    close: Optional[float] = None

@app.get("/")
def root():
    return {"message": "Stock Market Data Engineering Platform API"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/stocks/{symbol}")
def get_stock(symbol: str):
    return {
        "symbol": symbol.upper(),
        "message": "Use this endpoint with database integration or live feed"
    }
