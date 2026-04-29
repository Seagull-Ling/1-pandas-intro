import io
import base64
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.colors import HexColor

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
        
    def _setup_styles(self):
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,
            textColor=HexColor('#2c3e50')
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=HexColor('#34495e'),
            borderPadding=(0, 0, 5, 0),
            borderWidth=0,
            borderColor=HexColor('#3498db'),
            borderPaddingBottom=5
        )
        
        self.subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceBefore=15,
            spaceAfter=5,
            textColor=HexColor('#2980b9')
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['BodyText'],
            fontSize=10,
            spaceBefore=5,
            spaceAfter=5,
            leading=14
        )
        
        self.normal_style = ParagraphStyle(
            'Normal',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14
        )
    
    def generate_chart_images(self, data, indicators_data=None):
        images = {}
        
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(data.index, data['Close'], label='Close Price', color='#3498db', linewidth=1.5)
        ax.set_title('Stock Price Trend', fontsize=12, fontweight='bold')
        ax.set_ylabel('Price ($)', fontsize=10)
        ax.set_xlabel('Time', fontsize=10)
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        img_buffer = io.BytesIO()
        FigureCanvas(fig).print_png(img_buffer)
        img_buffer.seek(0)
        images['price_chart'] = img_buffer
        plt.close(fig)
        
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(data.index, data['Volume'], color='#f39c12', alpha=0.7)
        ax.set_title('Trading Volume', fontsize=12, fontweight='bold')
        ax.set_ylabel('Volume', fontsize=10)
        ax.set_xlabel('Time', fontsize=10)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        img_buffer = io.BytesIO()
        FigureCanvas(fig).print_png(img_buffer)
        img_buffer.seek(0)
        images['volume_chart'] = img_buffer
        plt.close(fig)
        
        if indicators_data is not None:
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(indicators_data.index, indicators_data['Close'], label='Price', color='#3498db', linewidth=1)
            if 'MA_5' in indicators_data.columns:
                ax.plot(indicators_data.index, indicators_data['MA_5'], label='MA 5', color='#f39c12', linewidth=1)
            if 'MA_20' in indicators_data.columns:
                ax.plot(indicators_data.index, indicators_data['MA_20'], label='MA 20', color='#e74c3c', linewidth=1)
            ax.set_title('Price with Moving Averages', fontsize=12, fontweight='bold')
            ax.set_ylabel('Price ($)', fontsize=10)
            ax.legend(loc='best')
            ax.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            img_buffer = io.BytesIO()
            FigureCanvas(fig).print_png(img_buffer)
            img_buffer.seek(0)
            images['ma_chart'] = img_buffer
            plt.close(fig)
            
            if 'RSI' in indicators_data.columns:
                fig, ax = plt.subplots(figsize=(10, 4))
                rsi_data = indicators_data['RSI'].dropna()
                ax.plot(rsi_data.index, rsi_data, label='RSI', color='#9b59b6', linewidth=1.5)
                ax.axhline(y=70, color='#e74c3c', linestyle='--', label='Overbought (70)', alpha=0.7)
                ax.axhline(y=30, color='#27ae60', linestyle='--', label='Oversold (30)', alpha=0.7)
                ax.set_title('RSI Indicator', fontsize=12, fontweight='bold')
                ax.set_ylabel('RSI', fontsize=10)
                ax.set_ylim(0, 100)
                ax.legend(loc='best')
                ax.grid(True, alpha=0.3)
                plt.xticks(rotation=45)
                plt.tight_layout()
                
                img_buffer = io.BytesIO()
                FigureCanvas(fig).print_png(img_buffer)
                img_buffer.seek(0)
                images['rsi_chart'] = img_buffer
                plt.close(fig)
            
            if 'MACD' in indicators_data.columns:
                fig, ax = plt.subplots(figsize=(10, 4))
                macd_data = indicators_data.dropna(subset=['MACD', 'MACD_Signal'])
                ax.plot(macd_data.index, macd_data['MACD'], label='MACD', color='#3498db', linewidth=1.5)
                ax.plot(macd_data.index, macd_data['MACD_Signal'], label='Signal', color='#f39c12', linewidth=1.5)
                colors_macd = ['#27ae60' if x > 0 else '#e74c3c' for x in macd_data['MACD_Histogram']]
                ax.bar(macd_data.index, macd_data['MACD_Histogram'], color=colors_macd, alpha=0.5, label='Histogram')
                ax.set_title('MACD Indicator', fontsize=12, fontweight='bold')
                ax.set_ylabel('Value', fontsize=10)
                ax.legend(loc='best')
                ax.grid(True, alpha=0.3)
                plt.xticks(rotation=45)
                plt.tight_layout()
                
                img_buffer = io.BytesIO()
                FigureCanvas(fig).print_png(img_buffer)
                img_buffer.seek(0)
                images['macd_chart'] = img_buffer
                plt.close(fig)
        
        return images
    
    def generate_pdf(self, stock, data, statistics, indicators_data=None, prediction_data=None, chart_images=None):
        buffer = io.BytesIO()
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        story.append(Paragraph('Stock Analysis Report', self.title_style))
        story.append(Spacer(1, 20))
        
        generated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        info_data = [
            ['Stock Symbol', stock],
            ['Report Date', '2015-08-03'],
            ['Generated Time', generated_time],
            ['Data Points', f'{len(data)} records']
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 3*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), HexColor('#2c3e50')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 20))
        
        story.append(Paragraph('1. Summary', self.heading_style))
        
        summary_text = f'''
        This report provides a comprehensive analysis of {stock} stock trading data on August 3, 2015. 
        The analysis includes price statistics, technical indicators, and predictive modeling insights.
        '''
        story.append(Paragraph(summary_text, self.body_style))
        story.append(Spacer(1, 10))
        
        story.append(Paragraph('1.1 Price Statistics', self.subheading_style))
        
        price_stats = [
            ['Metric', 'Value'],
            ['Open', f'${statistics["price"]["open"]:.4f}'],
            ['High', f'${statistics["price"]["high"]:.4f}'],
            ['Low', f'${statistics["price"]["low"]:.4f}'],
            ['Close', f'${statistics["price"]["close"]:.4f}'],
            ['Average', f'${statistics["price"]["mean"]:.4f}'],
            ['Std Dev', f'${statistics["price"]["std"]:.4f}']
        ]
        
        price_table = Table(price_stats, colWidths=[2*inch, 2*inch])
        price_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, 1), (0, -1), HexColor('#ecf0f1')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
        ]))
        story.append(price_table)
        story.append(Spacer(1, 10))
        
        story.append(Paragraph('1.2 Volume Statistics', self.subheading_style))
        
        volume_stats = [
            ['Metric', 'Value'],
            ['Total Volume', f'{statistics["volume"]["total"]:,}'],
            ['Average Volume', f'{statistics["volume"]["mean"]:,.2f}'],
            ['Max Volume', f'{statistics["volume"]["max"]:,}'],
            ['Min Volume', f'{statistics["volume"]["min"]:,}']
        ]
        
        volume_table = Table(volume_stats, colWidths=[2*inch, 2*inch])
        volume_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f39c12')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, 1), (0, -1), HexColor('#ecf0f1')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
        ]))
        story.append(volume_table)
        story.append(Spacer(1, 10))
        
        story.append(Paragraph('1.3 Price Change', self.subheading_style))
        
        change_color = '#27ae60' if statistics['price_change']['percent'] >= 0 else '#e74c3c'
        change_stats = [
            ['Metric', 'Value'],
            ['Total Change', f'${statistics["price_change"]["total"]:.4f}'],
            ['Change %', f'{statistics["price_change"]["percent"]:.2f}%'],
            ['Max Single Change', f'${statistics["price_change"]["max_change"]:.4f}'],
            ['Min Single Change', f'${statistics["price_change"]["min_change"]:.4f}']
        ]
        
        change_table = Table(change_stats, colWidths=[2*inch, 2*inch])
        change_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor(change_color)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, 1), (0, -1), HexColor('#ecf0f1')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
        ]))
        story.append(change_table)
        story.append(Spacer(1, 20))
        
        if chart_images and 'price_chart' in chart_images:
            story.append(Paragraph('1.4 Price Chart', self.subheading_style))
            price_img = Image(chart_images['price_chart'], width=7*inch, height=2.8*inch)
            story.append(price_img)
            story.append(Spacer(1, 10))
        
        if chart_images and 'volume_chart' in chart_images:
            story.append(Paragraph('1.5 Volume Chart', self.subheading_style))
            volume_img = Image(chart_images['volume_chart'], width=7*inch, height=2.8*inch)
            story.append(volume_img)
            story.append(Spacer(1, 20))
        
        if indicators_data is not None:
            story.append(PageBreak())
            story.append(Paragraph('2. Technical Indicators', self.heading_style))
            
            indicators_text = '''
            Technical indicators provide insights into price momentum, trend direction, and potential reversal points.
            This section analyzes Moving Averages (MA), Relative Strength Index (RSI), and MACD indicators.
            '''
            story.append(Paragraph(indicators_text, self.body_style))
            story.append(Spacer(1, 10))
            
            story.append(Paragraph('2.1 Moving Averages (MA)', self.subheading_style))
            if chart_images and 'ma_chart' in chart_images:
                ma_img = Image(chart_images['ma_chart'], width=7*inch, height=2.8*inch)
                story.append(ma_img)
                story.append(Spacer(1, 10))
            
            ma_explanation = '''
            Moving averages help identify trend directions. The 5-day MA (orange) responds quickly to price changes,
            while the 20-day MA (red) shows the longer-term trend. Crossovers between these lines can signal 
            potential buy or sell opportunities.
            '''
            story.append(Paragraph(ma_explanation, self.body_style))
            story.append(Spacer(1, 15))
            
            story.append(Paragraph('2.2 RSI Indicator', self.subheading_style))
            if chart_images and 'rsi_chart' in chart_images:
                rsi_img = Image(chart_images['rsi_chart'], width=7*inch, height=2.8*inch)
                story.append(rsi_img)
                story.append(Spacer(1, 10))
            
            rsi_explanation = '''
            The Relative Strength Index (RSI) measures the magnitude of recent price changes.
            - RSI > 70: Overbought condition - potential sell signal
            - RSI < 30: Oversold condition - potential buy signal
            - 30 < RSI < 70: Neutral territory
            '''
            story.append(Paragraph(rsi_explanation, self.body_style))
            story.append(Spacer(1, 15))
            
            story.append(Paragraph('2.3 MACD Indicator', self.subheading_style))
            if chart_images and 'macd_chart' in chart_images:
                macd_img = Image(chart_images['macd_chart'], width=7*inch, height=2.8*inch)
                story.append(macd_img)
                story.append(Spacer(1, 10))
            
            macd_explanation = '''
            MACD (Moving Average Convergence Divergence) shows the relationship between two moving averages.
            - Bullish Crossover: MACD line crosses above signal line - potential buy signal
            - Bearish Crossover: MACD line crosses below signal line - potential sell signal
            - Histogram: Shows the difference between MACD and signal line
            '''
            story.append(Paragraph(macd_explanation, self.body_style))
            story.append(Spacer(1, 20))
        
        if prediction_data is not None:
            story.append(PageBreak())
            story.append(Paragraph('3. Predictive Analysis', self.heading_style))
            
            prediction_text = '''
            Using a Linear Regression model, we analyze historical price patterns to predict future price movements.
            This section presents the model performance and prediction results.
            '''
            story.append(Paragraph(prediction_text, self.body_style))
            story.append(Spacer(1, 10))
            
            story.append(Paragraph('3.1 Model Performance', self.subheading_style))
            
            train_score = prediction_data.get('historical', [])
            if train_score:
                actual_values = [h['actual'] for h in train_score]
                predicted_values = [h['predicted'] for h in train_score]
                
                from sklearn.metrics import r2_score
                try:
                    r2 = r2_score(actual_values, predicted_values)
                except:
                    r2 = 0
                
                model_stats = [
                    ['Metric', 'Value'],
                    ['Model Type', 'Linear Regression'],
                    ['R² Score', f'{r2:.4f}'],
                    ['Training Samples', f'{len(train_score)}'],
                    ['Last Actual Price', f'${prediction_data.get("last_actual", 0):.4f}']
                ]
                
                if prediction_data.get('first_future_prediction'):
                    model_stats.append(['Next Predicted Price', f'${prediction_data["first_future_prediction"]:.4f}'])
                
                model_table = Table(model_stats, colWidths=[2.5*inch, 2.5*inch])
                model_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#9b59b6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('BACKGROUND', (0, 1), (0, -1), HexColor('#ecf0f1')),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
                ]))
                story.append(model_table)
                story.append(Spacer(1, 15))
            
            story.append(Paragraph('3.2 Prediction Summary', self.subheading_style))
            
            future_predictions = prediction_data.get('future', [])
            if future_predictions:
                prediction_summary = f'''
                The model predicts the next {len(future_predictions)} time steps based on historical patterns.
                Please note that this is a simplified linear regression model for demonstration purposes.
                Real-world stock prediction requires more sophisticated models and additional features.
                '''
                story.append(Paragraph(prediction_summary, self.body_style))
                story.append(Spacer(1, 10))
                
                sample_predictions = future_predictions[:10]
                prediction_table_data = [['Step', 'Timestamp', 'Predicted Price']]
                for i, pred in enumerate(sample_predictions):
                    prediction_table_data.append([
                        f'Step {i+1}',
                        pred['timestamp'],
                        f'${pred["predicted_price"]:.4f}'
                    ])
                
                pred_table = Table(prediction_table_data, colWidths=[0.8*inch, 2*inch, 1.5*inch])
                pred_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#27ae60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('GRID', (0, 0), (-1, -1), 1, HexColor('#bdc3c7')),
                ]))
                story.append(pred_table)
        
        story.append(PageBreak())
        story.append(Paragraph('4. Disclaimer', self.heading_style))
        
        disclaimer = '''
        <b>IMPORTANT DISCLAIMER</b><br/><br/>
        This report is for educational and demonstration purposes only. The stock analysis, 
        technical indicators, and predictive models presented here are not financial advice.
        <br/><br/>
        Stock trading involves significant risk. Past performance does not guarantee future results.
        The Linear Regression model used in this analysis is a simplified demonstration and should 
        not be used for actual trading decisions.
        <br/><br/>
        Always consult with a qualified financial advisor before making any investment decisions.
        '''
        story.append(Paragraph(disclaimer, self.body_style))
        story.append(Spacer(1, 40))
        
        footer = Paragraph(f'''
        <i>Report generated by Stock Analysis System on {generated_time}</i><br/>
        <i>Data Source: {stock} historical trading data (2015-08-03)</i>
        ''', self.normal_style)
        story.append(footer)
        
        doc.build(story)
        buffer.seek(0)
        
        return buffer
