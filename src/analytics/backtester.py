import pandas as pd
import numpy as np
from typing import Dict, List

class StrategyBacktester:
    """Backtest trading strategies"""
    
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.trades = []
        self.portfolio_values = [initial_capital]
    
    def backtest_mean_reversion(self, 
                                price_history: pd.DataFrame,
                                window: int = 20,
                                threshold: float = 2.0) -> Dict:
        """
        Mean reversion strategy: 
        - BUY when price < (MA - 2*STD)
        - SELL when price > (MA + 2*STD)
        """
        cash = self.initial_capital
        position = 0
        
        for i in range(window, len(price_history)):
            prices = price_history.iloc[i-window:i]
            ma = prices.mean()
            std = prices.std()
            current_price = price_history.iloc[i]
            
            # BUY signal
            if current_price < (ma - threshold * std) and cash > 0:
                shares = cash / current_price
                position += shares
                cash = 0
                self.trades.append({"type": "BUY", "price": current_price})
            
            # SELL signal
            elif current_price > (ma + threshold * std) and position > 0:
                cash = position * current_price
                position = 0
                self.trades.append({"type": "SELL", "price": current_price})
            
            # Update portfolio value
            portfolio_value = cash + (position * current_price)
            self.portfolio_values.append(portfolio_value)
        
        # Close position at end
        if position > 0:
            cash = position * price_history.iloc[-1]
            portfolio_value = cash
        
        # Calculate metrics
        total_return = (portfolio_value - self.initial_capital) / self.initial_capital * 100
        max_drawdown = (min(self.portfolio_values) - self.initial_capital) / self.initial_capital * 100
        sharpe = np.mean(np.diff(self.portfolio_values)) / (np.std(np.diff(self.portfolio_values)) + 1e-6)
        
        return {
            "total_return_pct": total_return,
            "final_portfolio_value": portfolio_value,
            "max_drawdown_pct": max_drawdown,
            "sharpe_ratio": sharpe,
            "num_trades": len(self.trades),
            "win_rate": self._calculate_win_rate()
        }
    
    def _calculate_win_rate(self) -> float:
        """Calculate percentage of profitable trades"""
        if len(self.trades) < 2:
            return 0.0
        
        wins = 0
        for i in range(0, len(self.trades) - 1, 2):
            if self.trades[i]["type"] == "BUY" and self.trades[i+1]["type"] == "SELL":
                if self.trades[i+1]["price"] > self.trades[i]["price"]:
                    wins += 1
        
        return (wins / (len(self.trades) / 2)) * 100 if len(self.trades) > 1 else 0