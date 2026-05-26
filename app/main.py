from fastapi import FastAPI
from app.routes.transactions import router as transaction_router

app = FastAPI(title="Transaction Encryption Module")

app.include_router(transaction_router)


@app.get("/")
def home():
    return {"message": "Transaction Encryption Module Running"}