import os
import io
import base64
from flask import Blueprint, render_template, jsonify, request, send_file
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
from datetime import datetime
import numpy as np

from app.data.data_loader import DataLoader
from app.indicators.technical_indicators import TechnicalIndicators
from app.ml.predictor import StockPredictor

PDFGenerator = None
try:
    from app.reports.pdf_generator import PDFGenerator
except ImportError:
    pass

bp = Blueprint('main', __name__)

data_loader = None
predictor = None

def get_data_loader(app):
    global data_loader
    if data_loader is None:
        data_loader = DataLoader(app.config['DATA_DIR'])
    return data_loader

def get_predictor():
    global predictor
    if predictor is None:
        predictor = StockPredictor()
    return predictor

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/api/stocks', methods=['GET'])
def get_stocks():
    return jsonify({'stocks': ['AAPL']})

@bp.route('/api/data', methods=['GET'])
def get_stock_data():
    from flask import current_app
    loader = get_data_loader(current_app)
    loader.load_csv()
    
    data = loader.get_trading_hour_data()
    
    start_time = request.args.get('start')
    end_time = request.args.get('end')
    
    if start_time and end_time:
        try:
            data = loader.get_data_by_time_range(start_time, end_time)
        except:
            pass
    
    stats = loader.get_statistics(data)
    chart_data = loader.data_to_json(data)
    
    return jsonify({
        'statistics': stats,
        'data': chart_data,
        'start_time': data.index[0].strftime("%Y-%m-%d %H:%M:%S"),
        'end_time': data.index[-1].strftime("%Y-%m-%d %H:%M:%S"),
        'data_points': len(data)
    })

@bp.route('/api/indicators', methods=['GET'])
def get_indicators():
    from flask import current_app
    loader = get_data_loader(current_app)
    loader.load_csv()
    data = loader.get_trading_hour_data()
    
    indicators_data = TechnicalIndicators.get_all_indicators(data)
    result = TechnicalIndicators.indicators_to_json(indicators_data)
    
    rsi_data = []
    macd_data = []
    bb_data = []
    
    for item in result:
        if 'rsi' in item:
            rsi_data.append({
                'timestamp': item['timestamp'],
                'rsi': item['rsi']
            })
        if 'macd' in item and 'macd_signal' in item:
            macd_data.append({
                'timestamp': item['timestamp'],
                'macd': item['macd'],
                'macd_signal': item['macd_signal'],
                'macd_histogram': item['macd_histogram']
            })
        if 'bb_upper' in item and 'bb_middle' in item and 'bb_lower' in item:
            bb_data.append({
                'timestamp': item['timestamp'],
                'bb_upper': item['bb_upper'],
                'bb_middle': item['bb_middle'],
                'bb_lower': item['bb_lower']
            })
    
    buy_signals = [item for item in result if item.get('buy_signal')]
    sell_signals = [item for item in result if item.get('sell_signal')]
    
    return jsonify({
        'price_with_ma': result,
        'rsi': rsi_data,
        'macd': macd_data,
        'bollinger': bb_data,
        'buy_signals': buy_signals,
        'sell_signals': sell_signals
    })

@bp.route('/api/predict', methods=['GET', 'POST'])
def predict():
    from flask import current_app
    loader = get_data_loader(current_app)
    predictor = get_predictor()
    
    loader.load_csv()
    data = loader.get_trading_hour_data()
    
    n_predictions = 50
    if request.method == 'POST':
        n_predictions = request.json.get('n_predictions', 50)
    else:
        n_predictions = int(request.args.get('n', 50))
    
    training_result = predictor.train(data)
    
    prediction_result = predictor.predict_and_visualize(data, n_predictions)
    
    model_info = predictor.get_model_info()
    
    return jsonify({
        'training_info': training_result,
        'prediction': prediction_result,
        'model_info': model_info
    })

@bp.route('/api/chart/<chart_type>', methods=['GET'])
def get_chart(chart_type):
    from flask import current_app
    loader = get_data_loader(current_app)
    loader.load_csv()
    data = loader.get_trading_hour_data()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if chart_type == 'price':
        ax.plot(data.index, data['Close'], label='Close Price', color='blue')
        ax.set_title('Stock Price (AAPL)')
        ax.set_ylabel('Price ($)')
        ax.legend()
        
    elif chart_type == 'volume':
        ax.bar(data.index, data['Volume'], label='Volume', color='orange', alpha=0.7)
        ax.set_title('Trading Volume')
        ax.set_ylabel('Volume')
        ax.legend()
        
    elif chart_type == 'indicators':
        data_with_indicators = TechnicalIndicators.get_all_indicators(data)
        ax.plot(data_with_indicators.index, data_with_indicators['Close'], label='Price', color='blue')
        ax.plot(data_with_indicators.index, data_with_indicators['MA_5'], label='MA 5', color='orange')
        ax.plot(data_with_indicators.index, data_with_indicators['MA_20'], label='MA 20', color='green')
        ax.set_title('Price with Moving Averages')
        ax.set_ylabel('Price ($)')
        ax.legend()
        
    elif chart_type == 'rsi':
        data_with_rsi = TechnicalIndicators.calculate_rsi(data)
        ax.plot(data_with_rsi.index, data_with_rsi['RSI'], label='RSI', color='purple')
        ax.axhline(y=70, color='red', linestyle='--', label='Overbought (70)')
        ax.axhline(y=30, color='green', linestyle='--', label='Oversold (30)')
        ax.set_title('RSI Indicator')
        ax.set_ylabel('RSI')
        ax.set_ylim(0, 100)
        ax.legend()
        
    elif chart_type == 'macd':
        data_with_macd = TechnicalIndicators.calculate_macd(data)
        ax.plot(data_with_macd.index, data_with_macd['MACD'], label='MACD', color='blue')
        ax.plot(data_with_macd.index, data_with_macd['MACD_Signal'], label='Signal Line', color='orange')
        colors = ['green' if x > 0 else 'red' for x in data_with_macd['MACD_Histogram']]
        ax.bar(data_with_macd.index, data_with_macd['MACD_Histogram'], color=colors, alpha=0.5, label='Histogram')
        ax.set_title('MACD Indicator')
        ax.set_ylabel('Value')
        ax.legend()
        
    else:
        return jsonify({'error': 'Unknown chart type'}), 400
    
    ax.set_xlabel('Time')
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    img = io.BytesIO()
    FigureCanvas(fig).print_png(img)
    img.seek(0)
    
    plt.close(fig)
    
    return send_file(img, mimetype='image/png')

@bp.route('/api/report', methods=['POST'])
def generate_report():
    if PDFGenerator is None:
        return jsonify({
            'error': 'PDF generation requires the "reportlab" library. '
                    'Please install it with: pip install reportlab'
        }), 500
    
    from flask import current_app
    loader = get_data_loader(current_app)
    loader.load_csv()
    data = loader.get_trading_hour_data()
    
    request_data = request.get_json() or {}
    
    stock = request_data.get('stock', 'AAPL')
    include_indicators = request_data.get('include_indicators', True)
    include_prediction = request_data.get('include_prediction', True)
    include_charts = request_data.get('include_charts', True)
    
    pdf_generator = PDFGenerator()
    
    statistics = loader.get_statistics(data)
    
    indicators_data = None
    if include_indicators:
        indicators_data = TechnicalIndicators.get_all_indicators(data)
    
    prediction_data = None
    if include_prediction:
        predictor = get_predictor()
        predictor.train(data)
        prediction_data = predictor.predict_and_visualize(data, 50)
    
    chart_images = {}
    if include_charts:
        chart_images = pdf_generator.generate_chart_images(data, indicators_data)
    
    pdf_buffer = pdf_generator.generate_pdf(
        stock=stock,
        data=data,
        statistics=statistics,
        indicators_data=indicators_data,
        prediction_data=prediction_data,
        chart_images=chart_images
    )
    
    pdf_buffer.seek(0)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'stock_analysis_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        mimetype='application/pdf'
    )

@bp.route('/api/summary', methods=['GET'])
def get_summary():
    from flask import current_app
    loader = get_data_loader(current_app)
    loader.load_csv()
    data = loader.get_trading_hour_data()
    
    statistics = loader.get_statistics(data)
    
    indicators_data = TechnicalIndicators.get_all_indicators(data)
    
    current_rsi = indicators_data['RSI'].dropna().iloc[-1] if 'RSI' in indicators_data.columns else None
    current_macd = indicators_data['MACD'].dropna().iloc[-1] if 'MACD' in indicators_data.columns else None
    current_macd_signal = indicators_data['MACD_Signal'].dropna().iloc[-1] if 'MACD_Signal' in indicators_data.columns else None
    
    buy_signals = indicators_data[indicators_data['Buy_Signal']].tail(5)
    sell_signals = indicators_data[indicators_data['Sell_Signal']].tail(5)
    
    latest_price = float(data['Close'].iloc[-1])
    price_change = float(data['Close'].iloc[-1] - data['Open'].iloc[0])
    price_change_pct = float(price_change / data['Open'].iloc[0] * 100)
    
    summary = {
        'stock': 'AAPL',
        'date': '2015-08-03',
        'latest_price': round(latest_price, 4),
        'price_change': round(price_change, 4),
        'price_change_pct': round(price_change_pct, 2),
        'day_high': round(float(data['High'].max()), 4),
        'day_low': round(float(data['Low'].min()), 4),
        'volume': int(data['Volume'].sum()),
        'technical_signals': {
            'rsi': round(float(current_rsi), 2) if current_rsi is not None else None,
            'rsi_signal': 'Oversold' if current_rsi and current_rsi < 30 else 'Overbought' if current_rsi and current_rsi > 70 else 'Neutral',
            'macd': round(float(current_macd), 6) if current_macd is not None else None,
            'macd_signal': round(float(current_macd_signal), 6) if current_macd_signal is not None else None,
            'macd_crossover': 'Bullish' if current_macd and current_macd_signal and current_macd > current_macd_signal else 'Bearish' if current_macd and current_macd_signal else None
        },
        'recent_signals': {
            'buy_signals': [
                {
                    'timestamp': idx.strftime("%Y-%m-%d %H:%M:%S"),
                    'price': float(row['Close'])
                } for idx, row in buy_signals.iterrows()
            ],
            'sell_signals': [
                {
                    'timestamp': idx.strftime("%Y-%m-%d %H:%M:%S"),
                    'price': float(row['Close'])
                } for idx, row in sell_signals.iterrows()
            ]
        },
        'statistics': statistics
    }
    
    return jsonify(summary)
