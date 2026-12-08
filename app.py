import os
import secrets
from fastapi import Depends, FastAPI, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from storage import load_transactions, save_transactions

app = FastAPI(title="Finance Tracker API")

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)):
    expected_key = os.environ.get("FINANCE_API_KEY", "").strip()
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server API key not configured",
        )
    if not api_key or not secrets.compare_digest(api_key.strip(), expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
    return api_key


class Transaction(BaseModel):
    amount: float
    category: str
    type: str
    date: str


@app.get("/")
def root():
    return {"message": "Welcome to the Finance Tracker API!"}


@app.get("/transactions", dependencies=[Depends(verify_api_key)])
def get_transactions():
    transactions = load_transactions()
    return {"transactions": transactions}


@app.post("/transactions", dependencies=[Depends(verify_api_key)])
def add_transaction(transaction: Transaction):
    transactions = load_transactions()
    transactions.append(transaction.model_dump())
    save_transactions(transactions)
    return {"message": "Transaction added", "transaction": transaction}


@app.get("/summary", dependencies=[Depends(verify_api_key)])
def get_summary():
    transactions = load_transactions()
    total_income = sum(t["amount"] for t in transactions if t["type"] == "income")
    total_expense = sum(t["amount"] for t in transactions if t["type"] == "expense")
    balance = total_income - total_expense
    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
    }