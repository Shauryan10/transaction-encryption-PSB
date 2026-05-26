import hashlib
import json


def generate_integrity_hash(data: dict):
    data_string = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_string.encode()).hexdigest()


def verify_integrity_hash(data: dict, stored_hash: str):
    new_hash = generate_integrity_hash(data)
    return new_hash == stored_hash


def hash_pin(pin: str):
    return hashlib.sha256(pin.encode()).hexdigest()