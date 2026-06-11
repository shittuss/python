import json
import websocket
import time
from datetime import datetime
import logging
from config.settings import (
    DERIV_API_URL,
    DERIV_API_TOKEN,
    DERIV_APP_ID,
    EUR_PAIRS,
    PRIMARY_TIMEFRAME,
    CANDLE_HISTORY_LIMIT
)

logger = logging.getLogger(__name__)

class DerivAPI:
    """
    Deriv API client for WebSocket communication
    """
    
    def __init__(self):
        self.ws = None
        self.req_id = 0
        self.responses = {}
        self.connected = False
        self.subscription_ids = {}
        
    def connect(self):
        """
        Establish WebSocket connection to Deriv API
        """
        try:
            self.ws = websocket.WebSocketApp(
                DERIV_API_URL,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close,
                on_open=self._on_open
            )
            logger.info("Connecting to Deriv API...")
            # Note: In production, run this in a separate thread
            # self.ws.run_forever()
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
        
        return True
    
    def disconnect(self):
        """
        Close WebSocket connection
        """
        if self.ws:
            self.ws.close()
            self.connected = False
            logger.info("Disconnected from Deriv API")
    
    def _on_open(self, ws):
        """
        Called when WebSocket connection is established
        """
        logger.info("WebSocket connection opened")
        self.connected = True
        self._authorize()
    
    def _on_message(self, ws, message):
        """
        Handle incoming WebSocket messages
        """
        try:
            data = json.loads(message)
            req_id = data.get('req_id')
            if req_id:
                self.responses[req_id] = data
        except Exception as e:
            logger.error(f"Error parsing message: {e}")
    
    def _on_error(self, ws, error):
        """
        Handle WebSocket errors
        """
        logger.error(f"WebSocket error: {error}")
        self.connected = False
    
    def _on_close(self, ws, close_status_code, close_msg):
        """
        Called when WebSocket connection closes
        """
        logger.info("WebSocket connection closed")
        self.connected = False
    
    def _get_next_req_id(self):
        """
        Get next request ID
        """
        self.req_id += 1
        return self.req_id
    
    def _send_request(self, payload):
        """
        Send request to Deriv API
        """
        if not self.ws or not self.connected:
            logger.error("Not connected to Deriv API")
            return None
        
        try:
            self.ws.send(json.dumps(payload))
            req_id = payload.get('req_id')
            # Wait for response (simplified)
            timeout = 5
            start = time.time()
            while req_id not in self.responses and (time.time() - start) < timeout:
                time.sleep(0.1)
            
            return self.responses.pop(req_id, None)
        except Exception as e:
            logger.error(f"Error sending request: {e}")
            return None
    
    def _authorize(self):
        """
        Authorize with Deriv API
        """
        payload = {
            "authorize": DERIV_API_TOKEN,
            "req_id": self._get_next_req_id()
        }
        response = self._send_request(payload)
        if response and 'authorize' in response:
            logger.info("Successfully authorized with Deriv API")
            return True
        logger.error("Authorization failed")
        return False
    
    def get_candles(self, symbol, timeframe, count=CANDLE_HISTORY_LIMIT):
        """
        Fetch historical candles for a symbol
        
        Args:
            symbol: Trading symbol (e.g., 'frxEURUSD')
            timeframe: Timeframe in minutes
            count: Number of candles to fetch
        
        Returns:
            List of candle data
        """
        payload = {
            "ticks_history": symbol,
            "adjust_start_time": 1,
            "count": count,
            "granularity": timeframe * 60,  # Convert to seconds
            "style": "candles",
            "req_id": self._get_next_req_id()
        }
        response = self._send_request(payload)
        if response and 'candles' in response:
            return response['candles']
        return []
    
    def place_order(self, contract_type, symbol, amount, duration, duration_type='m'):
        """
        Place a trade order
        
        Args:
            contract_type: 'CALL' for buy or 'PUT' for sell
            symbol: Trading symbol
            amount: Trade amount in USD
            duration: Duration value
            duration_type: 'm' for minutes, 'h' for hours, 'd' for days
        
        Returns:
            Order response
        """
        payload = {
            "buy": 1,
            "subscribe": 1,
            "contract_type": contract_type,
            "currency": "USD",
            "symbol": symbol,
            "amount": amount,
            "duration": duration,
            "duration_unit": duration_type,
            "req_id": self._get_next_req_id()
        }
        response = self._send_request(payload)
        if response and 'buy' in response:
            logger.info(f"Order placed: {response['buy']}")
            return response
        logger.error("Failed to place order")
        return None
    
    def close_position(self, contract_id):
        """
        Close an open position
        
        Args:
            contract_id: ID of the contract to close
        
        Returns:
            Close response
        """
        payload = {
            "sell": contract_id,
            "req_id": self._get_next_req_id()
        }
        response = self._send_request(payload)
        if response and 'sell' in response:
            logger.info(f"Position closed: {response['sell']}")
            return response
        logger.error("Failed to close position")
        return None
    
    def get_account_balance(self):
        """
        Get current account balance
        """
        payload = {
            "balance": 1,
            "req_id": self._get_next_req_id()
        }
        response = self._send_request(payload)
        if response and 'balance' in response:
            return response['balance'].get('balance')
        return None
