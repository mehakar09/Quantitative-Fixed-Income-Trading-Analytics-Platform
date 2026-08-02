from datetime import datetime
from typing import Dict, List

class AlertEngine:
    """Real-time alert system for portfolio monitoring"""
    
    def __init__(self):
        self.alerts = []
        self.thresholds = {
            "spread_widening": 50,  # bps
            "rate_shock": 0.50,     # %
            "portfolio_loss": 0.05  # 5%
        }
    
    def check_spread_alert(self, current_spread: float, previous_spread: float) -> Dict:
        """Alert if spreads widen significantly"""
        change = current_spread - previous_spread
        
        if change > self.thresholds["spread_widening"]:
            return {
                "type": "SPREAD_WIDENING",
                "severity": "HIGH" if change > 100 else "MEDIUM",
                "message": f"Credit spreads widened {change:.0f} bps",
                "action": "Consider reducing high-yield exposure"
            }
        return None
    
    def check_rate_alert(self, current_rate: float, previous_rate: float) -> Dict:
        """Alert if rates spike"""
        change = current_rate - previous_rate
        
        if abs(change) > self.thresholds["rate_shock"]:
            direction = "UP" if change > 0 else "DOWN"
            return {
                "type": "RATE_SHOCK",
                "severity": "HIGH",
                "message": f"10Y Treasury {direction} {abs(change):.2f}%",
                "action": "Bond prices impacted - review duration risk"
            }
        return None
    
    def portfolio_alert(self, portfolio_loss_pct: float) -> Dict:
        """Alert on portfolio P&L"""
        if portfolio_loss_pct < -self.thresholds["portfolio_loss"]:
            return {
                "type": "PORTFOLIO_LOSS",
                "severity": "CRITICAL",
                "message": f"Portfolio down {abs(portfolio_loss_pct)*100:.2f}%",
                "action": "Immediate review needed - check correlation breakdown"
            }
        return None
    
    def generate_alerts(self, market_data: Dict) -> List[Dict]:
        """Generate all alerts"""
        alerts = []
        
        # Check alerts
        spread_alert = self.check_spread_alert(300, 270)  # Example
        rate_alert = self.check_rate_alert(4.5, 4.0)
        portfolio_alert = self.portfolio_alert(-0.03)
        
        for alert in [spread_alert, rate_alert, portfolio_alert]:
            if alert:
                alert["timestamp"] = datetime.utcnow().isoformat()
                alerts.append(alert)
        
        return alerts