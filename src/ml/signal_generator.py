import pandas as pd
from src.ml.price_predictor import BondPricePredictor
from typing import List, Dict

class SignalGenerator:
    """Generate trading signals from ML predictions"""
    
    @staticmethod
    def generate_signals(bonds_prices: Dict[str, pd.Series]) -> List[Dict]:
        """Generate buy/sell signals for all bonds"""
        signals = []
        
        for ticker, prices in bonds_prices.items():
            if len(prices) < 60:
                continue
            
            predictor = BondPricePredictor()
            score = predictor.train(prices)
            
            if score > 0.6:
                prediction = predictor.predict_next_price(prices[-60:])
                
                signals.append({
                    "ticker": ticker,
                    "signal": prediction["signal"],
                    "predicted_price": prediction["predicted_price"],
                    "confidence": prediction["confidence"],
                    "model_r2": score
                })
        
        return sorted(signals, key=lambda x: x["confidence"], reverse=True)