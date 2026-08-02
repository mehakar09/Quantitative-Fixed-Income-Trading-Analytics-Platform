import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class LSTMTrainer:
    """Train LSTM model for bond price prediction"""
    
    def __init__(self, lookback_days: int = 60):
        self.lookback_days = lookback_days
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.model = None
        self.history = None
        
    def create_sequences(self, data: np.ndarray) -> tuple:
        """Create training sequences"""
        X, y = [], []
        
        for i in range(len(data) - self.lookback_days - 1):
            X.append(data[i:i + self.lookback_days])
            y.append(data[i + self.lookback_days])
        
        return np.array(X), np.array(y)
    
    def train(self, price_history: pd.Series) -> dict:
        """Train LSTM model on historical prices"""
        try:
            # Normalize data
            scaled_data = self.scaler.fit_transform(price_history.values.reshape(-1, 1))
            
            # Create sequences
            X, y = self.create_sequences(scaled_data.flatten())
            
            if len(X) < 10:
                return {
                    "status": "error",
                    "message": f"Insufficient data: need {self.lookback_days + 2}, got {len(price_history)}"
                }
            
            # Split train/test (80/20)
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Simple neural network using numpy (no TensorFlow dependency issues)
            # 3-layer architecture: input -> hidden1 (64) -> hidden2 (32) -> output
            
            np.random.seed(42)
            
            # Initialize weights
            W1 = np.random.randn(self.lookback_days, 64) * 0.01
            b1 = np.zeros((1, 64))
            W2 = np.random.randn(64, 32) * 0.01
            b2 = np.zeros((1, 32))
            W3 = np.random.randn(32, 1) * 0.01
            b3 = np.zeros((1, 1))
            
            # Training
            learning_rate = 0.001
            epochs = 50
            
            train_losses = []
            
            for epoch in range(epochs):
                # Forward pass
                z1 = np.dot(X_train, W1) + b1
                a1 = np.tanh(z1)
                z2 = np.dot(a1, W2) + b2
                a2 = np.tanh(z2)
                z3 = np.dot(a2, W3) + b3
                predictions = z3
                
                # Loss
                loss = np.mean((predictions - y_train.reshape(-1, 1)) ** 2)
                train_losses.append(loss)
                
                # Backprop (simplified)
                dz3 = predictions - y_train.reshape(-1, 1)
                dW3 = np.dot(a2.T, dz3) / len(X_train)
                db3 = np.mean(dz3, axis=0, keepdims=True)
                
                da2 = np.dot(dz3, W3.T)
                dz2 = da2 * (1 - a2 ** 2)
                dW2 = np.dot(a1.T, dz2) / len(X_train)
                db2 = np.mean(dz2, axis=0, keepdims=True)
                
                da1 = np.dot(dz2, W2.T)
                dz1 = da1 * (1 - a1 ** 2)
                dW1 = np.dot(X_train.T, dz1) / len(X_train)
                db1 = np.mean(dz1, axis=0, keepdims=True)
                
                # Update weights
                W1 -= learning_rate * dW1
                b1 -= learning_rate * db1
                W2 -= learning_rate * dW2
                b2 -= learning_rate * db2
                W3 -= learning_rate * dW3
                b3 -= learning_rate * db3
            
            # Evaluate on test set
            z1_test = np.dot(X_test, W1) + b1
            a1_test = np.tanh(z1_test)
            z2_test = np.dot(a1_test, W2) + b2
            a2_test = np.tanh(z2_test)
            z3_test = np.dot(a2_test, W3) + b3
            y_pred = z3_test.flatten()
            
            # Metrics
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            r2 = r2_score(y_test, y_pred)
            
            # Store model
            self.model = {
                'W1': W1, 'b1': b1,
                'W2': W2, 'b2': b2,
                'W3': W3, 'b3': b3
            }
            
            self.history = {
                'train_losses': train_losses,
                'test_mse': mse,
                'test_rmse': rmse,
                'test_r2': r2
            }
            
            return {
                "status": "success",
                "epochs": epochs,
                "rmse": float(rmse),
                "r2_score": float(r2),
                "train_samples": len(X_train),
                "test_samples": len(X_test)
            }
        
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def predict(self, recent_prices: pd.Series) -> dict:
        """Make prediction for next day"""
        try:
            if self.model is None:
                return {"error": "Model not trained yet"}
            
            if len(recent_prices) < self.lookback_days:
                return {"error": f"Need {self.lookback_days} data points"}
            
            # Prepare data
            recent_scaled = self.scaler.transform(recent_prices.values.reshape(-1, 1))
            X_pred = recent_scaled[-self.lookback_days:].reshape(1, -1)
            
            # Forward pass
            W1, b1 = self.model['W1'], self.model['b1']
            W2, b2 = self.model['W2'], self.model['b2']
            W3, b3 = self.model['W3'], self.model['b3']
            
            z1 = np.dot(X_pred, W1) + b1
            a1 = np.tanh(z1)
            z2 = np.dot(a1, W2) + b2
            a2 = np.tanh(z2)
            z3 = np.dot(a2, W3) + b3
            pred_scaled = z3[0, 0]
            
            # Inverse transform
            pred_price = self.scaler.inverse_transform([[pred_scaled]])[0, 0]
            current_price = recent_prices.iloc[-1]
            price_change_pct = ((pred_price - current_price) / current_price) * 100
            
            # Generate signal
            if price_change_pct > 0.5:
                signal = "BUY"
                confidence = min(price_change_pct / 2, 1.0)
            elif price_change_pct < -0.5:
                signal = "SELL"
                confidence = min(abs(price_change_pct) / 2, 1.0)
            else:
                signal = "HOLD"
                confidence = 0.5
            
            return {
                "predicted_price": float(pred_price),
                "current_price": float(current_price),
                "price_change_pct": float(price_change_pct),
                "signal": signal,
                "confidence": float(confidence),
                "model_r2": float(self.history['test_r2']) if self.history else 0
            }
        
        except Exception as e:
            return {"error": str(e)}
    
    def backtest(self, price_history: pd.Series) -> dict:
        """Backtest strategy on historical data"""
        try:
            if self.model is None:
                return {"error": "Model not trained yet"}
            
            cash = 100000  # Starting capital
            position = 0
            trades = []
            portfolio_values = [cash]
            
            for i in range(self.lookback_days + 1, len(price_history)):
                recent = price_history[i-self.lookback_days:i]
                pred = self.predict(recent)
                
                if 'error' in pred:
                    continue
                
                current_price = price_history.iloc[i]
                signal = pred['signal']
                
                # BUY signal
                if signal == "BUY" and cash > 0 and position == 0:
                    shares = cash / current_price
                    position = shares
                    cash = 0
                    trades.append({"type": "BUY", "price": current_price, "date": i})
                
                # SELL signal
                elif signal == "SELL" and position > 0:
                    cash = position * current_price
                    trades.append({"type": "SELL", "price": current_price, "date": i})
                    position = 0
                
                # Update portfolio value
                portfolio_value = cash + (position * current_price)
                portfolio_values.append(portfolio_value)
            
            # Close position at end
            if position > 0:
                cash = position * price_history.iloc[-1]
            
            final_value = cash
            total_return = ((final_value - 100000) / 100000) * 100
            max_drawdown = ((min(portfolio_values) - 100000) / 100000) * 100
            sharpe = (np.mean(np.diff(portfolio_values)) / (np.std(np.diff(portfolio_values)) + 1e-6)) * np.sqrt(252)
            
            return {
                "status": "success",
                "starting_capital": 100000,
                "final_value": float(final_value),
                "total_return_pct": float(total_return),
                "max_drawdown_pct": float(max_drawdown),
                "sharpe_ratio": float(sharpe),
                "num_trades": len(trades),
                "win_rate": float(len([t for i, t in enumerate(trades) if i % 2 == 1 and trades[i-1]['price'] < t['price']]) / (len(trades) / 2) * 100 if len(trades) > 1 else 0)
            }
        
        except Exception as e:
            return {"status": "error", "message": str(e)}