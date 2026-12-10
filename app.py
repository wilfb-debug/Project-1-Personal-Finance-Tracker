import json
import logging
import os
import secrets
import time
from fastapi import Depends, FastAPI, HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from storage import load_transactions, save_transactions

# Structured JSON logger for Google Cloud Logging
logger = logging.getLogger("finance-tracker-api")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)


def log_event(severity: str, message: str, **fields):
    payload = {"severity": severity, "message": message, **fields}
    logger.info(json.dumps(payload))


app = FastAPI(title="Finance Tracker API")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    log_event(
        "INFO",
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)):
    expected_key = os.environ.get("FINANCE_API_KEY", "").strip()
    if not expected_key:
        log_event("ERROR", "Server API key not configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server API key not configured",
        )
    if not api_key or not secrets.compare_digest(api_key.strip(), expected_key):
        log_event("WARNING", "Rejected request with invalid or missing API key")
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


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "finance-tracker-api"}


@app.get("/transactions", dependencies=[Depends(verify_api_key)])
def get_transactions():
    transactions = load_transactions()
    return {"transactions": transactions}


@app.post("/transactions", dependencies=[Depends(verify_api_key)])
def add_transaction(transaction: Transaction):
    transactions = load_transactions()
    transactions.append(transaction.model_dump())
    save_transactions(transactions)
    log_event("INFO", "transaction_added", category=transaction.category, type=transaction.type)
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
