"""
Streamlit interactive dashboard for metrics visualization.
Shows CV Sharpe, volatility, drawdown, backtest performance, and model comparison.
"""

import os
import sys
from pathlib import Path
import json
from typing import Dict, List, Optional

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.versioning import get_versioner

# Page config
st.set_page_config(
    page_title="Hull Tactical Pipeline Dashboard",
    page_icon="📈",
    layout="wide"
)

# Title
st.title("📈 Hull Tactical Market Prediction Dashboard")
st.markdown("Interactive metrics visualization and model performance tracking")


@st.cache_data
def load_metrics():
    """Load metrics from versioner."""
    versioner = get_versioner()
    
    # Get all backtest results
    backtest_versions = versioner.list_versions("backtest")
    
    # Get all model versions
    model_versions = versioner.list_versions("model")
    
    return backtest_versions, model_versions


def load_backtest_data(backtest_path: str) -> Optional[Dict]:
    """Load backtest results from JSON file."""
    try:
        with open(backtest_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Failed to load backtest data: {e}")
        return None


def plot_equity_curve(backtest_data: Dict):
    """Plot equity curve."""
    # This would require loading the actual equity series from backtest
    # For now, we'll show a placeholder
    st.subheader("Equity Curve")
    st.info("Equity curve visualization requires backtest data files. Please run backtesting to generate charts.")


def plot_metrics_comparison(backtest_versions: List[Dict]):
    """Plot metrics comparison across backtest runs."""
    if not backtest_versions:
        st.warning("No backtest results available.")
        return
    
    st.subheader("Backtest Metrics Comparison")
    
    # Extract metrics
    metrics_data = []
    for version in backtest_versions:
        metrics = version.get("metadata", {})
        if metrics:
            metrics["version"] = version.get("version", "unknown")
            metrics["timestamp"] = version.get("timestamp", "")
            metrics_data.append(metrics)
    
    if not metrics_data:
        st.warning("No metrics data available.")
        return
    
    df = pd.DataFrame(metrics_data)
    
    # Select metrics to display
    metric_cols = [
        "sharpe_ratio", "volatility", "max_drawdown", "calmar_ratio",
        "total_return", "annual_return"
    ]
    available_metrics = [col for col in metric_cols if col in df.columns]
    
    if not available_metrics:
        st.warning("No standard metrics found in backtest results.")
        return
    
    # Create comparison chart
    fig = go.Figure()
    
    for metric in available_metrics:
        fig.add_trace(go.Scatter(
            x=df["version"],
            y=df[metric],
            mode='lines+markers',
            name=metric.replace("_", " ").title()
        ))
    
    fig.update_layout(
        title="Metrics Over Time",
        xaxis_title="Version",
        yaxis_title="Metric Value",
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display metrics table
    st.subheader("Metrics Table")
    display_df = df[["version", "timestamp"] + available_metrics]
    st.dataframe(display_df, use_container_width=True)


def plot_model_comparison(model_versions: List[Dict]):
    """Plot model comparison."""
    st.subheader("Model Versions")
    
    if not model_versions:
        st.warning("No model versions available.")
        return
    
    # Separate LightGBM and LSTM models
    lgb_models = [v for v in model_versions if v.get("metadata", {}).get("type") == "lightgbm"]
    lstm_models = [v for v in model_versions if v.get("metadata", {}).get("type") == "lstm"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### LightGBM Models")
        if lgb_models:
            lgb_df = pd.DataFrame([
                {
                    "version": m.get("version", "unknown"),
                    "timestamp": m.get("timestamp", ""),
                    "best_score": m.get("metadata", {}).get("best_score", "N/A"),
                    "n_features": m.get("metadata", {}).get("n_features", "N/A")
                }
                for m in lgb_models[:10]  # Show last 10
            ])
            st.dataframe(lgb_df, use_container_width=True)
        else:
            st.info("No LightGBM models found.")
    
    with col2:
        st.markdown("### LSTM Models")
        if lstm_models:
            lstm_df = pd.DataFrame([
                {
                    "version": m.get("version", "unknown"),
                    "timestamp": m.get("timestamp", ""),
                    "best_score": m.get("metadata", {}).get("best_score", "N/A"),
                    "n_features": m.get("metadata", {}).get("n_features", "N/A")
                }
                for m in lstm_models[:10]  # Show last 10
            ])
            st.dataframe(lstm_df, use_container_width=True)
        else:
            st.info("No LSTM models found.")


def main():
    """Main dashboard function."""
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Load data
    backtest_versions, model_versions = load_metrics()
    
    # Version selector
    if backtest_versions:
        version_options = [v.get("version", "unknown") for v in backtest_versions]
        selected_version = st.sidebar.selectbox(
            "Select Backtest Version",
            version_options,
            index=0 if version_options else None
        )
        
        # Load selected backtest
        selected_backtest = next(
            (v for v in backtest_versions if v.get("version") == selected_version),
            None
        )
        
        if selected_backtest:
            backtest_path = selected_backtest.get("path")
            if backtest_path and os.path.exists(backtest_path):
                backtest_data = load_backtest_data(backtest_path)
                
                if backtest_data:
                    # Display overall metrics
                    st.header("Overall Metrics")
                    overall_metrics = backtest_data.get("overall_metrics", {})
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Sharpe Ratio", f"{overall_metrics.get('sharpe_ratio', 0):.4f}")
                    with col2:
                        st.metric("Volatility", f"{overall_metrics.get('volatility', 0):.4f}")
                    with col3:
                        st.metric("Max Drawdown", f"{overall_metrics.get('max_drawdown', 0):.4f}")
                    with col4:
                        st.metric("Calmar Ratio", f"{overall_metrics.get('calmar_ratio', 0):.4f}")
                    
                    # Additional metrics
                    col5, col6, col7, col8 = st.columns(4)
                    with col5:
                        st.metric("Total Return", f"{overall_metrics.get('total_return', 0):.2%}")
                    with col6:
                        st.metric("Annual Return", f"{overall_metrics.get('annual_return', 0):.2%}")
                    with col7:
                        st.metric("Win Rate", f"{overall_metrics.get('win_rate', 0):.2%}")
                    with col8:
                        st.metric("Profit Factor", f"{overall_metrics.get('profit_factor', 0):.2f}")
                    
                    # Fold metrics
                    st.header("Fold-by-Fold Metrics")
                    fold_metrics = backtest_data.get("fold_metrics", [])
                    if fold_metrics:
                        fold_df = pd.DataFrame(fold_metrics)
                        st.dataframe(fold_df, use_container_width=True)
    
    # Metrics comparison
    st.header("Metrics Comparison")
    plot_metrics_comparison(backtest_versions)
    
    # Model comparison
    st.header("Model Comparison")
    plot_model_comparison(model_versions)
    
    # Submission history
    st.header("Submission History")
    versioner = get_versioner()
    submission_versions = versioner.list_versions("submission")
    
    if submission_versions:
        submission_df = pd.DataFrame([
            {
                "version": s.get("version", "unknown"),
                "timestamp": s.get("timestamp", ""),
                "n_samples": s.get("metadata", {}).get("n_samples", "N/A"),
                "competition": s.get("metadata", {}).get("competition", "N/A")
            }
            for s in submission_versions[:20]  # Show last 20
        ])
        st.dataframe(submission_df, use_container_width=True)
    else:
        st.info("No submissions found.")


if __name__ == "__main__":
    main()

