from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class User(BaseModel):
    id: str = Field(..., description="Unique user identifier")
    name: str
    experience_level: str  # Beginner, Intermediate, Advanced
    created_at: datetime = Field(default_factory=datetime.now)

class Transaction(BaseModel):
    id: str
    user_id: str
    type: str  # BUY, SELL, DEPOSIT, WITHDRAW
    symbol: Optional[str] = None
    amount: float
    price_per_share: Optional[float] = None
    shares: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class Company(BaseModel):
    symbol: str
    name: str
    sector: str
    price: float
    description: Optional[str] = None
    volatility: float = 0.02  # Daily fluctuation range

class PortfolioItem(BaseModel):
    symbol: str
    quantity: int
    average_buy_price: float
    current_value: float
    profit_loss: float
    profit_loss_percent: float

class Portfolio(BaseModel):
    user_id: str
    balance: float
    holdings: List[PortfolioItem]
    total_invested: float
    total_value: float
    unrealized_pl: float
