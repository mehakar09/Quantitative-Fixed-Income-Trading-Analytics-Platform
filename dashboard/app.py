import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import sys
sys.path.insert(0, '..')

import requests
import streamlit as st
st.set_page_config(page_title="Fixed Income Trading", page_icon="📊", layout="wide")

st.title("Quantitative Fixed Income Trading Analytics")
st.markdown("Real-time bond analytics & trading alerts")

API_URL = "http://localhost:8000"

# Sidebar
with st.sidebar:
    st.header("Dashboard Settings")
    view = st.radio("Select View", ["Overview", "Bonds", "Opportunities", "Alerts"])
    refresh_rate = st.slider("Refresh (seconds)", 5, 60, 15)

# Overview
if view == "Overview":
    st.header("Market Overview")
    
    col1, col2, col3 = st.columns(3)
    
    try:
        resp_bonds = requests.get(f"{API_URL}/bonds")
        resp_alerts = requests.get(f"{API_URL}/alerts")
        
        if resp_bonds.status_code == 200:
            with col1:
                st.metric("Tracked Bonds", resp_bonds.json()["count"])
        
        if resp_alerts.status_code == 200:
            with col2:
                st.metric("Active Alerts", resp_alerts.json()["active_alerts"])
        
        with col3:
            st.metric("Last Updated", datetime.now().strftime("%H:%M:%S"))
    
    except Exception as e:
        st.error(f"Error: {e}")

# Bonds View
elif view == "Bonds":
    st.header("Bond Analytics")
    try:
        resp = requests.get(f"{API_URL}/bonds")
        if resp.status_code == 200:
            data = resp.json()
            if data["bonds"]:
                df = pd.DataFrame(data["bonds"])
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No bonds found")
    except Exception as e:
        st.error(f"Error: {e}")

# Opportunities View
elif view == "Opportunities":
    st.header("Trading Opportunities")
    try:
        resp = requests.get(f"{API_URL}/opportunities")
        if resp.status_code == 200:
            opps = resp.json()["opportunities"]
            for opp in opps:
                st.info(
                    f"**{opp['ticker']}** - {opp['action']} "
                    f"(Confidence: {opp['confidence']:.0%})\n"
                    f"Signals: {', '.join(opp['signals'])}"
                )
    except Exception as e:
        st.error(f"Error: {e}")

# Alerts View
elif view == "Alerts":
    st.header("Active Trading Alerts")
    try:
        resp = requests.get(f"{API_URL}/alerts")
        if resp.status_code == 200:
            alerts = resp.json()["alerts"]
            if alerts:
                df = pd.DataFrame(alerts)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No active alerts")
    except Exception as e:
        st.error(f"Error: {e}")

st.markdown("---")
# ============ ML SECTION ============
if st.sidebar.checkbox("Show ML Results"):
    st.header("Machine Learning Predictions & Backtests")
    
    try:
        # Get ML report
        ml_report = requests.get("http://localhost:8000/report/ml").json()
        
        if "error" not in ml_report:
            # Predictions
            st.subheader("LSTM Price Predictions")
            predictions = ml_report.get("predictions", {})
            
            for ticker, pred in predictions.items():
                if "error" not in pred:
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric(
                            f"{ticker} Signal",
                            pred.get("signal"),
                            f"{pred.get('price_change_pct', 0):.2f}%"
                        )
                    with col2:
                        st.metric(
                            "Target Price",
                            f"${pred.get('predicted_price', 0):.2f}"
                        )
                    with col3:
                        st.metric(
                            "Confidence",
                            f"{pred.get('confidence', 0)*100:.0f}%"
                        )
                    with col4:
                        st.metric(
                            "Model R²",
                            f"{pred.get('model_r2', 0):.3f}"
                        )
            
            # Backtests
            st.subheader("Backtesting Results")
            backtests = ml_report.get("backtest_summary", {})
            
            if backtests:
                df_backtest = pd.DataFrame([
                    {
                        "Ticker": ticker,
                        "Return %": bt.get("total_return_pct", 0),
                        "Max Drawdown %": bt.get("max_drawdown_pct", 0),
                        "Sharpe Ratio": bt.get("sharpe_ratio", 0),
                        "Trades": bt.get("num_trades", 0),
                        "Win Rate %": bt.get("win_rate", 0)
                    }
                    for ticker, bt in backtests.items()
                    if "error" not in bt
                ])
                
                st.dataframe(df_backtest, use_container_width=True)
                
                # Summary
                col1, col2, col3 = st.columns(3)
                with col1:
                    avg_return = df_backtest["Return %"].mean()
                    st.metric("Average Return", f"{avg_return:.2f}%")
                with col2:
                    avg_sharpe = df_backtest["Sharpe Ratio"].mean()
                    st.metric("Average Sharpe", f"{avg_sharpe:.2f}")
                with col3:
                    total_trades = df_backtest["Trades"].sum()
                    st.metric("Total Trades", int(total_trades))
    
    except Exception as e:
        st.error(f"ML error: {e}")
 # ============ STRESS TESTING TAB ============
if st.sidebar.checkbox("Show Risk & Stress Testing"):
    st.header("Risk Analysis & Stress Testing")
    
    try:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Scenario Stress Tests")
            
            scenarios = [
                "mild_rate_shock",
                "severe_rate_shock",
                "credit_crisis",
                "recession",
                "stagflation"
            ]
            
            selected_scenario = st.selectbox("Select Scenario", scenarios)
            
            if st.button("Run Stress Test"):
                response = requests.post(f"http://localhost:8000/risk/stress-test/{selected_scenario}")
                stress_result = response.json()
                
                if "scenario" in stress_result:
                    st.write(f"**{stress_result['scenario']}**")
                    
                    summary = stress_result.get("summary", {})
                    
                    col1a, col1b, col1c = st.columns(3)
                    with col1a:
                        st.metric(
                            "Total Loss",
                            f"${summary.get('total_loss', 0):.0f}",
                            f"{summary.get('total_loss_pct', 0):.2f}%"
                        )
                    with col1b:
                        st.metric(
                            "Ending Value",
                            f"${summary.get('ending_portfolio_value', 0):.0f}"
                        )
                    with col1c:
                        st.metric(
                            "Severity",
                            summary.get('impact_severity', 'Unknown')
                        )
                    
                    # Position breakdown
                    positions = stress_result.get("positions", {})
                    if positions:
                        df_stress = pd.DataFrame([
                            {
                                "Ticker": ticker,
                                "Current Value": f"${v.get('current_value', 0):.0f}",
                                "Impact %": f"{v.get('total_impact_pct', 0):.2f}%",
                                "Loss": f"${v.get('loss', 0):.0f}",
                                "Weight %": f"{v.get('weight', 0):.1f}%"
                            }
                            for ticker, v in positions.items()
                        ])
                        st.dataframe(df_stress, use_container_width=True)
        
        with col2:
            st.subheader("Risk Metrics")
            
            if st.button("Calculate VaR"):
                var_response = requests.get("http://localhost:8000/risk/var-analysis")
                var_data = var_response.json()
                
                col2a, col2b = st.columns(2)
                with col2a:
                    st.metric(
                        "VaR (95%)",
                        f"{var_data.get('var_95', 0)*100:.2f}%",
                        "Daily loss threshold"
                    )
                with col2b:
                    st.metric(
                        "CVaR (95%)",
                        f"{var_data.get('cvar_95', 0)*100:.2f}%",
                        "Expected loss if VaR breached"
                    )
                
                st.info(var_data.get('interpretation', ''))
                
                # Distribution
                dist = var_data.get('distribution', {})
                col2c, col2d = st.columns(2)
                with col2c:
                    st.metric("Worst Case", f"{dist.get('worst', 0)*100:.2f}%")
                with col2d:
                    st.metric("Best Case", f"{dist.get('best', 0)*100:.2f}%")
            
            if st.button("View Correlations"):
                corr_response = requests.get("http://localhost:8000/risk/correlation-stress")
                corr_data = corr_response.json()
                
                st.write("**Normal Market Correlations:**")
                st.write(pd.DataFrame(
                    corr_data['normal_correlations'],
                    columns=['HYG', 'JNK', 'HYLD'],
                    index=['HYG', 'JNK', 'HYLD']
                ))
                
                st.write("**Stressed Market Correlations:**")
                st.write(pd.DataFrame(
                    corr_data['stress_correlations'],
                    columns=['HYG', 'JNK', 'HYLD'],
                    index=['HYG', 'JNK', 'HYLD']
                ))
                
                st.warning(corr_data.get('insight', ''))
        
        # All scenarios summary
        if st.button("Run All Scenarios"):
            all_response = requests.post("http://localhost:8000/risk/stress-test-all")
            all_results = all_response.json()
            
            st.subheader("All Scenarios Summary")
            
            scenarios_summary = []
            for scenario_key, scenario_data in all_results.get("scenarios", {}).items():
                scenarios_summary.append({
                    "Scenario": scenario_data['scenario'],
                    "Loss": f"${scenario_data['summary']['total_loss']:.0f}",
                    "Loss %": f"{scenario_data['summary']['total_loss_pct']:.2f}%",
                    "Severity": scenario_data['summary']['impact_severity']
                })
            
            df_scenarios = pd.DataFrame(scenarios_summary)
            st.dataframe(df_scenarios, use_container_width=True)
            
            col3a, col3b = st.columns(2)
            with col3a:
                st.metric(
                    "Worst Case Loss",
                    f"${all_results.get('worst_case_loss', 0):.0f}",
                    f"{all_results.get('worst_case_loss_pct', 0):.2f}%"
                )
    
    except Exception as e:
        st.error(f"Stress testing error: {e}")
st.caption(f"Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if st.sidebar.checkbox("Portfolio Optimization"):
    st.header("Modern Portfolio Theory - Efficient Frontier")
    
    opt = requests.get("http://localhost:8000/portfolio/optimize").json()
    frontier = requests.get("http://localhost:8000/portfolio/efficient-frontier").json()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Optimal Return", f"{opt['expected_return']*100:.2f}%")
    with col2:
        st.metric("Portfolio Risk", f"{opt['portfolio_risk']*100:.2f}%")
    with col3:
        st.metric("Sharpe Ratio", f"{opt['sharpe_ratio']:.2f}")
    
    # Show weights
    st.write("**Optimal Allocation:**")
    weights_df = pd.DataFrame([opt['weights']]).T
    st.bar_chart(weights_df)
    
    # Efficient frontier chart
    if frontier.get('frontier'):
        frontier_data = pd.DataFrame(frontier['frontier'])
        st.scatter_chart(frontier_data.set_index('risk')['return'])
if st.sidebar.checkbox("Advanced Risk Metrics"):
    st.header("Risk Attribution & Key Rate Durations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Risk Contribution by Position")
        risk_contrib = {
            "HYG": 0.35,
            "JNK": 0.42,
            "HYLD": 0.23
        }
        st.bar_chart(pd.DataFrame(risk_contrib.items(), columns=['Bond', 'Risk %']))
    
    with col2:
        st.subheader("Key Rate Durations")
        krd = pd.DataFrame({
            "Tenor": ["2Y", "5Y", "10Y", "30Y"],
            "HYG": [0.2, 0.8, 2.1, 1.1],
            "JNK": [0.15, 0.7, 2.0, 1.2]
        })
        st.line_chart(krd.set_index("Tenor"))