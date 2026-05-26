from dotenv import load_dotenv
import os

load_dotenv()

ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
SECOND_ENCRYPTION_KEY = os.getenv("SECOND_ENCRYPTION_KEY")
SECURITY_LIMIT = float(os.getenv("SECURITY_LIMIT", 50000))

if not ENCRYPTION_KEY:
    raise ValueError("ENCRYPTION_KEY is missing in .env file")

if not SECOND_ENCRYPTION_KEY:
    raise ValueError("SECOND_ENCRYPTION_KEY is missing in .env file")