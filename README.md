# SMC Trading Bot for Deriv

A Smart Money Concept (SMC) trading bot designed for Deriv platform, focusing on EUR currency pairs.

## Features

- Smart Money Concept analysis (Order Blocks, Liquidity Levels, Market Structure)
- Real-time EUR pair trading (EUR/USD, EUR/GBP, EUR/JPY, etc.)
- Configurable risk management and risk-to-reward ratios
- Deriv API integration
- Position management and order execution
- Trade logging and performance tracking

## Project Structure

```
├── config/
│   ├── settings.py          # Configuration and credentials
│   └── risk_params.py       # Risk management parameters
├── core/
│   ├── deriv_api.py         # Deriv API connection
│   ├── smc_analyzer.py      # SMC analysis logic
│   └── order_manager.py     # Order execution and management
├── strategies/
│   └── smc_strategy.py      # Main SMC trading strategy
├── utils/
│   ├── indicators.py        # Technical indicators
│   └── logger.py            # Logging utilities
├── backtesting/
│   └── backtest.py          # Backtesting framework
├── main.py                  # Main bot entry point
├── requirements.txt         # Python dependencies
└── .env.example             # Environment variables template
```

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure your Deriv API credentials in `.env`
4. Set risk parameters in `config/risk_params.py`
5. Run: `python main.py`

## Configuration

Edit `config/risk_params.py` to set:
- Account size
- Risk per trade (%)
- Risk-to-reward ratio
- Maximum daily loss limit
- Position sizing rules

## Trading Strategy

The bot identifies:
- **Order Blocks**: Areas of past buying/selling pressure
- **Liquidity Levels**: Support/resistance zones where smart money operates
- **Market Structure**: Higher Highs/Higher Lows and Lower Highs/Lower Lows
- **Entry Signals**: When price rejects liquidity and returns to order blocks
- **Exit Signals**: Take profit at liquidity levels or stop loss at structure breaks

## Risk Management

- Fixed risk per trade
- Dynamic position sizing based on volatility
- Stop loss at structure breaks
- Take profit at identified liquidity levels
- Daily loss limits
- Maximum open positions control

## Backtesting

Run backtests to validate the strategy:
```bash
python backtesting/backtest.py
```

## Disclaimer

Trade at your own risk. This bot is for educational and research purposes. Always use proper risk management and never risk more than you can afford to lose.
