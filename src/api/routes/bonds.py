from fastapi import APIRouter, HTTPException
from src.database import SessionLocal, BondData

router = APIRouter(prefix="/api/bonds", tags=["bonds"])

@router.get("/")
async def get_all_bonds():
    """Get all bonds"""
    try:
        session = SessionLocal()
        bonds = session.query(BondData).all()
        
        return {
            "count": len(bonds),
            "bonds": [
                {
                    "ticker": b.ticker,
                    "issuer": b.issuer,
                    "price": b.current_price,
                    "coupon": b.coupon_rate,
                    "ytm": b.yield_to_maturity
                }
                for b in bonds
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{ticker}")
async def get_bond(ticker: str):
    """Get specific bond"""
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
            "rating": bond.credit_rating
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))