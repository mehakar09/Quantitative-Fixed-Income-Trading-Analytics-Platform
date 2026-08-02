import pandas as pd
import numpy as np
from typing import List, Dict
from src.database import SessionLocal, BondData

class AnalyticsEngine:
    def __init__(self):
        self.session = SessionLocal()
    
    def calculate_credit_spread(self, corp_ytm: float, gov_ytm: float) -> float:
        """Credit spread = Corporate YTM - Government YTM (in basis points)"""
        return (corp_ytm - gov_ytm) * 100
    
    def get_all_bonds(self) -> List[Dict]:
        """Get latest bond data"""
        try:
            bonds = self.session.query(BondData).order_by(
                BondData.ticker,
                BondData.timestamp.desc()
            ).all()
            
            seen = set()
            unique_bonds = []
            for bond in bonds:
                if bond.ticker not in seen:
                    seen.add(bond.ticker)
                    unique_bonds.append({
                        "ticker": bond.ticker,
                        "issuer": bond.issuer,
                        "price": bond.current_price,
                        "coupon": bond.coupon_rate,
                        "rating": bond.credit_rating or "N/A"
                    })
            
            return unique_bonds
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def identify_opportunities(self) -> List[Dict]:
        """Find trading opportunities based on metrics"""
        bonds = self.get_all_bonds()
        opportunities = []
        
        for bond in bonds:
            score = 0
            signals = []
            
            # Signal 1: High coupon
            if bond["coupon"] > 5.0:
                score += 1
                signals.append("High yield")
            
            # Signal 2: Good rating
            if bond["rating"] in ["A", "BBB", "AA"]:
                score += 1
                signals.append("Good credit")
            
            if score >= 1:
                opportunities.append({
                    "ticker": bond["ticker"],
                    "action": "BUY",
                    "confidence": score / 2.0,
                    "signals": signals
                })
        
        return sorted(opportunities, key=lambda x: x["confidence"], reverse=True)