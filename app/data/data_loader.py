import pandas as pd
import numpy as np
from datetime import datetime
import os

class DataLoader:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.data = None
        
    def load_csv(self, filename="aapl.csv"):
        file_path = os.path.join(self.data_dir, filename)
        
        UNIX_EPOCH = datetime(1970, 1, 1, 0, 0)
        
        def convert_time(timestamp_raw, date):
            delta = datetime.utcfromtimestamp(timestamp_raw) - UNIX_EPOCH
            return date + delta
        
        self.data = pd.read_csv(
            file_path,
            names=["timestamp_raw", "Open", "High", "Low", "Close", "Volume", "Extra"],
            index_col=False
        )
        
        self.data = self.data.drop("Extra", axis=1)
        
        self.data.index = pd.Index(
            map(lambda x: convert_time(x, datetime(2015, 8, 3)), 
                self.data["timestamp_raw"] / 1000)
        )
        
        self.data = self.data.drop("timestamp_raw", axis=1)
        
        self.data[["Open", "High", "Low", "Close"]] = \
            self.data[["Open", "High", "Low", "Close"]] / 10000
        
        return self.data
    
    def get_trading_hour_data(self):
        if self.data is None:
            self.load_csv()
        return self.data["2015-08-03 09:30":"2015-08-03 15:29"]
    
    def get_data_by_time_range(self, start_time, end_time):
        if self.data is None:
            self.load_csv()
        return self.data[start_time:end_time]
    
    def get_statistics(self, data=None):
        if data is None:
            data = self.get_trading_hour_data()
        
        stats = {
            "price": {
                "open": float(data["Open"].iloc[0]),
                "high": float(data["High"].max()),
                "low": float(data["Low"].min()),
                "close": float(data["Close"].iloc[-1]),
                "mean": float(data["Close"].mean()),
                "std": float(data["Close"].std())
            },
            "volume": {
                "total": int(data["Volume"].sum()),
                "mean": float(data["Volume"].mean()),
                "max": int(data["Volume"].max()),
                "min": int(data["Volume"].min())
            },
            "price_change": {
                "total": float(data["Close"].iloc[-1] - data["Open"].iloc[0]),
                "percent": float((data["Close"].iloc[-1] - data["Open"].iloc[0]) / data["Open"].iloc[0] * 100),
                "max_change": float(data["Close"].diff().max()),
                "min_change": float(data["Close"].diff().min())
            }
        }
        return stats
    
    def get_available_stocks(self):
        return ["AAPL"]
    
    def data_to_json(self, data):
        result = []
        for idx, row in data.iterrows():
            result.append({
                "timestamp": idx.strftime("%Y-%m-%d %H:%M:%S"),
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"])
            })
        return result
