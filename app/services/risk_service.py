from app.config import SECURITY_LIMIT


def check_transaction_risk(amount: float, user_security_limit=None):
    limit = user_security_limit if user_security_limit else SECURITY_LIMIT

    if amount >= float(limit):
        return "high"

    return "normal"