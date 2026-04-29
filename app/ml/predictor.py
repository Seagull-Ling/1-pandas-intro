import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta

class StockPredictor:
    def __init__(self):
        self.model = LinearRegression()
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def prepare_features(self, data, window=10):
        result = data.copy()
        
        result['Returns'] = result['Close'].pct_change()
        result['Price_Change'] = result['Close'].diff()
        
        for i in range(1, window + 1):
            result[f'Lag_{i}'] = result['Close'].shift(i)
            result[f'Return_Lag_{i}'] = result['Returns'].shift(i)
        
        result['MA_5'] = result['Close'].rolling(window=5).mean()
        result['MA_10'] = result['Close'].rolling(window=10).mean()
        result['MA_20'] = result['Close'].rolling(window=20).mean()
        
        result['Volatility'] = result['Returns'].rolling(window=10).std()
        result['Volume_Change'] = result['Volume'].pct_change()
        
        result['Target'] = result['Close'].shift(-1)
        
        return result.dropna()
    
    def train(self, data, test_size=0.2):
        prepared_data = self.prepare_features(data)
        
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume',
                       'Returns', 'Price_Change', 'MA_5', 'MA_10', 'MA_20',
                       'Volatility', 'Volume_Change']
        for i in range(1, 4):
            feature_cols.append(f'Lag_{i}')
            feature_cols.append(f'Return_Lag_{i}')
        
        existing_cols = [col for col in feature_cols if col in prepared_data.columns]
        
        X = prepared_data[existing_cols].values
        y = prepared_data['Target'].values
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, shuffle=False
        )
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model.fit(X_train_scaled, y_train)
        
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        self.is_trained = True
        
        return {
            'train_score': float(train_score),
            'test_score': float(test_score),
            'train_samples': len(X_train),
            'test_samples': len(X_test)
        }
    
    def predict_next(self, data, n_steps=1):
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        prepared_data = self.prepare_features(data)
        
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume',
                       'Returns', 'Price_Change', 'MA_5', 'MA_10', 'MA_20',
                       'Volatility', 'Volume_Change']
        for i in range(1, 4):
            feature_cols.append(f'Lag_{i}')
            feature_cols.append(f'Return_Lag_{i}')
        
        existing_cols = [col for col in feature_cols if col in prepared_data.columns]
        
        last_row = prepared_data.iloc[-1][existing_cols].values.reshape(1, -1)
        last_row_scaled = self.scaler.transform(last_row)
        
        predictions = []
        last_index = prepared_data.index[-1]
        
        for i in range(n_steps):
            pred = self.model.predict(last_row_scaled)
            predictions.append({
                'step': i + 1,
                'predicted_price': float(pred[0]),
                'timestamp': (last_index + timedelta(seconds=i + 1)).strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return predictions
    
    def predict_and_visualize(self, data, n_predictions=50):
        if not self.is_trained:
            self.train(data)
        
        prepared_data = self.prepare_features(data)
        
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume',
                       'Returns', 'Price_Change', 'MA_5', 'MA_10', 'MA_20',
                       'Volatility', 'Volume_Change']
        for i in range(1, 4):
            feature_cols.append(f'Lag_{i}')
            feature_cols.append(f'Return_Lag_{i}')
        
        existing_cols = [col for col in feature_cols if col in prepared_data.columns]
        
        X = prepared_data[existing_cols].values
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        historical_data = []
        for idx, (actual, pred) in enumerate(zip(prepared_data['Close'].values, predictions)):
            historical_data.append({
                'timestamp': prepared_data.index[idx].strftime("%Y-%m-%d %H:%M:%S"),
                'actual': float(actual),
                'predicted': float(pred)
            })
        
        future_predictions = self.predict_next(data, n_predictions)
        
        return {
            'historical': historical_data,
            'future': future_predictions,
            'last_actual': float(prepared_data['Close'].iloc[-1]),
            'first_future_prediction': float(future_predictions[0]['predicted_price']) if future_predictions else None
        }
    
    def get_model_info(self):
        if not self.is_trained:
            return {'status': 'Not trained'}
        
        return {
            'status': 'Trained',
            'model_type': 'Linear Regression',
            'coefficients': [float(c) for c in self.model.coef_],
            'intercept': float(self.model.intercept_)
        }
