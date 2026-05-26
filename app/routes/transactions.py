from fastapi import APIRouter, HTTPException
from app.services.transaction_service import (
    create_secure_transaction,
    get_decrypted_transaction,
    unlock_transaction
)

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/create")
def create_transaction(data: dict):
    if "pin" not in data:
        raise HTTPException(status_code=400, detail="PIN is required")

    transaction = create_secure_transaction(data)

    return {
        "message": "Transaction encrypted and stored successfully.",
        "transaction": transaction
    }


@router.get("/{transaction_id}")
def view_transaction(transaction_id: str, authorized: bool = True):
    transaction = get_decrypted_transaction(transaction_id, authorized)

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if transaction["status"] == "blocked":
        raise HTTPException(status_code=403, detail=transaction["message"])

    return transaction


@router.post("/{transaction_id}/unlock")
def unlock_locked_transaction(
    transaction_id: str,
    admin_authorized: bool = False
):
    result = unlock_transaction(transaction_id, admin_authorized)

    if not result:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if result["status"] == "blocked":
        raise HTTPException(status_code=403, detail=result["message"])

    return result