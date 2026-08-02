import numpy as np
import pandas as pd
from datetime import datetime, timedelta

class HistoricalDataGenerator:
    """Generate realistic historical bond price data for training"""
    
    @staticmethod
    def generate_bond_prices(ticker: str, days: int = 252) -> pd.Series:
        """Generate 1 year of realistic bond price data"""
        
        # Base prices
        base_prices = {
            "HYG": 95.0,
            "JNK": 94.5,
            "HYLD": 96.0
        }
        
        base_price = base_prices.get(ticker, 95.0)
        
        # Generate realistic price movements
        np.random.seed(hash(ticker) % 2**32)
        
        # Mean reversion with drift
        mu = 0.0001  # Small daily drift
        sigma = 0.015  # Daily volatility
        
        prices = [base_price]
        
        for _ in range(days - 1):
            # Random walk with mean reversion
            random_shock = np.random.normal(mu, sigma)
            mean_reversion = 0.01 * (base_price - prices[-1]) / base_price
            price_change = random_shock + mean_reversion
            
            new_price = prices[-1] * (1 + price_change)
            # Keep prices realistic (between 80-105)
            new_price = max(80, min(105, new_price))
            prices.append(new_price)
        
        # Create datetime index
        dates = pd.date_range(
            end=datetime.now(),
            periods=len(prices),
            freq='D'
        )
        
        return pd.Series(prices, index=dates, name=ticker)
    
    @staticmethod
    def generate_all_bonds(days: int = 252) -> dict:
        """Generate data for all ETFs"""
        tickers = ["HYG", "JNK", "HYLD"]
        
        data = {}
        for ticker in tickers:
            data[ticker] = HistoricalDataGenerator.generate_bond_prices(ticker, days)
        
        return data