from fastapi import APIRouter, HTTPException
import pandas as pd
from src.analytics.backtester import StrategyBacktester

router = APIRouter(prefix="/api/backtest", tags=["backtest"])

@router.post("/mean-reversion")
async def backtest_mean_reversion(window: int = 20, threshold: float = 2.0):
    """Backtest mean reversion strategy"""
    try:
        # Simulate price history
        import numpy as np
        dates = pd.date_range('2023-01-01', periods=365)
        prices = pd.Series(
            np.random.normal(100, 2, 365),
            index=dates,
            name='price'
        )
        
        backtester = StrategyBacktester()
        results = backtester.backtest_mean_reversion(prices, window, threshold)
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))