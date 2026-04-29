import pandas as pd
import numpy as np

class TechnicalIndicators:
    
    @staticmethod
    def calculate_ma(data, window=5):
        result = data.copy()
        result[f'MA_{window}'] = data['Close'].rolling(window=window).mean()
        return result
    
    @staticmethod
    def calculate_ema(data, window=12):
        result = data.copy()
        result[f'EMA_{window}'] = data['Close'].ewm(span=window, adjust=False).mean()
        return result
    
    @staticmethod
    def calculate_rsi(data, window=14):
        result = data.copy()
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        result['RSI'] = 100 - (100 / (1 + rs))
        return result
    
    @staticmethod
    def calculate_macd(data, fast=12, slow=26, signal=9):
        result = data.copy()
        ema_fast = data['Close'].ewm(span=fast, adjust=False).mean()
        ema_slow = data['Close'].ewm(span=slow, adjust=False).mean()
        result['MACD'] = ema_fast - ema_slow
        result['MACD_Signal'] = result['MACD'].ewm(span=signal, adjust=False).mean()
        result['MACD_Histogram'] = result['MACD'] - result['MACD_Signal']
        return result
    
    @staticmethod
    def calculate_bollinger_bands(data, window=20, num_std=2):
        result = data.copy()
        rolling_mean = data['Close'].rolling(window=window).mean()
        rolling_std = data['Close'].rolling(window=window).std()
        result['BB_Middle'] = rolling_mean
        result['BB_Upper'] = rolling_mean + (rolling_std * num_std)
        result['BB_Lower'] = rolling_mean - (rolling_std * num_std)
        return result
    
    @staticmethod
    def generate_signals(data):
        result = data.copy()
        result['Signal'] = 0
        
        if 'MA_5' in result.columns and 'MA_20' in result.columns:
            result.loc[result['MA_5'] > result['MA_20'], 'Signal'] = 1
            result.loc[result['MA_5'] < result['MA_20'], 'Signal'] = -1
        
        if 'RSI' in result.columns:
            result.loc[result['RSI'] < 30, 'Signal'] = 1
            result.loc[result['RSI'] > 70, 'Signal'] = -1
        
        if 'MACD' in result.columns and 'MACD_Signal' in result.columns:
            result.loc[(result['MACD'] > result['MACD_Signal']) & 
                       (result['MACD'].shift(1) <= result['MACD_Signal'].shift(1)), 'Signal'] = 1
            result.loc[(result['MACD'] < result['MACD_Signal']) & 
                       (result['MACD'].shift(1) >= result['MACD_Signal'].shift(1)), 'Signal'] = -1
        
        result['Buy_Signal'] = (result['Signal'] == 1) & (result['Signal'].shift(1) != 1)
        result['Sell_Signal'] = (result['Signal'] == -1) & (result['Signal'].shift(1) != -1)
        
        return result
    
    @staticmethod
    def get_all_indicators(data, ma_windows=[5, 10, 20], rsi_window=14, 
                          macd_fast=12, macd_slow=26, macd_signal=9):
        result = data.copy()
        
        for window in ma_windows:
            result[f'MA_{window}'] = data['Close'].rolling(window=window).mean()
        
        result = TechnicalIndicators.calculate_rsi(result, rsi_window)
        result = TechnicalIndicators.calculate_macd(result, macd_fast, macd_slow, macd_signal)
        result = TechnicalIndicators.calculate_bollinger_bands(result)
        result = TechnicalIndicators.generate_signals(result)
        
        return result
    
    @staticmethod
    def indicators_to_json(data):
        result = []
        for idx, row in data.iterrows():
            item = {
                "timestamp": idx.strftime("%Y-%m-%d %H:%M:%S"),
                "close": float(row["Close"]) if pd.notna(row["Close"]) else None
            }
            
            if 'MA_5' in row and pd.notna(row['MA_5']):
                item["ma_5"] = float(row['MA_5'])
            if 'MA_10' in row and pd.notna(row['MA_10']):
                item["ma_10"] = float(row['MA_10'])
            if 'MA_20' in row and pd.notna(row['MA_20']):
                item["ma_20"] = float(row['MA_20'])
            if 'RSI' in row and pd.notna(row['RSI']):
                item["rsi"] = float(row['RSI'])
            if 'MACD' in row and pd.notna(row['MACD']):
                item["macd"] = float(row['MACD'])
            if 'MACD_Signal' in row and pd.notna(row['MACD_Signal']):
                item["macd_signal"] = float(row['MACD_Signal'])
            if 'MACD_Histogram' in row and pd.notna(row['MACD_Histogram']):
                item["macd_histogram"] = float(row['MACD_Histogram'])
            if 'BB_Upper' in row and pd.notna(row['BB_Upper']):
                item["bb_upper"] = float(row['BB_Upper'])
            if 'BB_Middle' in row and pd.notna(row['BB_Middle']):
                item["bb_middle"] = float(row['BB_Middle'])
            if 'BB_Lower' in row and pd.notna(row['BB_Lower']):
                item["bb_lower"] = float(row['BB_Lower'])
            if 'Buy_Signal' in row:
                item["buy_signal"] = bool(row['Buy_Signal'])
            if 'Sell_Signal' in row:
                item["sell_signal"] = bool(row['Sell_Signal'])
            
            result.append(item)
        return result
