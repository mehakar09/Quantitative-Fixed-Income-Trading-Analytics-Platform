import numpy as np
import pandas as pd
from typing import Dict, List

class StressTester:
    """Stress test bond portfolios under various scenarios"""
    
    def __init__(self):
        self.scenarios = self._define_scenarios()
    
    def _define_scenarios(self) -> Dict:
        """Define standard market stress scenarios"""
        return {
            "mild_rate_shock": {
                "name": "Mild Rate Shock (+50 bps)",
                "rate_change": 0.50,
                "spread_change": 0,
                "volatility_change": 1.2,
                "correlation_shift": 0.1
            },
            "severe_rate_shock": {
                "name": "Severe Rate Shock (+150 bps)",
                "rate_change": 1.50,
                "spread_change": 50,
                "volatility_change": 1.5,
                "correlation_shift": 0.2
            },
            "credit_crisis": {
                "name": "Credit Crisis (Spreads +300 bps)",
                "rate_change": -0.50,
                "spread_change": 300,
                "volatility_change": 2.0,
                "correlation_shift": 0.3
            },
            "recession": {
                "name": "Recession Scenario",
                "rate_change": -1.00,
                "spread_change": 200,
                "volatility_change": 1.8,
                "correlation_shift": 0.25
            },
            "stagflation": {
                "name": "Stagflation (High Rates + Wide Spreads)",
                "rate_change": 2.00,
                "spread_change": 150,
                "volatility_change": 2.5,
                "correlation_shift": 0.15
            }
        }
    
    def calculate_duration_impact(self, ytm: float, duration: float, rate_shock: float) -> float:
        """Calculate price impact from rate change"""
        # Price change ≈ -Duration × Rate Change
        # For convexity adjustment: add 0.5 × Convexity × Rate Change²
        
        price_change_pct = -duration * rate_shock
        convexity_adjustment = 0.5 * (duration ** 2 / 100) * (rate_shock ** 2)
        
        return price_change_pct + convexity_adjustment
    
    def calculate_spread_impact(self, spread_change: float, bond_type: str) -> float:
        """Calculate impact of credit spread widening"""
        
        # Higher yield bonds (high yield) more sensitive to spreads
        spread_sensitivity = {
            "HYG": 3.5,  # High yield corporate
            "JNK": 3.8,  # High yield spread
            "HYLD": 3.6  # Broad high yield
        }
        
        sensitivity = spread_sensitivity.get(bond_type, 3.5)
        
        # Spread impact ≈ Spread Duration × Spread Change
        return -sensitivity * (spread_change / 100)
    
    def run_scenario(self, portfolio: Dict[str, float], scenario_name: str) -> Dict:
        """
        Run stress scenario on portfolio
        
        portfolio: {"HYG": 100000, "JNK": 50000, ...}
        """
        
        if scenario_name not in self.scenarios:
            return {"error": f"Unknown scenario: {scenario_name}"}
        
        scenario = self.scenarios[scenario_name]
        
        results = {
            "scenario": scenario["name"],
            "assumptions": scenario,
            "positions": {},
            "summary": {}
        }
        
        total_value = sum(portfolio.values())
        total_loss = 0
        
        # Bond characteristics (for demo, using realistic values)
        bond_data = {
            "HYG": {"duration": 4.2, "ytm": 5.5, "type": "HYG"},
            "JNK": {"duration": 4.0, "ytm": 5.3, "type": "JNK"},
            "HYLD": {"duration": 4.3, "ytm": 5.6, "type": "HYLD"}
        }
        
        for ticker, position_value in portfolio.items():
            if ticker not in bond_data:
                continue
            
            data = bond_data[ticker]
            
            # Calculate impacts
            rate_impact = self.calculate_duration_impact(
                data["ytm"],
                data["duration"],
                scenario["rate_change"]
            )
            
            spread_impact = self.calculate_spread_impact(
                scenario["spread_change"],
                ticker
            )
            
            # Total impact
            total_impact = rate_impact + spread_impact
            loss = position_value * (total_impact / 100)
            
            results["positions"][ticker] = {
                "current_value": position_value,
                "rate_impact_pct": rate_impact,
                "spread_impact_pct": spread_impact,
                "total_impact_pct": total_impact,
                "loss": loss,
                "new_value": position_value + loss,
                "weight": position_value / total_value * 100
            }
            
            total_loss += loss
        
        # Summary metrics
        results["summary"] = {
            "total_portfolio_value": total_value,
            "total_loss": total_loss,
            "total_loss_pct": (total_loss / total_value) * 100,
            "ending_portfolio_value": total_value + total_loss,
            "max_loss_position": max(
                [v["loss"] for v in results["positions"].values()],
                default=0
            ),
            "impact_severity": self._classify_severity(total_loss / total_value)
        }
        
        return results
    
    def run_all_scenarios(self, portfolio: Dict[str, float]) -> Dict:
        """Run all scenarios on portfolio"""
        results = {}
        
        for scenario_name in self.scenarios.keys():
            results[scenario_name] = self.run_scenario(portfolio, scenario_name)
        
        # Find worst scenario
        worst_loss = min(
            [r["summary"]["total_loss"] for r in results.values()],
            default=0
        )
        
        return {
            "scenarios": results,
            "worst_case_loss": worst_loss,
            "worst_case_loss_pct": (worst_loss / sum(portfolio.values())) * 100,
            "timestamp": pd.Timestamp.now().isoformat()
        }
    
    def correlation_stress(self, portfolio: Dict[str, float]) -> Dict:
        """Analyze correlation breakdown under stress"""
        
        # Normal correlations (calm markets)
        normal_corr = np.array([
            [1.00, 0.85, 0.80],  # HYG
            [0.85, 1.00, 0.88],  # JNK
            [0.80, 0.88, 1.00]   # HYLD
        ])
        
        # Stressed correlations (crisis: everything moves together)
        stress_corr = np.array([
            [1.00, 0.95, 0.93],  # Higher correlations
            [0.95, 1.00, 0.96],
            [0.93, 0.96, 1.00]
        ])
        
        correlation_change = stress_corr - normal_corr
        
        return {
            "normal_correlations": normal_corr.tolist(),
            "stress_correlations": stress_corr.tolist(),
            "correlation_increase": correlation_change.tolist(),
            "insight": "Under stress, correlations increase → diversification breaks down → all positions hurt together"
        }
    
    def var_analysis(self, portfolio: Dict[str, float], confidence: float = 0.95) -> Dict:
        """Value at Risk (VaR) analysis"""
        
        # Simulate 1000 scenarios
        np.random.seed(42)
        num_simulations = 1000
        
        returns = []
        
        for _ in range(num_simulations):
            # Random scenario weights
            rate_shock = np.random.normal(0, 0.5)
            spread_shock = np.random.normal(0, 50)
            
            portfolio_return = 0
            total_value = sum(portfolio.values())
            
            for ticker in portfolio.keys():
                # Bond characteristics
                if ticker == "HYG":
                    duration, spread_sens = 4.2, 3.5
                elif ticker == "JNK":
                    duration, spread_sens = 4.0, 3.8
                else:
                    duration, spread_sens = 4.3, 3.6
                
                # Impact
                impact = (-duration * rate_shock) + (-spread_sens * (spread_shock / 100))
                position_return = (portfolio[ticker] / total_value) * (impact / 100)
                portfolio_return += position_return
            
            returns.append(portfolio_return)
        
        returns = np.array(returns)
        
        # Calculate VaR
        var_95 = np.percentile(returns, (1 - confidence) * 100)
        cvar_95 = returns[returns <= var_95].mean()
        
        return {
            "confidence_level": confidence,
            "var_95": float(var_95),
            "cvar_95": float(cvar_95),
            "interpretation": f"There is a {(1-confidence)*100:.0f}% chance of losing more than {abs(var_95)*100:.2f}% in a single day",
            "simulations": num_simulations,
            "distribution": {
                "mean": float(returns.mean()),
                "std": float(returns.std()),
                "worst": float(returns.min()),
                "best": float(returns.max())
            }
        }
    
    @staticmethod
    def _classify_severity(loss_pct: float) -> str:
        """Classify severity of losses"""
        if abs(loss_pct) < 0.01:
            return "Minimal"
        elif abs(loss_pct) < 0.05:
            return "Low"
        elif abs(loss_pct) < 0.10:
            return "Moderate"
        elif abs(loss_pct) < 0.20:
            return "High"
        else:
            return "Severe"