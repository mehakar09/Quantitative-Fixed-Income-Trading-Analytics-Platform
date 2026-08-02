from sqlalchemy import create_engine, Column, String, Float, DateTime, Integer, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./trading.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Models
class BondData(Base):
    __tablename__ = "bond_data"
    
    id = Column(Integer, primary_key=True)
    ticker = Column(String, unique=True, index=True)
    issuer = Column(String)
    bond_type = Column(String)
    current_price = Column(Float)
    coupon_rate = Column(Float, default=0.0)
    yield_to_maturity = Column(Float, default=0.0)
    credit_rating = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True)
    alert_type = Column(String)
    bond_ticker = Column(String)
    signal = Column(String)  # BUY, SELL, NEUTRAL
    confidence = Column(Float)
    triggered_at = Column(DateTime, default=datetime.utcnow, index=True)
    acknowledged = Column(Boolean, default=False)

# Create tables
Base.metadata.create_all(engine)
print("✓ Database initialized")