#!/usr/bin/env python3
"""
SMC Trading Bot for Deriv
Main entry point for the trading bot
"""

import logging
import time
from datetime import datetime
from strategies.smc_strategy import SMCStrategy
from utils.logger import setup_logger
from config.settings import TRADING_ENABLED, LIVE_TRADING, BACKTEST_MODE

# Setup logger
logger = setup_logger(__name__)

class TradingBot:
    """
    Main trading bot controller
    """
    
    def __init__(self):
        self.strategy = SMCStrategy()
        self.running = False
    
    def start(self):
        """
        Start the trading bot
        """
        logger.info("Starting SMC Trading Bot...")
        
        # Check mode
        if BACKTEST_MODE:
            logger.info("Running in BACKTEST MODE")
            self._run_backtest_mode()
        elif not TRADING_ENABLED:
            logger.info("Trading is DISABLED. Running in analysis mode...")
            self._run_analysis_mode()
        elif LIVE_TRADING:
            logger.warning("Running in LIVE TRADING MODE")
            logger.warning("Make sure you have configured risk parameters correctly!")
            self._run_live_trading()
        else:
            logger.info("Running in PAPER TRADING MODE")
            self._run_paper_trading()
    
    def _run_backtest_mode(self):
        """
        Run backtest mode
        """
        logger.info("Backtest mode: Load historical data and run backtest")
        logger.info("Example: Use backtesting/backtest.py to run backtests")
        # TODO: Implement backtest loading
    
    def _run_analysis_mode(self):
        """
        Run analysis mode (no trading)
        """
        logger.info("Analysis mode: Scanning pairs for signals...")
        
        try:
            self.running = True
            iteration = 0
            
            while self.running:
                iteration += 1
                logger.info(f"\n--- Scan #{iteration} ---")
                
                # Initialize strategy
                if not self.strategy.initialize():
                    logger.error("Failed to initialize strategy")
                    break
                
                # Scan EUR pairs
                signals = self.strategy.scan_pairs()
                
                if signals:
                    logger.info(f"Found {len(signals)} signal(s):")
                    for signal in signals:
                        logger.info(f"  {signal['symbol']}: {signal['direction']} @ {signal['entry']:.5f}")
                else:
                    logger.info("No signals found")
                
                # Wait before next scan
                logger.info("Waiting 60 seconds for next scan...")
                time.sleep(60)
        
        except KeyboardInterrupt:
            logger.info("\nBot stopped by user")
            self.running = False
        except Exception as e:
            logger.error(f"Error in analysis mode: {e}")
        finally:
            self.strategy.shutdown()
    
    def _run_paper_trading(self):
        """
        Run paper trading mode (simulation)
        """
        logger.info("Paper trading mode: Simulating trades without real money")
        
        try:
            self.running = True
            iteration = 0
            
            while self.running:
                iteration += 1
                logger.info(f"\n--- Iteration #{iteration} ---")
                
                # Initialize strategy
                if not self.strategy.initialize():
                    logger.error("Failed to initialize strategy")
                    break
                
                # Scan pairs for signals
                signals = self.strategy.scan_pairs()
                
                if signals:
                    logger.info(f"Found {len(signals)} signal(s)")
                    
                    # Execute trades on signals
                    for signal in signals:
                        position = self.strategy.execute_trade(signal)
                        if position:
                            logger.info(f"Trade executed: {position['symbol']} {position['direction']}")
                
                # Update open positions
                current_prices = {}  # TODO: Fetch current prices
                self.strategy.update_positions(current_prices)
                
                # Log statistics
                stats = self.strategy.get_strategy_statistics()
                if stats:
                    logger.info(f"Statistics: {stats['total_trades']} trades, "
                              f"{stats['win_rate_percent']:.2f}% win rate, "
                              f"P&L: ${stats['total_pnl']:.2f}")
                
                # Wait before next iteration
                logger.info("Waiting 60 seconds for next scan...")
                time.sleep(60)
        
        except KeyboardInterrupt:
            logger.info("\nBot stopped by user")
            self.running = False
        except Exception as e:
            logger.error(f"Error in paper trading mode: {e}")
        finally:
            self.strategy.shutdown()
    
    def _run_live_trading(self):
        """
        Run live trading mode (real money)
        """
        logger.warning("LIVE TRADING - Real money at risk!")
        
        # TODO: Implement live trading
        pass
    
    def stop(self):
        """
        Stop the trading bot
        """
        logger.info("Stopping bot...")
        self.running = False

def main():
    """
    Main entry point
    """
    try:
        bot = TradingBot()
        bot.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
