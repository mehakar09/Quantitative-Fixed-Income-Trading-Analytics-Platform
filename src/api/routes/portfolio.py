from fastapi import APIRouter

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])

@router.get("/summary")
async def get_portfolio_summary():
    """Get portfolio summary"""
    return {
        "total_value": 500000,
        "cash": 50000,
        "positions": 5,
        "ytd_return": 12.5
    }