import pytest
import pandas as pd
from src.analytics.quantitative import QuantitativeAnalytics

class TestQuantitativeAnalytics:
    
    def test_duration_calculation(self):
        duration = QuantitativeAnalytics.calculate_duration(
            coupon=4.0,
            ytm=4.0,
            years=5
        )
        assert duration > 0
        assert duration < 10
    
    def test_sharpe_ratio(self):
        returns = pd.Series([0.01, -0.02, 0.015, 0.02, -0.01])
        sharpe = QuantitativeAnalytics.calculate_sharpe_ratio(returns)
        assert sharpe is not None
    
    def test_var_calculation(self):
        returns = pd.Series([0.001 * i for i in range(100)])
        var = QuantitativeAnalytics.calculate_var(returns, 0.95)
        assert var < 0