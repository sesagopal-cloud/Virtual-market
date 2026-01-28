from models import User, Portfolio, PortfolioItem
from typing import Dict, List

class PortfolioService:
    def __init__(self):
        # user_id -> Portfolio
        self.portfolios: Dict[str, Portfolio] = {}

    def get_portfolio(self, user_id: str) -> Portfolio:
        if user_id not in self.portfolios:
            # Create empty portfolio if not exists (for now)
            self.portfolios[user_id] = Portfolio(
                user_id=user_id,
                balance=0.0,
                holdings=[],
                total_invested=0.0,
                total_value=0.0,
                unrealized_pl=0.0
            )
        return self.portfolios[user_id]

    def update_holdings(self, user_id: str, symbol: str, quantity: int, price: float, type: str):
        portfolio = self.get_portfolio(user_id)
        
        if type == "BUY":
            # Check if holding exists
            existing_holding = next((h for h in portfolio.holdings if h.symbol == symbol), None)
            if existing_holding:
                total_cost = (existing_holding.average_buy_price * existing_holding.quantity) + (price * quantity)
                existing_holding.quantity += quantity
                existing_holding.average_buy_price = total_cost / existing_holding.quantity
            else:
                new_holding = PortfolioItem(
                    symbol=symbol,
                    quantity=quantity,
                    average_buy_price=price,
                    current_value=price * quantity,
                    profit_loss=0.0,
                    profit_loss_percent=0.0
                )
                portfolio.holdings.append(new_holding)
            
            portfolio.balance -= (price * quantity)
            portfolio.total_invested += (price * quantity)

        elif type == "SELL":
            existing_holding = next((h for h in portfolio.holdings if h.symbol == symbol), None)
            if not existing_holding or existing_holding.quantity < quantity:
                raise ValueError("Not enough shares to sell")
            
            existing_holding.quantity -= quantity
            portfolio.balance += (price * quantity)
            # Reduce total invested strictly by proportional cost basis? Or keep it simple?
            # Simple approach: reduce total invested by avg_cost * quantity sold
            cost_basis_sold = existing_holding.average_buy_price * quantity
            portfolio.total_invested -= cost_basis_sold
            
            if existing_holding.quantity == 0:
                portfolio.holdings.remove(existing_holding)

        self._recalculate_portfolio_value(portfolio)

    def _recalculate_portfolio_value(self, portfolio: Portfolio):
        # dependent on current market prices - passed in or updated separately
        pass
