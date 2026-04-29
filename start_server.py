import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('Starting stock analysis system...')
print('Python:', sys.version)
print()

try:
    from app import create_app
    app = create_app()
    print('✓ App created successfully!')
    print(f'✓ Registered routes:')
    for rule in app.url_map.iter_rules():
        print(f'  - {rule}')
    print()
    print('Starting server on http://localhost:5000 ...')
    app.run(debug=False, host='127.0.0.1', port=5000)
except Exception as e:
    print(f'✗ Error: {e}')
    import traceback
    traceback.print_exc()
