import numpy as np
from scipy.optimize import minimize
import pandas as pd

class PortfolioOptimizer:
    """Modern Portfolio Theory - Efficient Frontier"""
    
    def __init__(self):
        # Bond correlation matrix (realistic)
        self.correlation_matrix = np.array([
            [1.00, 0.85, 0.80],  # HYG
            [0.85, 1.00, 0.88],  # JNK
            [0.80, 0.88, 1.00]   # HYLD
        ])
        
        # Bond expected returns (from ML predictions + historical)
        self.expected_returns = np.array([0.055, 0.053, 0.056])
        
        # Bond volatilities
        self.volatilities = np.array([0.08, 0.085, 0.082])
    
    def covariance_matrix(self):
        """Generate covariance matrix from correlations and volatilities"""
        D = np.diag(self.volatilities)
        return D @ self.correlation_matrix @ D
    
    def portfolio_performance(self, weights):
        """Calculate portfolio return and risk"""
        returns = np.sum(self.expected_returns * weights)
        cov = self.covariance_matrix()
        risk = np.sqrt(np.dot(weights, cov @ weights))
        sharpe = returns / risk if risk > 0 else 0
        
        return risk, returns, sharpe
    
    def negative_sharpe(self, weights):
        """Negative Sharpe for minimization"""
        return -self.portfolio_performance(weights)[2]
    
    def optimize_portfolio(self, risk_target=0.08):
        """Find optimal portfolio for target risk"""
        
        constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})
        bounds = tuple((0, 1) for _ in range(3))
        
        # Initial guess: equal weight
        initial_guess = np.array([1/3, 1/3, 1/3])
        
        # Maximize Sharpe ratio
        result = minimize(
            self.negative_sharpe,
            initial_guess,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        risk, returns, sharpe = self.portfolio_performance(optimal_weights)
        
        return {
            "weights": {
                "HYG": float(optimal_weights[0]),
                "JNK": float(optimal_weights[1]),
                "HYLD": float(optimal_weights[2])
            },
            "expected_return": float(returns),
            "portfolio_risk": float(risk),
            "sharpe_ratio": float(sharpe)
        }
    
    def efficient_frontier(self, num_portfolios=100):
        """Generate efficient frontier"""
        
        results = []
        target_returns = np.linspace(
            self.expected_returns.min(),
            self.expected_returns.max(),
            num_portfolios
        )
        
        for target_return in target_returns:
            constraints = [
                {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},
                {'type': 'eq', 'fun': lambda x: np.sum(self.expected_returns * x) - target_return}
            ]
            
            bounds = tuple((0, 1) for _ in range(3))
            initial_guess = np.array([1/3, 1/3, 1/3])
            
            result = minimize(
                lambda w: self.portfolio_performance(w)[0],
                initial_guess,
                method='SLSQP',
                bounds=bounds,
                constraints=constraints
            )
            
            if result.success:
                risk, ret, sharpe = self.portfolio_performance(result.x)
                results.append({
                    "risk": risk,
                    "return": ret,
                    "sharpe": sharpe
                })
        
        return results
    
    def risk_contribution(self, weights):
        """Marginal Risk Contribution - what drives portfolio risk"""
        
        cov = self.covariance_matrix()
        portfolio_vol = np.sqrt(np.dot(weights, cov @ weights))
        
        marginal_risk = cov @ weights
        risk_contribution = weights * marginal_risk / portfolio_vol
        
        return {
            "HYG": float(risk_contribution[0]),
            "JNK": float(risk_contribution[1]),
            "HYLD": float(risk_contribution[2]),
            "total": float(portfolio_vol)
        }