import json

VAULT_FILE = "app/storage/vault_transactions.json"


def load_vault():
    with open(VAULT_FILE, "r") as file:
        return json.load(file)


def save_vault(vault_data):
    with open(VAULT_FILE, "w") as file:
        json.dump(vault_data, file, indent=4)


def store_in_vault(transaction_record):
    vault_data = load_vault()
    vault_data.append(transaction_record)
    save_vault(vault_data)


def find_in_vault(transaction_id: str):
    vault_data = load_vault()

    for transaction in vault_data:
        if transaction["transaction_id"] == transaction_id:
            return transaction

    return None