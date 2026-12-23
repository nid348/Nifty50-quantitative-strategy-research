# NIFTY 50 Quantitative Strategy Research

A Python-based quantitative trading research project focused on developing, implementing, and evaluating systematic trading strategies for NIFTY 50 using 15-minute market data.

## Overview

This project explores different rule-based trading strategies using technical indicators and market information. It focuses on understanding how strategy design, market filters, and risk management affect trading performance.

Three strategies are implemented and evaluated using historical NIFTY 50 data.

## Strategies

### 1. EMA Crossover with ADX and ATR

- Uses fast and slow EMA crossovers to identify trading signals.
- Applies an ADX filter to confirm trend strength.
- Uses ATR-based trailing exits for risk management.

### 2. Multi-Timeframe EMA with VIX Filter

- Uses multiple EMA periods to identify the broader market trend.
- Combines different timeframes to filter trading signals.
- Uses prior-day VIX levels to adjust market exposure during periods of higher volatility.

### 3. EMA Momentum with FII and VIX Filters

- Uses EMA-based momentum signals to identify market direction.
- Incorporates prior-day FII index futures positioning as an additional market filter.
- Adjusts exposure based on VIX levels to account for changing volatility.

## Performance Evaluation

The strategies are evaluated using the following metrics:

| Metric | Purpose |
|---|---|
| CAGR | Measures annualized portfolio growth |
| Sharpe Ratio | Evaluates risk-adjusted returns |
| Maximum Drawdown | Measures the largest peak-to-trough decline |
| Equity Curve | Tracks portfolio value over time |

### Strategy Results

| Strategy | CAGR | Sharpe Ratio | Maximum Drawdown |
|---|---:|---:|---:|
| EMA + ADX + ATR | 10.0% | 1.49 | -9.9% |
| EMA + VIX | 14.7% | 1.17 | Not reported |
| EMA + FII + VIX | 11.7% | 1.17 | Not reported |

*These are historical backtest results and do not guarantee future performance.*

## Tech Stack

- **Language:** Python
- **Data Analysis:** Pandas, NumPy
- **Technical Analysis:** EMA, ADX, ATR, VIX
- **Visualization:** Matplotlib
- **Evaluation:** CAGR, Sharpe Ratio, Maximum Drawdown

## Repository Structure

```text
nifty50-quantitative-strategy-research/
│
├── README.md
├── requirements.txt
│
├── strategies/
│   ├── strategy_v1_ema_adx_atr.py
│   ├── strategy_v2_ema_vix.py
│   └── strategy_v3_ema_fii_vix.py
│
├── results/
│   └── strategy_metrics.csv
│
└── docs/
    └── methodology.md
```

## Key Learnings

- Designing rule-based quantitative trading strategies.
- Applying technical indicators to identify market trends and momentum.
- Using volatility and institutional positioning as market filters.
- Evaluating strategies through risk-adjusted performance metrics.
- Understanding the trade-off between returns, volatility, and drawdowns.

## Disclaimer

This project is for educational and research purposes only. Historical backtesting results are not indicative of future performance. It is not financial advice or a recommendation to trade.****
