import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

class QuantitativeAnalytics:
    """Advanced bond analytics"""
    
    @staticmethod
    def calculate_duration(coupon: float, ytm: float, years: int, par: float = 100) -> float:
        """Macaulay duration - sensitivity to interest rate changes"""
        duration = 0
        pv_total = 0
        
        for t in range(1, years + 1):
            cf = coupon * par  # Annual coupon payment
            pv = cf / (1 + ytm) ** t
            pv_total += pv
            duration += (t * pv)
        
        # Final principal payment
        pv_principal = par / (1 + ytm) ** years
        pv_total += pv_principal
        duration += (years * pv_principal)
        
        return duration / pv_total

    @staticmethod
    def calculate_convexity(coupon: float, ytm: float, years: int, par: float = 100) -> float:
        """Convexity - second-order price sensitivity"""
        convexity = 0
        pv_total = 0
        
        for t in range(1, years + 1):
            cf = coupon * par
            pv = cf / (1 + ytm) ** t
            pv_total += pv
            convexity += (t * (t + 1) * pv)
        
        pv_principal = par / (1 + ytm) ** years
        pv_total += pv_principal
        convexity += (years * (years + 1) * pv_principal)
        
        return convexity / (pv_total * (1 + ytm) ** 2)

    @staticmethod
    def calculate_var(returns: pd.Series, confidence: float = 0.95) -> float:
        """Value at Risk - maximum expected loss"""
        return np.percentile(returns, (1 - confidence) * 100)

    @staticmethod
    def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.04) -> float:
        """Sharpe ratio - risk-adjusted return"""
        excess_return = returns.mean() - risk_free_rate
        std_dev = returns.std()
        return (excess_return / std_dev) * np.sqrt(252) if std_dev != 0 else 0

    @staticmethod
    def calculate_spread_zscore(spreads: pd.Series) -> float:
        """Z-score of current spread (anomaly detection)"""
        mean = spreads.mean()
        std = spreads.std()
        current = spreads.iloc[-1]
        return (current - mean) / std if std != 0 else 0

    @staticmethod
    def identify_relative_value_pairs(bonds: List[Dict]) -> List[Dict]:
        """Find pairs of bonds with relative value opportunity"""
        opportunities = []
        
        for i, bond1 in enumerate(bonds):
            for bond2 in bonds[i+1:]:
                # Both similar maturity, different ratings
                if abs(bond1["years_to_maturity"] - bond2["years_to_maturity"]) < 2:
                    spread_diff = bond1["spread_bps"] - bond2["spread_bps"]
                    
                    if abs(spread_diff) > 50:  # >50 bps is significant
                        opportunities.append({
                            "bond1": bond1["ticker"],
                            "bond2": bond2["ticker"],
                            "spread_difference_bps": spread_diff,
                            "action": "BUY" if spread_diff > 0 else "SELL",
                            "signal_strength": abs(spread_diff) / 100  # 0-1 score
                        })
        
        return sorted(opportunities, key=lambda x: x["signal_strength"], reverse=True)