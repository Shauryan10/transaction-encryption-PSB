from cryptography.fernet import Fernet
from app.config import ENCRYPTION_KEY, SECOND_ENCRYPTION_KEY


cipher1 = Fernet(ENCRYPTION_KEY.encode())
cipher2 = Fernet(SECOND_ENCRYPTION_KEY.encode())


SENSITIVE_FIELDS = [
    "sender_account",
    "receiver_account",
    "amount",
    "description"
]


def encrypt_value(value):
    return cipher1.encrypt(str(value).encode()).decode()


def decrypt_value(encrypted_value):
    return cipher1.decrypt(encrypted_value.encode()).decode()


def double_encrypt_value(value):
    first_layer = cipher1.encrypt(str(value).encode()).decode()
    second_layer = cipher2.encrypt(first_layer.encode()).decode()
    return second_layer


def double_decrypt_value(encrypted_value):
    first_layer_removed = cipher2.decrypt(encrypted_value.encode()).decode()
    original_value = cipher1.decrypt(first_layer_removed.encode()).decode()
    return original_value


def encrypt_transaction(transaction_data: dict, risk_level: str):
    encrypted_data = {}

    for field, value in transaction_data.items():
        if field in SENSITIVE_FIELDS:
            if risk_level == "high":
                encrypted_data[field] = double_encrypt_value(value)
            else:
                encrypted_data[field] = encrypt_value(value)
        else:
            encrypted_data[field] = value

    return encrypted_data


def decrypt_transaction(encrypted_data: dict, risk_level: str):
    decrypted_data = {}

    for field, value in encrypted_data.items():
        if field in SENSITIVE_FIELDS:
            if risk_level == "high":
                decrypted_data[field] = double_decrypt_value(value)
            else:
                decrypted_data[field] = decrypt_value(value)
        else:
            decrypted_data[field] = value

    return decrypted_data