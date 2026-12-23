"""Track B candidate v2: multi-timeframe EMA trend with prior-day VIX risk filter.

The signal is decided at each 15-minute close and the engine fills next bar open.
Only prior-day daily VIX is used, so the strategy does not use same-day daily data.
"""
import numpy as np
import pandas as pd

NAME = "Multi-timeframe EMA Trend + Prior-day VIX Filter"

# All tunable numeric values are kept here (maximum 6).
PARAMS = {
    "fast_ema": 20,
    "slow_ema": 80,
    "trend_ema": 200,
    "vix_reduce_level": 24.0,
}


def signal(bars, ext):
    p = PARAMS
    close = bars["close"].astype(float)

    # Intraday trend: fast/slow alignment plus a slower directional filter.
    fast = close.ewm(span=p["fast_ema"], adjust=False,
                     min_periods=p["fast_ema"]).mean()
    slow = close.ewm(span=p["slow_ema"], adjust=False,
                     min_periods=p["slow_ema"]).mean()
    trend = close.ewm(span=p["trend_ema"], adjust=False,
                      min_periods=p["trend_ema"]).mean()

    long_ok = (fast > slow) & (close > trend)
    short_ok = (fast < slow) & (close < trend)
    raw = np.select([long_ok, short_ok], [1.0, -1.0], default=0.0)

    # Daily VIX is only available after that date's close. Shift it one day
    # before mapping it onto intraday bars to avoid look-ahead bias.
    if "vix_close" in ext.columns and len(ext):
        vix = ext["vix_close"].astype(float).dropna().sort_index()
        bar_days = pd.DatetimeIndex(bars.index.normalize().unique()).sort_values()
        calendar = vix.index.union(bar_days).sort_values()
        prior_vix = vix.reindex(calendar).ffill().shift(1).reindex(bar_days)
        vix_by_day = pd.Series(prior_vix.to_numpy(), index=bar_days)
        vix_for_bar = pd.Series(bars.index.normalize(), index=bars.index).map(vix_by_day)
        # In a high-volatility regime, retain the direction but cut exposure.
        risk_scale = np.where(vix_for_bar.to_numpy() >= p["vix_reduce_level"], 0.5, 1.0)
        risk_scale = np.where(pd.isna(vix_for_bar.to_numpy()), 1.0, risk_scale)
    else:
        risk_scale = np.ones(len(bars), dtype=float)

    # No leverage: keep the first 200 bars flat while the trend filters warm up.
    position = raw.astype(float) * risk_scale
    position[:max(p["trend_ema"], 200)] = 0.0
    return np.clip(position, -1.0, 1.0)
