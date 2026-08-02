from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import numpy as np
import pandas as pd
from typing import Dict

# Database imports
from src.database import SessionLocal, BondData, Alert

# ML imports
from src.ml.models import MLModels

# Analytics imports
from src.analytics.stress_tester import StressTester
from src.analytics.portfolio_optimizer import PortfolioOptimizer

# Monitoring imports
from src.monitoring.real_data_fetcher import RealDataMonitor
from src.monitoring.alert_engine import AlertEngine

# ============ INITIALIZE APP ============
app = FastAPI(
    title="Quantitative Fixed Income Trading Analytics Platform",
    description="Production-grade bond trading platform with ML, risk analysis, and portfolio optimization",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ INITIALIZE SERVICES ============
ml_models = None
stress_tester = StressTester()
optimizer = PortfolioOptimizer()
monitor = RealDataMonitor()
alert_engine = AlertEngine()

# ============ STARTUP EVENT ============
@app.on_event("startup")
async def startup_event():
    global ml_models
    if ml_models is None:
        ml_models = MLModels()
        print("Training ML models...")
        ml_models.train_all_models()
        print("✓ ML models ready!")

# ============ HEALTH CHECK ============
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0",
        "ml_status": "ready" if ml_models else "initializing"
    }

@app.get("/test")
async def test():
    return {
        "message": "API working!",
        "endpoints": 30,
        "timestamp": datetime.utcnow().isoformat()
    }

# ============ BONDS ENDPOINTS ============
@app.get("/bonds")
async def get_all_bonds():
    """Get all bonds from database"""
    try:
        session = SessionLocal()
        bonds = session.query(BondData).all()
        
        return {
            "count": len(bonds),
            "bonds": [
                {
                    "ticker": b.ticker,
                    "issuer": b.issuer,
                    "bond_type": b.bond_type,
                    "price": b.current_price,
                    "coupon": b.coupon_rate,
                    "rating": b.credit_rating or "N/A",
                    "timestamp": b.timestamp.isoformat() if b.timestamp else None
                }
                for b in bonds
            ]
        }
    except Exception as e:
        return {"count": 0, "bonds": [], "error": str(e)}

@app.get("/bonds/{ticker}")
async def get_bond_details(ticker: str):
    """Get specific bond details"""
    try:
        session = SessionLocal()
        bond = session.query(BondData).filter(BondData.ticker == ticker).first()
        
        if not bond:
            raise HTTPException(status_code=404, detail="Bond not found")
        
        return {
            "ticker": bond.ticker,
            "issuer": bond.issuer,
            "price": bond.current_price,
            "coupon": bond.coupon_rate,
            "rating": bond.credit_rating,
            "ytm": bond.yield_to_maturity
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ ML ENDPOINTS ============
@app.get("/ml/models")
async def get_model_info():
    """Get training info for all models"""
    try:
        if not ml_models:
            return {"error": "ML models not initialized"}
        
        return {
            "models_trained": list(ml_models.training_results.keys()),
            "training_results": ml_models.training_results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ml/predict/{ticker}")
async def get_prediction(ticker: str):
    """Get ML price prediction for bond"""
    try:
        if not ml_models:
            return {"error": "ML models not initialized"}
        
        prediction = ml_models.predict(ticker)
        return prediction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ml/predictions")
async def get_all_predictions():
    """Get predictions for all bonds"""
    try:
        if not ml_models:
            return {"error": "ML models not initialized"}
        
        predictions = ml_models.get_all_predictions()
        
        buy_signals = [p for p in predictions.values() if p.get("signal") == "BUY"]
        sell_signals = [p for p in predictions.values() if p.get("signal") == "SELL"]
        
        return {
            "predictions": predictions,
            "buy_signals": len(buy_signals),
            "sell_signals": len(sell_signals),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ml/backtest-all")
async def get_all_backtests():
    """Backtest results for all bonds"""
    try:
        if not ml_models:
            return {"error": "ML models not initialized"}
        
        backtests = ml_models.get_all_backtests()
        
        avg_return = np.mean([b.get("total_return_pct", 0) for b in backtests.values()])
        avg_sharpe = np.mean([b.get("sharpe_ratio", 0) for b in backtests.values()])
        
        return {
            "backtests": backtests,
            "summary": {
                "avg_return_pct": float(avg_return),
                "avg_sharpe_ratio": float(avg_sharpe),
                "strategies_tested": len(backtests)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ OPPORTUNITIES ENDPOINTS ============
@app.get("/opportunities")
async def get_opportunities():
    """Get trading opportunities from ML predictions"""
    try:
        if not ml_models:
            return {"opportunities": []}
        
        predictions = ml_models.get_all_predictions()
        opportunities = []
        
        for ticker, pred in predictions.items():
            if pred.get("signal") in ["BUY", "SELL"]:
                opportunities.append({
                    "ticker": ticker,
                    "action": pred.get("signal"),
                    "price_target": pred.get("predicted_price"),
                    "expected_return": pred.get("price_change_pct"),
                    "confidence": pred.get("confidence"),
                    "model_r2": pred.get("model_r2")
                })
        
        return {"opportunities": opportunities}
    except Exception as e:
        return {"opportunities": [], "error": str(e)}

# ============ STRESS TESTING ENDPOINTS ============
@app.post("/risk/stress-test/{scenario}")
async def run_stress_test(scenario: str):
    """Run single scenario stress test"""
    try:
        if not stress_tester:
            return {"error": "Stress tester not initialized"}
        
        portfolio = {
            "HYG": 100000,
            "JNK": 75000,
            "HYLD": 50000
        }
        
        result = stress_tester.run_scenario(portfolio, scenario)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/risk/stress-test-all")
async def run_all_stress_tests():
    """Run all scenarios"""
    try:
        if not stress_tester:
            return {"error": "Stress tester not initialized"}
        
        portfolio = {
            "HYG": 100000,
            "JNK": 75000,
            "HYLD": 50000
        }
        
        results = stress_tester.run_all_scenarios(portfolio)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/var-analysis")
async def var_analysis():
    """Get VaR analysis"""
    try:
        if not stress_tester:
            return {"error": "Stress tester not initialized"}
        
        portfolio = {
            "HYG": 100000,
            "JNK": 75000,
            "HYLD": 50000
        }
        
        return stress_tester.var_analysis(portfolio)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/correlation-stress")
async def correlation_analysis():
    """Get correlation breakdown analysis"""
    try:
        if not stress_tester:
            return {"error": "Stress tester not initialized"}
        
        return stress_tester.correlation_stress({})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ PORTFOLIO OPTIMIZATION ENDPOINTS ============
@app.get("/portfolio/optimize")
async def optimize_portfolio():
    """Get optimal bond portfolio allocation"""
    try:
        result = optimizer.optimize_portfolio()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/portfolio/efficient-frontier")
async def get_efficient_frontier():
    """Get efficient frontier (risk vs return)"""
    try:
        frontier = optimizer.efficient_frontier(num_portfolios=100)
        return {"frontier": frontier}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/portfolio/risk-attribution")
async def get_risk_attribution():
    """Risk contribution by position"""
    try:
        weights = np.array([0.4, 0.35, 0.25])
        attribution = optimizer.risk_contribution(weights)
        return attribution
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ MONITORING ENDPOINTS ============
@app.get("/monitoring/realtime")
async def get_realtime_monitoring():
    """Real-time Treasury rates and spreads"""
    try:
        data = monitor.monitoring_dashboard()
        return data
    except Exception as e:
        return {"error": str(e), "timestamp": datetime.utcnow().isoformat()}

@app.get("/monitoring/treasury-rates")
async def get_treasury_rates():
    """Get current US Treasury yields"""
    try:
        rates = monitor.get_treasury_rates()
        return {"rates": rates, "timestamp": datetime.utcnow().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/monitoring/credit-spreads")
async def get_credit_spreads():
    """Get current high-yield credit spreads"""
    try:
        spreads = monitor.get_credit_spreads()
        return {"spreads": spreads, "timestamp": datetime.utcnow().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ ALERTS ENDPOINTS ============
@app.get("/alerts/active")
async def get_active_alerts():
    """Get active market alerts"""
    try:
        alerts = alert_engine.generate_alerts({})
        return {
            "active_alerts": len(alerts),
            "alerts": alerts,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {"active_alerts": 0, "alerts": [], "error": str(e)}

@app.post("/alerts/check")
async def check_alerts(spread_change: float = 0, rate_change: float = 0):
    """Manually check for alerts"""
    try:
        alerts = []
        
        spread_alert = alert_engine.check_spread_alert(300 + spread_change, 300)
        if spread_alert:
            alerts.append(spread_alert)
        
        rate_alert = alert_engine.check_rate_alert(4.5 + rate_change, 4.5)
        if rate_alert:
            alerts.append(rate_alert)
        
        return {"alerts": alerts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ REPORT ENDPOINTS ============
@app.get("/report/daily")
async def get_daily_report():
    """Get daily trading report"""
    try:
        session = SessionLocal()
        bonds = session.query(BondData).all()
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "total_bonds": len(bonds),
            "status": "Running"
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/report/ml")
async def get_ml_report():
    """Get comprehensive ML report"""
    try:
        if not ml_models:
            return {"error": "ML models not initialized"}
        
        backtests = ml_models.get_all_backtests()
        predictions = ml_models.get_all_predictions()
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "models": ml_models.training_results,
            "predictions": predictions,
            "backtest_summary": backtests,
            "status": "Ready for trading"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ DATA REFRESH ============
@app.post("/data/refresh")
async def refresh_data(background_tasks: BackgroundTasks):
    """Refresh bond data from FRED and yfinance"""
    try:
        async def fetch_data():
            try:
                from src.data_fetcher import DataFetcher
                fetcher = DataFetcher()
                bonds = fetcher.fetch_bond_etfs()
                fetcher.save_bonds(bonds)
                print(f"✓ Refreshed {len(bonds)} bonds")
            except Exception as e:
                print(f"✗ Refresh error: {e}")
        
        background_tasks.add_task(fetch_data)
        return {"status": "refresh started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))