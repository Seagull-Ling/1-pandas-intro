import sys
print('Step 1: Basic imports...')
print(f'Python: {sys.version}')

print('\nStep 2: Importing Flask...')
try:
    import flask
    print(f'  ✓ Flask version: {flask.__version__}')
except Exception as e:
    print(f'  ✗ Failed: {e}')

print('\nStep 3: Importing data modules...')
try:
    from app.data.data_loader import DataLoader
    print('  ✓ DataLoader imported')
except Exception as e:
    print(f'  ✗ Failed: {e}')
    import traceback
    traceback.print_exc()

print('\nStep 4: Importing indicators...')
try:
    from app.indicators.technical_indicators import TechnicalIndicators
    print('  ✓ TechnicalIndicators imported')
except Exception as e:
    print(f'  ✗ Failed: {e}')
    import traceback
    traceback.print_exc()

print('\nStep 5: Importing ML...')
try:
    from app.ml.predictor import StockPredictor
    print('  ✓ StockPredictor imported')
except Exception as e:
    print(f'  ✗ Failed: {e}')
    import traceback
    traceback.print_exc()

print('\nStep 6: Importing routes (this imports matplotlib)...')
try:
    from app.routes import main
    print('  ✓ Routes imported')
except Exception as e:
    print(f'  ✗ Failed: {e}')
    import traceback
    traceback.print_exc()

print('\nStep 7: Creating app...')
try:
    from app import create_app
    app = create_app()
    print('  ✓ App created')
except Exception as e:
    print(f'  ✗ Failed: {e}')
    import traceback
    traceback.print_exc()

print('\n=== All tests completed ===')
