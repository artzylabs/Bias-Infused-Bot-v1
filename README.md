Bias-Infused Bot v1 – Forge Edition

A compact simulation framework for testing mean-reversion trading signals with realistic execution costs.
This project shows how trading edges behave once you include spreads, slippage, queue effects, and commissions.
It’s an educational sandbox — not a live trading system.

Overview

The bot generates a mean-reversion signal from OHLCV data, simulates passive limit-order execution, and measures real PnL using the actual next-bar move.
It helps quantify how much of a strategy’s “edge” survives real-world friction.

Key ideas:

Passive entries earn half the spread if filled

Aggressive exits cross the book

Fill probability depends on queue depth, order size, and TIF

Commissions and spreads are applied realistically

Quick Start
# Create a virtual environment
python -m venv .venv
. .venv/Scripts/activate       # or: source .venv/bin/activate (mac/linux)

# Install dependencies
pip install -r requirements.txt

# Fetch 5-minute AAPL sample data (last 60 days)
python scripts/fetch_ohlc.py

# Run the bot
python main.py data/aapl_ohlcv.csv

Output Example
{
  "total_trades": 4632,
  "filled_trades": 2950,
  "fill_rate": 0.64,
  "avg_net_$per_share_on_filled": 0.0021,
  "total_net_$": 6200.54
}


Trade-level details are automatically saved to:

results/trades.csv

Disclaimer

This project is for research and educational purposes only.
It does not execute real trades or provide financial advice.