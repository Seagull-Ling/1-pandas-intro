import sys
print('Python version:', sys.version)

print('\n=== Testing data loader ===')
try:
    from app.data.data_loader import DataLoader
    import os
    loader = DataLoader(os.path.dirname(os.path.abspath(__file__)))
    data = loader.load_csv()
    print('Data loaded successfully!')
    print(f'Rows: {len(data)}')
    print(f'Columns: {list(data.columns)}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

print('\n=== Testing technical indicators ===')
try:
    from app.indicators.technical_indicators import TechnicalIndicators
    trading_data = loader.get_trading_hour_data()
    indicators_data = TechnicalIndicators.get_all_indicators(trading_data)
    print('Indicators calculated successfully!')
    new_cols = list(set(indicators_data.columns) - set(trading_data.columns))
    print(f'New columns added: {new_cols}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

print('\n=== Testing ML predictor ===')
try:
    from app.ml.predictor import StockPredictor
    predictor = StockPredictor()
    training_result = predictor.train(trading_data)
    print('Model trained!')
    print(f'Train_score: {training_result["train_score"]:.4f}')
    print(f'test_score: {training_result["test_score"]:.4f}')
    
    predictions = predictor.predict_next(trading_data, 5)
    print(f'Next 5 predictions generated: {len(predictions)}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

print('\n=== Testing Flask app ===')
try:
    from app import create_app
    app = create_app()
    print('Flask app created successfully!')
    print(f'Routes: {[r.rule for r in app.url_map.iter_rules()]}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

print('\n=== All tests completed ===')
