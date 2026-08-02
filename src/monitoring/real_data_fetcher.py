import requests
import pandas as pd
from datetime import datetime

class RealDataMonitor:
    """Fetch real Treasury rates and bond data"""
    
    def get_treasury_rates(self):
        """Get real US Treasury yields from FRED"""
        try:
            import os
            fred_key = os.getenv("FRED_API_KEY")
            
            rates = {}
            series = {"2Y": "DGS2", "10Y": "DGS10", "30Y": "DGS30"}
            
            for name, series_id in series.items():
                url = f"https://api.stlouisfed.org/fred/series/observations"
                params = {
                    "series_id": series_id,
                    "api_key": fred_key,
                    "limit": 1,
                    "sort_order": "desc"
                }
                resp = requests.get(url, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get("observations"):
                        rates[name] = float(data["observations"][0]["value"])
            
            return rates
        except:
            return {}
    
    def get_credit_spreads(self):
        """High-yield spreads (using FRED option-adjusted spread data)"""
        try:
            import os
            fred_key = os.getenv("FRED_API_KEY")
            
            # HY OAS (Option-Adjusted Spread)
            url = f"https://api.stlouisfed.org/fred/series/observations"
            params = {
                "series_id": "BAMLH0A0HYM2",  # ICE BofA US High Yield OAS
                "api_key": fred_key,
                "limit": 1,
                "sort_order": "desc"
            }
            
            resp = requests.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("observations"):
                    spread = float(data["observations"][0]["value"])
                    return {"HY_OAS": spread}
            
            return {}
        except:
            return {}
    
    def monitoring_dashboard(self):
        """Real-time monitoring data"""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "treasury_rates": self.get_treasury_rates(),
            "credit_spreads": self.get_credit_spreads()
        }