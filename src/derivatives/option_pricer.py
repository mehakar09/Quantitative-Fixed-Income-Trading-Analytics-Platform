import numpy as np
from scipy.stats import norm
from datetime import datetime, timedelta

class BlackScholesOptionPricer:
    """Price equity options using Black-Scholes model"""
    
    @staticmethod
    def d1(S, K, T, r, sigma):
        """Calculate d1 in Black-Scholes"""
        return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    
    @staticmethod
    def d2(S, K, T, r, sigma):
        """Calculate d2 in Black-Scholes"""
        return BlackScholesOptionPricer.d1(S, K, T, r, sigma) - sigma * np.sqrt(T)
    
    @staticmethod
    def call_price(S, K, T, r, sigma):
        """Price European call option"""
        d1 = BlackScholesOptionPricer.d1(S, K, T, r, sigma)
        d2 = BlackScholesOptionPricer.d2(S, K, T, r, sigma)
        
        call = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        return call
    
    @staticmethod
    def put_price(S, K, T, r, sigma):
        """Price European put option"""
        d1 = BlackScholesOptionPricer.d1(S, K, T, r, sigma)
        d2 = BlackScholesOptionPricer.d2(S, K, T, r, sigma)
        
        put = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
        return put
    
    @staticmethod
    def greeks(S, K, T, r, sigma, option_type="call"):
        """Calculate option Greeks (delta, gamma, theta, vega, rho)"""
        d1 = BlackScholesOptionPricer.d1(S, K, T, r, sigma)
        d2 = BlackScholesOptionPricer.d2(S, K, T, r, sigma)
        
        if option_type == "call":
            delta = norm.cdf(d1)
            gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) - 
                    r * K * np.exp(-r * T) * norm.cdf(d2)) / 365
            vega = S * norm.pdf(d1) * np.sqrt(T) / 100
            rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100
        else:  # put
            delta = norm.cdf(d1) - 1
            gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) + 
                    r * K * np.exp(-r * T) * norm.cdf(-d2)) / 365
            vega = S * norm.pdf(d1) * np.sqrt(T) / 100
            rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100
        
        return {
            "delta": delta,
            "gamma": gamma,
            "theta": theta,
            "vega": vega,
            "rho": rho
        }
    
    @staticmethod
    def implied_volatility(S, K, T, r, market_price, option_type="call"):
        """Calculate implied volatility using Newton-Raphson"""
        sigma = 0.2  # Initial guess
        
        for _ in range(100):
            if option_type == "call":
                price = BlackScholesOptionPricer.call_price(S, K, T, r, sigma)
            else:
                price = BlackScholesOptionPricer.put_price(S, K, T, r, sigma)
            
            vega = (BlackScholesOptionPricer.greeks(S, K, T, r, sigma, option_type)["vega"])
            
            if abs(vega) < 1e-10:
                break
            
            sigma = sigma - (price - market_price) / vega
            
            if abs(price - market_price) < 0.01:
                break
        
        return sigma