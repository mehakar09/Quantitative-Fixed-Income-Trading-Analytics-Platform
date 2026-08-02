import yfinance as yf
import requests
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from database import SessionLocal, BondData

load_dotenv()

class DataFetcher:
    def __init__(self):
        self.session = SessionLocal()
        self.fred_api_key = os.getenv("FRED_API_KEY")
    
    def fetch_treasury_rates(self) -> Dict[str, float]:
        """Fetch US Treasury rates from FRED"""
        try:
            base_url = "https://api.stlouisfed.org/fred/series/observations"
            rates = {}
            series_ids = {"2Y": "DGS2", "10Y": "DGS10", "30Y": "DGS30"}
            
            for maturity, series_id in series_ids.items():
                params = {
                    "series_id": series_id,
                    "api_key": self.fred_api_key,
                    "limit": 1,
                    "sort_order": "desc"
                }
                response = requests.get(base_url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("observations"):
                        rates[maturity] = float(data["observations"][0]["value"])
            
            print(f"✓ Treasury rates: {rates}")
            return rates
        except Exception as e:
            print(f"✗ Treasury fetch error: {e}")
            return {}
    
    def fetch_bond_etfs(self) -> List[Dict]:
        """Fetch high-yield bond ETF data"""
        try:
            etfs = {
                "HYG": "iShares High Yield Corporate Bond",
                "JNK": "SPDR High Yield Bond ETF",
                "HYLD": "iShares Broad USD High Yield Corporate Bond"
            }
            
            bonds = []
            for ticker, name in etfs.items():
                data = yf.Ticker(ticker)
                hist = data.history(period="1y")
                
                if not hist.empty:
                    price = float(hist['Close'].iloc[-1])
                    bonds.append({
                        "ticker": ticker,
                        "issuer": name,
                        "bond_type": "High Yield Corporate",
                        "current_price": price,
                        "coupon_rate": 5.5,  # Average high-yield coupon
                        "timestamp": datetime.utcnow()
                    })
            
            print(f"✓ Fetched {len(bonds)} bonds")
            return bonds
        except Exception as e:
            print(f"✗ Bond fetch error: {e}")
            return []
    
    def save_bonds(self, bonds: List[Dict]):
        """Save bonds to database"""
        try:
            for bond in bonds:
                record = BondData(
                    ticker=bond["ticker"],
                    issuer=bond["issuer"],
                    bond_type=bond["bond_type"],
                    current_price=bond["current_price"],
                    coupon_rate=bond["coupon_rate"],
                    timestamp=bond["timestamp"]
                )
                self.session.add(record)
            self.session.commit()
            print(f"✓ Saved {len(bonds)} to database")
        except Exception as e:
            self.session.rollback()
            print(f"✗ Database error: {e}")