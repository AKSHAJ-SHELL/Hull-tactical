"""
Risk-adjusted metrics utilities for backtesting and evaluation.
Includes Sharpe ratio, volatility, drawdown, Calmar ratio, and more.
"""

import numpy as np
import pandas as pd
from typing import Optional, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


def calculate_sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calculate annualized Sharpe ratio.
    
    Sharpe = (mean(returns) - risk_free_rate) / std(returns) * sqrt(periods_per_year)
    
    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate (default 0.0)
        periods_per_year: Number of periods per year (252 for daily, 12 for monthly)
        
    Returns:
        Annualized Sharpe ratio
    """
    if len(returns) == 0 or returns.std() == 0:
        return 0.0
    
    excess_returns = returns - (risk_free_rate / periods_per_year)
    sharpe = (excess_returns.mean() / returns.std()) * np.sqrt(periods_per_year)
    
    return sharpe


def calculate_volatility(
    returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calculate annualized volatility.
    
    Args:
        returns: Series of returns
        periods_per_year: Number of periods per year
        
    Returns:
        Annualized volatility
    """
    if len(returns) == 0:
        return 0.0
    
    return returns.std() * np.sqrt(periods_per_year)


def calculate_max_drawdown(equity_curve: pd.Series) -> Tuple[float, pd.Series]:
    """
    Calculate maximum drawdown and drawdown series.
    
    Drawdown = (peak - current) / peak
    
    Args:
        equity_curve: Series of cumulative equity values
        
    Returns:
        Tuple of (max_drawdown, drawdown_series)
    """
    # Calculate running maximum (peak)
    running_max = equity_curve.expanding().max()
    
    # Calculate drawdown
    drawdown = (running_max - equity_curve) / running_max
    
    max_drawdown = drawdown.max()
    
    return max_drawdown, drawdown


def calculate_calmar_ratio(
    returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calculate Calmar ratio (annual return / max drawdown).
    
    Args:
        returns: Series of returns
        periods_per_year: Number of periods per year
        
    Returns:
        Calmar ratio
    """
    if len(returns) == 0:
        return 0.0
    
    # Calculate cumulative equity
    equity = (1 + returns).cumprod()
    
    # Calculate max drawdown
    max_dd, _ = calculate_max_drawdown(equity)
    
    if max_dd == 0:
        return 0.0
    
    # Annualized return
    total_return = (equity.iloc[-1] / equity.iloc[0]) - 1
    years = len(returns) / periods_per_year
    annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
    
    calmar = annual_return / max_dd
    
    return calmar


def calculate_sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calculate Sortino ratio (downside deviation only).
    
    Sortino = (mean(returns) - risk_free_rate) / downside_std * sqrt(periods_per_year)
    
    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate
        periods_per_year: Number of periods per year
        
    Returns:
        Annualized Sortino ratio
    """
    if len(returns) == 0:
        return 0.0
    
    excess_returns = returns - (risk_free_rate / periods_per_year)
    
    # Downside deviation (only negative returns)
    downside_returns = returns[returns < 0]
    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0
    
    downside_std = downside_returns.std()
    sortino = (excess_returns.mean() / downside_std) * np.sqrt(periods_per_year)
    
    return sortino


def calculate_risk_metrics(
    returns: pd.Series,
    equity_curve: Optional[pd.Series] = None,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> Dict[str, float]:
    """
    Calculate comprehensive risk metrics.
    
    Args:
        returns: Series of returns
        equity_curve: Optional cumulative equity curve (if not provided, calculated from returns)
        risk_free_rate: Annual risk-free rate
        periods_per_year: Number of periods per year
        
    Returns:
        Dictionary with all risk metrics
    """
    if equity_curve is None:
        equity_curve = (1 + returns).cumprod()
    
    max_dd, drawdown_series = calculate_max_drawdown(equity_curve)
    
    # Calculate total return
    total_return = (equity_curve.iloc[-1] / equity_curve.iloc[0]) - 1 if len(equity_curve) > 0 else 0
    
    # Annualized return
    years = len(returns) / periods_per_year
    annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
    
    metrics = {
        "total_return": total_return,
        "annual_return": annual_return,
        "volatility": calculate_volatility(returns, periods_per_year),
        "sharpe_ratio": calculate_sharpe_ratio(returns, risk_free_rate, periods_per_year),
        "sortino_ratio": calculate_sortino_ratio(returns, risk_free_rate, periods_per_year),
        "max_drawdown": max_dd,
        "calmar_ratio": calculate_calmar_ratio(returns, periods_per_year),
        "win_rate": (returns > 0).sum() / len(returns) if len(returns) > 0 else 0,
        "avg_win": returns[returns > 0].mean() if (returns > 0).sum() > 0 else 0,
        "avg_loss": returns[returns < 0].mean() if (returns < 0).sum() > 0 else 0,
        "profit_factor": abs(returns[returns > 0].sum() / returns[returns < 0].sum()) if (returns < 0).sum() != 0 else 0,
    }
    
    return metrics


def calculate_rolling_sharpe(
    returns: pd.Series,
    window: int = 252,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> pd.Series:
    """
    Calculate rolling Sharpe ratio.
    
    Args:
        returns: Series of returns
        window: Rolling window size
        risk_free_rate: Annual risk-free rate
        periods_per_year: Number of periods per year
        
    Returns:
        Series of rolling Sharpe ratios
    """
    rolling_sharpe = returns.rolling(window=window).apply(
        lambda x: calculate_sharpe_ratio(x, risk_free_rate, periods_per_year),
        raw=False
    )
    return rolling_sharpe

