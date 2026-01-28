from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import asyncio

# Service Imports
from services.market import MarketEngine
from services.bank import BankService
from services.portfolio import PortfolioService
from models import User, Transaction, Company, Portfolio

app = FastAPI(title="Virtual Stock Market API")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Service Initialization ---
market_engine = MarketEngine()
bank_service = BankService()
portfolio_service = PortfolioService()

# Create a default demo user
DEMO_USER_ID = "user_123"
bank_service.create_account(DEMO_USER_ID, initial_deposit=10000.0)

# --- Routes ---

@app.get("/")
def read_root():
    return {"message": "Welcome to the Virtual Stock Market Simulator API"}

@app.get("/market/status")
def get_market_status():
    """Returns the current state of the market (companies and trends)."""
    # Optional: Trigger a market tick on every view or via a separate process
    # market_engine.update_market() 
    return market_engine.get_market_snapshot()

@app.post("/market/tick")
def trigger_market_tick():
    """Manually triggers a market update (price movement)."""
    market_engine.update_market()
    return {"message": "Market updated", "snapshot": market_engine.get_market_snapshot()}

@app.get("/user/portfolio")
def get_portfolio(user_id: str = DEMO_USER_ID):
    """Get the user's portfolio and current bank balance."""
    # 1. Get Bank Balance
    balance = bank_service.get_balance(user_id)
    
    # 2. Get Portfolio Holdings
    portfolio = portfolio_service.get_portfolio(user_id)
    
    # Sync balance just in case, though they are managed separately currently
    # In a real app, bank and portfolio might be more tightly coupled or bank is just cash
    portfolio.balance = balance 
    
    return portfolio

@app.post("/trade/buy")
def buy_stock(symbol: str, quantity: int, user_id: str = DEMO_USER_ID):
    # 1. Validate Company
    company = next((c for c in market_engine.companies if c.symbol == symbol), None)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
        
    cost = company.price * quantity
    
    # 2. Check Funds
    try:
        bank_service.withdraw(user_id, cost)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    # 3. Add to Portfolio
    portfolio_service.update_holdings(user_id, symbol, quantity, company.price, "BUY")
    
    return {
        "message": f"Bought {quantity} shares of {symbol}", 
        "cost": cost,
        "remaining_balance": bank_service.get_balance(user_id)
    }

@app.post("/trade/sell")
def sell_stock(symbol: str, quantity: int, user_id: str = DEMO_USER_ID):
    # 1. Validate Company
    company = next((c for c in market_engine.companies if c.symbol == symbol), None)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
        
    # 2. Sell from Portfolio
    try:
        portfolio_service.update_holdings(user_id, symbol, quantity, company.price, "SELL")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    # 3. Add Funds
    sale_value = company.price * quantity
    bank_service.deposit(user_id, sale_value)
    
    return {
        "message": f"Sold {quantity} shares of {symbol}", 
        "sale_value": sale_value,
        "remaining_balance": bank_service.get_balance(user_id)
    }
