import json
import uuid
from datetime import datetime

from app.services.encryption_service import encrypt_transaction, decrypt_transaction
from app.services.risk_service import check_transaction_risk
from app.services.hash_service import (
    generate_integrity_hash,
    verify_integrity_hash,
    hash_pin
)
from app.services.vault_service import store_in_vault, find_in_vault

STORAGE_FILE = "app/storage/transactions.json"
MAX_FAILED_ATTEMPTS = 3


def load_transactions():
    with open(STORAGE_FILE, "r") as file:
        return json.load(file)


def save_transactions(transactions):
    with open(STORAGE_FILE, "w") as file:
        json.dump(transactions, file, indent=4)


def create_secure_transaction(data: dict):
    amount = float(data.get("amount", 0))
    pin = data.get("pin")
    user_security_limit = data.get("security_limit")

    data_without_pin = data.copy()
    data_without_pin.pop("pin", None)
    data_without_pin.pop("security_limit", None)

    risk_level = check_transaction_risk(amount, user_security_limit)

    encrypted_transaction = encrypt_transaction(data_without_pin, risk_level)
    integrity_hash = generate_integrity_hash(encrypted_transaction)
    pin_hash = hash_pin(pin)

    transaction_record = {
        "transaction_id": str(uuid.uuid4()),
        "created_at": datetime.now().isoformat(),
        "risk_level": risk_level,
        "security_limit": user_security_limit if user_security_limit else "default",
        "storage_type": "vault" if risk_level == "high" else "standard",
        "failed_attempts": 0,
        "locked": False,
        "encrypted_transaction": encrypted_transaction,
        "integrity_hash": integrity_hash,
        "pin_hash": pin_hash
    }

    if risk_level == "high":
        store_in_vault(transaction_record)
    else:
        transactions = load_transactions()
        transactions.append(transaction_record)
        save_transactions(transactions)

    return transaction_record


def find_transaction(transaction_id: str):
    transactions = load_transactions()

    for transaction in transactions:
        if transaction["transaction_id"] == transaction_id:
            return transaction, "standard"

    vault_transaction = find_in_vault(transaction_id)

    if vault_transaction:
        return vault_transaction, "vault"

    return None, None


def update_transaction_record(updated_transaction, storage_type):
    if storage_type == "standard":
        transactions = load_transactions()

        for index, transaction in enumerate(transactions):
            if transaction["transaction_id"] == updated_transaction["transaction_id"]:
                transactions[index] = updated_transaction
                break

        save_transactions(transactions)

    elif storage_type == "vault":
        from app.services.vault_service import load_vault, save_vault

        vault_data = load_vault()

        for index, transaction in enumerate(vault_data):
            if transaction["transaction_id"] == updated_transaction["transaction_id"]:
                vault_data[index] = updated_transaction
                break

        save_vault(vault_data)


def record_failed_attempt(transaction, storage_type):
    transaction["failed_attempts"] += 1

    if transaction["failed_attempts"] >= MAX_FAILED_ATTEMPTS:
        transaction["locked"] = True

    update_transaction_record(transaction, storage_type)


def get_decrypted_transaction(transaction_id: str, authorized: bool):
    transaction, storage_type = find_transaction(transaction_id)

    if not transaction:
        return None

    if transaction.get("locked"):
        return {
            "status": "blocked",
            "message": "Transaction is locked due to repeated failed access attempts."
        }

    if not authorized:
        record_failed_attempt(transaction, storage_type)

        return {
            "status": "blocked",
            "message": "Unauthorized access. Decryption denied."
        }

    encrypted_data = transaction["encrypted_transaction"]
    stored_hash = transaction["integrity_hash"]
    risk_level = transaction["risk_level"]

    if not verify_integrity_hash(encrypted_data, stored_hash):
        record_failed_attempt(transaction, storage_type)

        return {
            "status": "blocked",
            "message": "Hash mismatch detected. Decryption blocked."
        }

    decrypted_data = decrypt_transaction(encrypted_data, risk_level)

    return {
        "status": "success",
        "message": "Authorization and hash verified. Decryption allowed.",
        "transaction_id": transaction_id,
        "risk_level": risk_level,
        "security_limit": transaction["security_limit"],
        "storage_type": transaction["storage_type"],
        "failed_attempts": transaction["failed_attempts"],
        "decrypted_transaction": decrypted_data
    }


def unlock_transaction(transaction_id: str, admin_authorized: bool):
    if not admin_authorized:
        return {
            "status": "blocked",
            "message": "Admin authorization required."
        }

    transaction, storage_type = find_transaction(transaction_id)

    if not transaction:
        return None

    transaction["failed_attempts"] = 0
    transaction["locked"] = False

    update_transaction_record(transaction, storage_type)

    return {
        "status": "success",
        "message": "Transaction unlocked successfully.",
        "transaction_id": transaction_id
    }