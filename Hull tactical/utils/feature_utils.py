"""
Feature engineering utilities for technical indicators and market features.
Includes RSI, MACD, Bollinger Bands, ATR, ADX, Hull Moving Average, and more.
"""

import numpy as np
import pandas as pd
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


def calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI).
    
    RSI = 100 - (100 / (1 + RS))
    where RS = Average Gain / Average Loss over period
    
    Args:
        prices: Price series
        period: Lookback period (default 14)
        
    Returns:
        RSI values (0-100)
    """
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_macd(
    prices: pd.Series,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9
) -> pd.DataFrame:
    """
    Calculate MACD (Moving Average Convergence Divergence).
    
    MACD = EMA(fast) - EMA(slow)
    Signal = EMA(MACD, signal_period)
    Histogram = MACD - Signal
    
    Args:
        prices: Price series
        fast_period: Fast EMA period
        slow_period: Slow EMA period
        signal_period: Signal line EMA period
        
    Returns:
        DataFrame with columns: macd, signal, histogram
    """
    ema_fast = prices.ewm(span=fast_period, adjust=False).mean()
    ema_slow = prices.ewm(span=slow_period, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal = macd.ewm(span=signal_period, adjust=False).mean()
    histogram = macd - signal
    
    return pd.DataFrame({
        "macd": macd,
        "macd_signal": signal,
        "macd_histogram": histogram
    })


def calculate_bollinger_bands(
    prices: pd.Series,
    period: int = 20,
    num_std: float = 2.0
) -> pd.DataFrame:
    """
    Calculate Bollinger Bands.
    
    Middle Band = SMA(period)
    Upper Band = Middle + (num_std * std)
    Lower Band = Middle - (num_std * std)
    
    Args:
        prices: Price series
        period: Moving average period
        num_std: Number of standard deviations
        
    Returns:
        DataFrame with columns: bb_middle, bb_upper, bb_lower, bb_width, bb_pctb
    """
    sma = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    
    upper = sma + (num_std * std)
    lower = sma - (num_std * std)
    width = (upper - lower) / sma
    pctb = (prices - lower) / (upper - lower)  # %B indicator
    
    return pd.DataFrame({
        "bb_middle": sma,
        "bb_upper": upper,
        "bb_lower": lower,
        "bb_width": width,
        "bb_pctb": pctb
    })


def calculate_atr(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Average True Range (ATR).
    
    True Range = max(high-low, abs(high-prev_close), abs(low-prev_close))
    ATR = SMA(True Range, period)
    
    Args:
        high: High price series
        low: Low price series
        close: Close price series
        period: ATR period
        
    Returns:
        ATR values
    """
    high_low = high - low
    high_close = np.abs(high - close.shift())
    low_close = np.abs(low - close.shift())
    
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = true_range.rolling(window=period).mean()
    
    return atr


def calculate_adx(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Average Directional Index (ADX).
    
    ADX measures trend strength (0-100).
    
    Args:
        high: High price series
        low: Low price series
        close: Close price series
        period: ADX period
        
    Returns:
        ADX values
    """
    # Calculate +DM and -DM
    plus_dm = high.diff()
    minus_dm = -low.diff()
    
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    # Calculate True Range
    atr = calculate_atr(high, low, close, period)
    
    # Calculate +DI and -DI
    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
    
    # Calculate DX
    dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di)
    
    # Calculate ADX
    adx = dx.rolling(window=period).mean()
    
    return adx


def calculate_hull_moving_average(
    prices: pd.Series,
    period: int = 14
) -> pd.Series:
    """
    Calculate Hull Moving Average (HMA).
    
    HMA reduces lag compared to traditional moving averages.
    
    Args:
        prices: Price series
        period: HMA period
        
    Returns:
        HMA values
    """
    # WMA(period/2) on prices
    wma_half = prices.ewm(span=int(period/2), adjust=False).mean()
    
    # WMA(period) on prices
    wma_full = prices.ewm(span=period, adjust=False).mean()
    
    # 2 * WMA(period/2) - WMA(period)
    raw_hma = 2 * wma_half - wma_full
    
    # WMA(sqrt(period)) on raw HMA
    sqrt_period = int(np.sqrt(period))
    hma = raw_hma.ewm(span=sqrt_period, adjust=False).mean()
    
    return hma


def calculate_momentum_features(
    prices: pd.Series,
    periods: List[int] = [1, 5, 10, 20]
) -> pd.DataFrame:
    """
    Calculate momentum features (rate of change).
    
    Args:
        prices: Price series
        periods: List of lookback periods
        
    Returns:
        DataFrame with momentum features
    """
    features = {}
    for period in periods:
        features[f"momentum_{period}"] = prices.pct_change(period)
        features[f"roc_{period}"] = (prices / prices.shift(period) - 1) * 100
    
    return pd.DataFrame(features)


def calculate_volatility_features(
    prices: pd.Series,
    periods: List[int] = [5, 10, 20, 60]
) -> pd.DataFrame:
    """
    Calculate volatility features (rolling standard deviation).
    
    Args:
        prices: Price series
        periods: List of rolling window periods
        
    Returns:
        DataFrame with volatility features
    """
    features = {}
    returns = prices.pct_change()
    
    for period in periods:
        features[f"volatility_{period}"] = returns.rolling(window=period).std()
        features[f"realized_vol_{period}"] = returns.rolling(window=period).std() * np.sqrt(252)  # Annualized
    
    return pd.DataFrame(features)


def calculate_lag_features(
    series: pd.Series,
    lags: List[int] = [1, 5, 10, 20]
) -> pd.DataFrame:
    """
    Calculate lagged features.
    
    Args:
        series: Series to lag
        lags: List of lag periods
        
    Returns:
        DataFrame with lagged features
    """
    features = {}
    for lag in lags:
        features[f"lag_{lag}"] = series.shift(lag)
    
    return pd.DataFrame(features)


def calculate_rolling_statistics(
    series: pd.Series,
    window: int = 20,
    stats: List[str] = ["mean", "std", "min", "max"]
) -> pd.DataFrame:
    """
    Calculate rolling statistics.
    
    Args:
        series: Series to calculate statistics on
        window: Rolling window size
        stats: List of statistics to calculate
        
    Returns:
        DataFrame with rolling statistics
    """
    features = {}
    rolling = series.rolling(window=window)
    
    if "mean" in stats:
        features[f"rolling_mean_{window}"] = rolling.mean()
    if "std" in stats:
        features[f"rolling_std_{window}"] = rolling.std()
    if "min" in stats:
        features[f"rolling_min_{window}"] = rolling.min()
    if "max" in stats:
        features[f"rolling_max_{window}"] = rolling.max()
    if "median" in stats:
        features[f"rolling_median_{window}"] = rolling.median()
    
    return pd.DataFrame(features)


def add_time_features(df: pd.DataFrame, date_col: Optional[str] = None) -> pd.DataFrame:
    """
    Add time-based features (day of week, month, quarter, etc.).
    
    Args:
        df: DataFrame with date column
        date_col: Name of date column. If None, tries to find it automatically.
        
    Returns:
        DataFrame with added time features
    """
    if date_col is None:
        # Try to find date column
        date_cols = [col for col in df.columns if "date" in col.lower() or "time" in col.lower()]
        if not date_cols:
            logger.warning("No date column found. Skipping time features.")
            return pd.DataFrame()
        date_col = date_cols[0]
    
    if date_col not in df.columns:
        logger.warning(f"Date column '{date_col}' not found. Skipping time features.")
        return pd.DataFrame()
    
    # Convert to datetime
    dates = pd.to_datetime(df[date_col], errors='coerce')
    
    features = pd.DataFrame({
        "day_of_week": dates.dt.dayofweek,
        "day_of_month": dates.dt.day,
        "month": dates.dt.month,
        "quarter": dates.dt.quarter,
        "is_weekend": (dates.dt.dayofweek >= 5).astype(int),
        "is_month_start": dates.dt.is_month_start.astype(int),
        "is_month_end": dates.dt.is_month_end.astype(int),
    })
    
    return features

