import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./trading.db")
    FRED_API_KEY = os.getenv("FRED_API_KEY")
    DEBUG = os.getenv("DEBUG", False)
    
    SPREAD_ALERT_THRESHOLD = 50
    PRICE_CHANGE_THRESHOLD = 2
    HIGH_YIELD_SPREAD_THRESHOLD = 400
