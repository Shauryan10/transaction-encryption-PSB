from pydantic import BaseModel


class TransactionCreate(BaseModel):
    sender_account: str
    receiver_account: str
    amount: float
    description: str
    pin: str


class TransactionEncrypted(BaseModel):
    sender_account: str
    receiver_account: str
    amount: str
    description: str