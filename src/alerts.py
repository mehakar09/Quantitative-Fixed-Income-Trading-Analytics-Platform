from datetime import datetime, timedelta
from typing import List, Dict
from src.database import SessionLocal, Alert
from src.analytics import AnalyticsEngine

class AlertSystem:
    def __init__(self):
        self.session = SessionLocal()
        self.analytics = AnalyticsEngine()
    
    def generate_alerts(self) -> List[Alert]:
        """Generate buy/sell alerts based on opportunities"""
        alerts = []
        opportunities = self.analytics.identify_opportunities()
        
        for opp in opportunities:
            if opp["confidence"] > 0.5:
                alert = Alert(
                    alert_type="OPPORTUNITY",
                    bond_ticker=opp["ticker"],
                    signal=opp["action"],
                    confidence=opp["confidence"],
                    triggered_at=datetime.utcnow()
                )
                self.session.add(alert)
                alerts.append(alert)
        
        self.session.commit()
        return alerts
    
    def get_active_alerts(self, hours: int = 24) -> List[Dict]:
        """Get unacknowledged alerts"""
        since = datetime.utcnow() - timedelta(hours=hours)
        alerts = self.session.query(Alert).filter(
            Alert.triggered_at >= since,
            Alert.acknowledged == False
        ).all()
        
        return [
            {
                "id": a.id,
                "type": a.alert_type,
                "bond": a.bond_ticker,
                "signal": a.signal,
                "confidence": a.confidence
            }
            for a in alerts
        ]
    
    def generate_daily_report(self) -> Dict:
        """Generate trading report"""
        opportunities = self.analytics.identify_opportunities()
        alerts = self.get_active_alerts()
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "top_opportunities": opportunities[:5],
            "active_alerts": len(alerts),
            "alerts": alerts[:10]
        }