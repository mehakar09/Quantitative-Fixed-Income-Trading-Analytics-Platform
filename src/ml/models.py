from src.ml.lstm_trainer import LSTMTrainer
from src.ml.data_generator import HistoricalDataGenerator
import pandas as pd
from typing import Dict

class MLModels:
    """Manage trained ML models for all bonds"""
    
    def __init__(self):
        self.models = {}
        self.training_results = {}
    
    def train_all_models(self):
        """Train LSTM models for all bonds"""
        
        tickers = ["HYG", "JNK", "HYLD"]
        
        for ticker in tickers:
            # Generate historical data
            prices = HistoricalDataGenerator.generate_bond_prices(ticker, days=252)
            
            # Train model
            trainer = LSTMTrainer(lookback_days=60)
            result = trainer.train(prices)
            
            # Store model
            self.models[ticker] = trainer
            self.training_results[ticker] = result
            
            print(f"✓ Trained {ticker}: R² = {result.get('r2_score', 0):.3f}")
        
        return self.training_results
    
    def predict(self, ticker: str) -> dict:
        """Get prediction for specific bond"""
        if ticker not in self.models:
            return {"error": f"No model for {ticker}"}
        
        # Generate current price data
        prices = HistoricalDataGenerator.generate_bond_prices(ticker, days=60)
        
        # Predict
        prediction = self.models[ticker].predict(prices)
        prediction['ticker'] = ticker
        
        return prediction
    
    def backtest(self, ticker: str) -> dict:
        """Backtest strategy for specific bond"""
        if ticker not in self.models:
            return {"error": f"No model for {ticker}"}
        
        # Generate data
        prices = HistoricalDataGenerator.generate_bond_prices(ticker, days=252)
        
        # Backtest
        results = self.models[ticker].backtest(prices)
        results['ticker'] = ticker
        
        return results
    
    def get_all_predictions(self) -> dict:
        """Get predictions for all bonds"""
        predictions = {}
        
        for ticker in self.models.keys():
            predictions[ticker] = self.predict(ticker)
        
        return predictions
    
    def get_all_backtests(self) -> dict:
        """Get backtest results for all bonds"""
        results = {}
        
        for ticker in self.models.keys():
            results[ticker] = self.backtest(ticker)
        
        return results