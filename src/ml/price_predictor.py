import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.neural_network import MLPRegressor
from typing import Tuple, List

class BondPricePredictor:
    """ML model to predict bond price movements"""
    
    def __init__(self, lookback_days: int = 60):
        self.lookback_days = lookback_days
        self.scaler = MinMaxScaler()
        self.model = MLPRegressor(
            hidden_layer_sizes=(64, 32, 16),
            max_iter=1000,
            learning_rate_init=0.001,
            random_state=42
        )
        self.trained = False
    
    def create_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Create training sequences"""
        X, y = [], []
        for i in range(len(data) - self.lookback_days - 1):
            X.append(data[i:i + self.lookback_days])
            y.append(data[i + self.lookback_days])
        return np.array(X), np.array(y)
    
    def train(self, price_history: pd.Series) -> float:
        """Train model on historical prices"""
        scaled_prices = self.scaler.fit_transform(price_history.values.reshape(-1, 1)).flatten()
        X, y = self.create_sequences(scaled_prices)
        
        if len(X) > 10:
            self.model.fit(X, y)
            self.trained = True
            
            # Calculate R² score
            score = self.model.score(X, y)
            return score
        return 0.0
    
    def predict_next_price(self, recent_prices: pd.Series) -> Dict:
        """Predict next day's price"""
        if not self.trained or len(recent_prices) < self.lookback_days:
            return {"prediction": None, "confidence": 0}
        
        scaled = self.scaler.transform(recent_prices.values.reshape(-1, 1)).flatten()
        sequence = scaled[-self.lookback_days:].reshape(1, -1)
        
        predicted_scaled = self.model.predict(sequence)[0]
        predicted_price = self.scaler.inverse_transform([[predicted_scaled]])[0][0]
        
        current_price = recent_prices.iloc[-1]
        price_change_pct = ((predicted_price - current_price) / current_price) * 100
        
        # Confidence based on model's prediction (higher absolute change = more confident)
        confidence = min(abs(price_change_pct) / 5, 1.0)
        
        return {
            "predicted_price": float(predicted_price),
            "price_change_pct": float(price_change_pct),
            "confidence": float(confidence),
            "signal": "BUY" if price_change_pct > 0.5 else "SELL" if price_change_pct < -0.5 else "HOLD"
        }