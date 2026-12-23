"""Track B candidate v6: intraday trend confirmed by lagged FII index-futures positioning.
The daily positioning row is shifted by one session before it is mapped to intraday bars.
This combines a price trend signal with a distinct participant-positioning input.
"""
import numpy as np
import pandas as pd

NAME = "Intraday EMA momentum + prior-day FII futures positioning"
PARAMS = {
    "fast_ema": 24,
    "slow_ema": 96,
    "trend_ema": 200,
    "fii_lookback": 40,
    "fii_z_min": 0.25,
    "vix_cut": 25.0,
}


def _lagged_daily(series, days):
    s = series.copy()
    s.index = pd.to_datetime(s.index).normalize()
    s = s.groupby(level=0).last().sort_index()
    all_days = s.index.union(pd.DatetimeIndex(days)).sort_values()
    return s.reindex(all_days).ffill().shift(1).reindex(pd.DatetimeIndex(days)).to_numpy()


def signal(bars, ext):
    p = PARAMS
    c = bars.close.astype(float)
    fast = c.ewm(span=p["fast_ema"], adjust=False, min_periods=p["fast_ema"]).mean()
    slow = c.ewm(span=p["slow_ema"], adjust=False, min_periods=p["slow_ema"]).mean()
    trend = c.ewm(span=p["trend_ema"], adjust=False, min_periods=p["trend_ema"]).mean()

    # Price momentum is confirmed by the previous session's FII index-futures net position.
    if {"fii_idxfut_long", "fii_idxfut_short"}.issubset(ext.columns):
        net = ext["fii_idxfut_long"].astype(float) - ext["fii_idxfut_short"].astype(float)
        mu = net.rolling(p["fii_lookback"], min_periods=max(10, p["fii_lookback"]//2)).mean()
        sd = net.rolling(p["fii_lookback"], min_periods=max(10, p["fii_lookback"]//2)).std().replace(0, np.nan)
        z = (net-mu)/sd
        days = pd.DatetimeIndex(bars.index.normalize().unique())
        zday = _lagged_daily(z, days)
        zbar = pd.Series(bars.index.normalize(), index=bars.index).map(pd.Series(zday, index=days)).to_numpy()
    else:
        zbar = np.zeros(len(bars), dtype=float)

    bullish = (fast > slow) & (c > trend) & (zbar >= p["fii_z_min"])
    bearish = (fast < slow) & (c < trend) & (zbar <= -p["fii_z_min"])
    pos = np.where(bullish, 1.0, np.where(bearish, -1.0, 0.0))

    # Reduce exposure when the prior day's VIX close is elevated.
    if "vix_close" in ext.columns and len(ext):
        days = pd.DatetimeIndex(bars.index.normalize().unique())
        vix_day = _lagged_daily(ext["vix_close"].astype(float), days)
        vix_bar = pd.Series(bars.index.normalize(), index=bars.index).map(pd.Series(vix_day, index=days)).to_numpy()
        pos *= np.where(np.isfinite(vix_bar) & (vix_bar >= p["vix_cut"]), 0.5, 1.0)

    pos[:max(200, p["trend_ema"])] = 0.0
    return np.clip(np.nan_to_num(pos), -1.0, 1.0)
