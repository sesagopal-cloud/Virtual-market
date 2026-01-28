from models import User, Transaction, Portfolio
from typing import Dict

class BankService:
    def __init__(self):
        self.accounts: Dict[str, float] = {}  # user_id -> balance
        self.ledger: Dict[str, list[Transaction]] = {}

    def create_account(self, user_id: str, initial_deposit: float = 10000.0):
        if user_id in self.accounts:
            raise ValueError("Account already exists")
        self.accounts[user_id] = initial_deposit
        self.ledger[user_id] = []
        self._record_transaction(user_id, "DEPOSIT", initial_deposit)

    def deposit(self, user_id: str, amount: float):
        if user_id not in self.accounts:
            raise ValueError("Account not found")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.accounts[user_id] += amount
        self._record_transaction(user_id, "DEPOSIT", amount)

    def withdraw(self, user_id: str, amount: float):
        if user_id not in self.accounts:
            raise ValueError("Account not found")
        if self.accounts[user_id] < amount:
            raise ValueError("Insufficient funds")
        self.accounts[user_id] -= amount
        self._record_transaction(user_id, "WITHDRAW", amount)

    def get_balance(self, user_id: str) -> float:
        return self.accounts.get(user_id, 0.0)

    def _record_transaction(self, user_id: str, type: str, amount: float):
        tx = Transaction(
            id=f"tx_{len(self.ledger.get(user_id, [])) + 1}",
            user_id=user_id,
            type=type,
            amount=amount
        )
        if user_id not in self.ledger:
            self.ledger[user_id] = []
        self.ledger[user_id].append(tx)
