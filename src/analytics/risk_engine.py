import numpy as np
import pandas as pd
from typing import Dict

class RiskEngine:
    """Portfolio risk calculations"""
    
    @staticmethod
    def calculate_portfolio_var(returns: pd.Series, confidence: float = 0.95) -> float:
        """Calculate portfolio VaR"""
        return np.percentile(returns, (1 - confidence) * 100)
    
    @staticmethod
    def calculate_cvar(returns: pd.Series, confidence: float = 0.95) -> float:
        """Conditional VaR (expected shortfall)"""
        var = np.percentile(returns, (1 - confidence) * 100)
        return returns[returns <= var].mean()
    
    @staticmethod
    def stress_test(portfolio_weights: Dict[str, float], 
                   spread_shock: float = 100) -> Dict:
        """Stress test portfolio to spread shock"""
        impact = {}
        
        for ticker, weight in portfolio_weights.items():
            # Spread shock of 100 bps typically = 2-3% price move
            price_impact = (spread_shock / 100) * 2.5 * weight
            impact[ticker] = price_impact
        
        total_impact = sum(impact.values())
        
        return {
            "stress_scenario": f"Spread +{spread_shock} bps",
            "impact_by_position": impact,
            "portfolio_impact_pct": total_impact
        }