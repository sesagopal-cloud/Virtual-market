import random
from typing import List
from models import Company

class MarketEngine:
    def __init__(self):
        self.companies: List[Company] = [
            Company(symbol="TNV", name="TechNova", sector="Tech", price=150.0, volatility=0.02),
            Company(symbol="GNE", name="GreenEnergy", sector="Energy", price=45.0, volatility=0.03),
            Company(symbol="QHL", name="QuantumHealth", sector="Healthcare", price=89.0, volatility=0.015),
            Company(symbol="ADR", name="AutoDrive", sector="Auto", price=120.0, volatility=0.025),
            Company(symbol="FCP", name="FinCorps", sector="Finance", price=200.0, volatility=0.018),
        ]
        self.market_trend = "Neutral"  # Bullish, Bearish, Volatile

    def update_market(self):
        """Simulate one 'day' or 'tick' of market movement."""
        trending_factor = 0.0
        if self.market_trend == "Bullish":
            trending_factor = 0.005
        elif self.market_trend == "Bearish":
            trending_factor = -0.005

        for company in self.companies:
            # Random walk + trend bias
            change_percent = random.normalvariate(trending_factor, company.volatility)
            price_change = company.price * change_percent
            company.price += price_change
            
            # Ensure price doesn't go below 1.0
            if company.price < 1.0:
                company.price = 1.0
                
            company.price = round(company.price, 2)
            
    def set_trend(self, trend: str):
        self.market_trend = trend

    def get_market_snapshot(self):
        return {
            "trend": self.market_trend,
            "companies": [c.dict() for c in self.companies]
        }
