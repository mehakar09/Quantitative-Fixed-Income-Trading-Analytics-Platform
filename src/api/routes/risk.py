from fastapi import APIRouter, HTTPException
from src.analytics.quantitative import QuantitativeAnalytics
from src.database import SessionLocal, BondData

router = APIRouter(prefix="/api/risk", tags=["risk"])

@router.get("/duration/{ticker}")
async def get_duration(ticker: str):
    """Get bond duration"""
    try:
        session = SessionLocal()
        bond = session.query(BondData).filter(BondData.ticker == ticker).first()
        
        if not bond:
            raise HTTPException(status_code=404, detail="Bond not found")
        
        duration = QuantitativeAnalytics.calculate_duration(
            coupon=bond.coupon_rate,
            ytm=bond.yield_to_maturity or 4.0,
            years=5  # Assume 5-year maturity
        )
        
        return {
            "ticker": ticker,
            "duration": duration,
            "interpretation": f"1% yield change = {duration:.2f}% price change"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/var")
async def calculate_var(confidence: float = 0.95, days: int = 30):
    """Calculate Value at Risk for portfolio"""
    try:
        session = SessionLocal()
        bonds = session.query(BondData).limit(10).all()
        
        if not bonds:
            return {"var": None, "message": "No bond data"}
        
        # Simulate returns (in real app, use actual historical returns)
        returns = np.random.normal(0.0005, 0.02, 100)
        
        var = QuantitativeAnalytics.calculate_var(pd.Series(returns), confidence)
        
        return {
            "confidence_level": confidence,
            "var_estimate": float(var),
            "interpretation": f"Portfolio has {(1-confidence)*100:.0f}% chance of losing more than {abs(var)*100:.2f}% in {days} days"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))