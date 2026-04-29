let priceChart, volumeChart, changeChart;
let maChart, rsiChart, macdChart, bollingerChart, signalsChart;
let predictionChart, futurePredictionChart;
let stockData = null;
let indicatorData = null;

document.addEventListener('DOMContentLoaded', function() {
    setupNavigation();
    loadDashboard();
    loadReportPreview();
    
    document.getElementById('refresh-btn').addEventListener('click', loadDashboard);
    document.getElementById('run-prediction').addEventListener('click', runPrediction);
    document.getElementById('generate-report').addEventListener('click', generateReport);
    
    document.getElementById('show-ma5').addEventListener('change', updatePriceChartWithIndicators);
    document.getElementById('show-ma10').addEventListener('change', updatePriceChartWithIndicators);
    document.getElementById('show-ma20').addEventListener('change', updatePriceChartWithIndicators);
    
    document.getElementById('chart-type').addEventListener('change', function() {
        updateChartType(this.value);
    });
});

function setupNavigation() {
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            document.querySelectorAll('.sidebar .nav-link').forEach(l => l.classList.remove('active'));
            this.classList.add('active');
            
            document.querySelectorAll('.page-content').forEach(p => p.style.display = 'none');
            
            const page = this.dataset.page;
            document.getElementById(`page-${page}`).style.display = 'block';
            
            if (page === 'indicators' && !indicatorData) {
                loadIndicators();
            }
        });
    });
}

async function loadDashboard() {
    showLoading('stats-loading');
    
    try {
        console.log('Loading dashboard data...');
        const response = await fetch('/api/data');
        const data = await response.json();
        stockData = data;
        
        console.log('Data loaded:', data.data ? data.data.length : 0, 'data points');
        if (data.data && data.data.length > 0) {
            console.log('First data point:', data.data[0]);
            console.log('Volume data sample:', data.data.slice(0, 5).map(d => d.volume));
        }
        
        updateStatistics(data.statistics, data.data);
        
        createCharts(data.data);
        
        try {
            const summaryResponse = await fetch('/api/summary');
            const summary = await summaryResponse.json();
            updateSummaryStats(summary);
        } catch (summaryError) {
            console.error('Error loading summary:', summaryError);
        }
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
    } finally {
        hideLoading('stats-loading');
    }
}

function updateStatistics(stats, data) {
    const priceEl = document.getElementById('stat-price');
    const changeEl = document.getElementById('stat-change');
    const changePctEl = document.getElementById('stat-change-pct');
    const volumeEl = document.getElementById('stat-volume');
    
    const latestPrice = stats.price.close;
    const priceChange = stats.price_change.total;
    const priceChangePct = stats.price_change.percent;
    
    priceEl.textContent = `$${latestPrice.toFixed(4)}`;
    
    changeEl.textContent = `${priceChange >= 0 ? '+' : ''}$${priceChange.toFixed(4)}`;
    changeEl.className = `stat-value ${priceChange >= 0 ? 'stat-positive' : 'stat-negative'}`;
    
    changePctEl.textContent = `${priceChangePct >= 0 ? '+' : ''}${priceChangePct.toFixed(2)}%`;
    changePctEl.className = `stat-value ${priceChangePct >= 0 ? 'stat-positive' : 'stat-negative'}`;
    
    volumeEl.textContent = formatNumber(stats.volume.total);
}

function updateSummaryStats(summary) {
    const currentRsi = document.getElementById('current-rsi');
    const rsiSignal = document.getElementById('rsi-signal');
    const currentMacd = document.getElementById('current-macd');
    const macdSignal = document.getElementById('macd-signal');
    
    if (summary.technical_signals.rsi) {
        currentRsi.textContent = summary.technical_signals.rsi.toFixed(2);
        rsiSignal.textContent = summary.technical_signals.rsi_signal;
        rsiSignal.className = `stat-value ${summary.technical_signals.rsi === 'Oversold' ? 'stat-positive' : summary.technical_signals.rsi === 'Overbought' ? 'stat-negative' : ''}`;
    }
    
    if (summary.technical_signals.macd !== null) {
        currentMacd.textContent = summary.technical_signals.macd.toFixed(6);
        macdSignal.textContent = summary.technical_signals.macd_crossover || '-';
        macdSignal.className = `stat-value ${summary.technical_signals.macd_crossover === 'Bullish' ? 'stat-positive' : summary.technical_signals.macd_crossover === 'Bearish' ? 'stat-negative' : ''}`;
    }
}

async function loadIndicators() {
    try {
        const response = await fetch('/api/indicators');
        indicatorData = await response.json();
        
        createIndicatorCharts(indicatorData);
        updateSignalTables(indicatorData);
        
    } catch (error) {
        console.error('Error loading indicators:', error);
    }
}

function createIndicatorCharts(data) {
    const priceData = data.price_with_ma;
    const labels = priceData.map(d => d.timestamp);
    
    const ctx1 = document.getElementById('maChart').getContext('2d');
    if (maChart) maChart.destroy();
    
    const datasets = [
        {
            label: '收盘价',
            data: priceData.map(d => d.close),
            borderColor: '#007bff',
            backgroundColor: 'rgba(0, 123, 255, 0.05)',
            fill: true,
            pointRadius: 0
        }
    ];
    
    const ma5Data = priceData.filter(d => d.ma_5 !== undefined);
    if (ma5Data.length > 0) {
        datasets.push({
            label: 'MA 5',
            data: priceData.map(d => d.ma_5),
            borderColor: '#ffc107',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    const ma10Data = priceData.filter(d => d.ma_10 !== undefined);
    if (ma10Data.length > 0) {
        datasets.push({
            label: 'MA 10',
            data: priceData.map(d => d.ma_10),
            borderColor: '#28a745',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    const ma20Data = priceData.filter(d => d.ma_20 !== undefined);
    if (ma20Data.length > 0) {
        datasets.push({
            label: 'MA 20',
            data: priceData.map(d => d.ma_20),
            borderColor: '#dc3545',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    maChart = new Chart(ctx1, {
        type: 'line',
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: { title: { display: true, text: '价格 ($)' } }
            }
        }
    });
    
    const ctx2 = document.getElementById('rsiChart').getContext('2d');
    if (rsiChart) rsiChart.destroy();
    
    const rsiLabels = data.rsi.map(d => d.timestamp);
    rsiChart = new Chart(ctx2, {
        type: 'line',
        data: {
            labels: rsiLabels,
            datasets: [
                {
                    label: 'RSI',
                    data: data.rsi.map(d => d.rsi),
                    borderColor: '#6f42c1',
                    backgroundColor: 'rgba(111, 66, 193, 0.1)',
                    fill: true,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: {
                    title: { display: true, text: 'RSI' },
                    min: 0,
                    max: 100
                }
            }
        }
    });
    
    const ctx3 = document.getElementById('macdChart').getContext('2d');
    if (macdChart) macdChart.destroy();
    
    const macdLabels = data.macd.map(d => d.timestamp);
    macdChart = new Chart(ctx3, {
        type: 'line',
        data: {
            labels: macdLabels,
            datasets: [
                {
                    label: 'MACD',
                    data: data.macd.map(d => d.macd),
                    borderColor: '#007bff',
                    borderWidth: 2,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: '信号线',
                    data: data.macd.map(d => d.macd_signal),
                    borderColor: '#ffc107',
                    borderWidth: 2,
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: { title: { display: true, text: 'MACD' } }
            }
        }
    });
    
    const ctx4 = document.getElementById('bollingerChart').getContext('2d');
    if (bollingerChart) bollingerChart.destroy();
    
    const bbLabels = data.bollinger.map(d => d.timestamp);
    bollingerChart = new Chart(ctx4, {
        type: 'line',
        data: {
            labels: bbLabels,
            datasets: [
                {
                    label: '上轨',
                    data: data.bollinger.map(d => d.bb_upper),
                    borderColor: '#dc3545',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: '中轨 (MA20)',
                    data: data.bollinger.map(d => d.bb_middle),
                    borderColor: '#007bff',
                    borderWidth: 2,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: '下轨',
                    data: data.bollinger.map(d => d.bb_lower),
                    borderColor: '#28a745',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: { title: { display: true, text: '价格 ($)' } }
            }
        }
    });
    
    const ctx5 = document.getElementById('signalsChart').getContext('2d');
    if (signalsChart) signalsChart.destroy();
    
    const buySignals = data.buy_signals;
    const sellSignals = data.sell_signals;
    
    signalsChart = new Chart(ctx5, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: '收盘价',
                    data: priceData.map(d => d.close),
                    borderColor: '#007bff',
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: { title: { display: true, text: '价格 ($)' } }
            }
        }
    });
}

function updateSignalTables(data) {
    const buyTable = document.querySelector('#buy-signals-table tbody');
    const sellTable = document.querySelector('#sell-signals-table tbody');
    
    buyTable.innerHTML = '';
    sellTable.innerHTML = '';
    
    data.buy_signals.slice(-10).forEach(signal => {
        const row = buyTable.insertRow();
        row.innerHTML = `<td>${signal.timestamp}</td><td class="signal-buy">$${signal.close.toFixed(4)}</td>`;
    });
    
    data.sell_signals.slice(-10).forEach(signal => {
        const row = sellTable.insertRow();
        row.innerHTML = `<td>${signal.timestamp}</td><td class="signal-sell">$${signal.close.toFixed(4)}</td>`;
    });
    
    if (data.buy_signals.length === 0) {
        buyTable.innerHTML = '<tr><td colspan="2" class="text-center text-muted">暂无买入信号</td></tr>';
    }
    if (data.sell_signals.length === 0) {
        sellTable.innerHTML = '<tr><td colspan="2" class="text-center text-muted">暂无卖出信号</td></tr>';
    }
}

async function runPrediction() {
    const steps = document.getElementById('prediction-steps').value;
    
    showLoading('prediction-loading');
    document.getElementById('prediction-results').style.display = 'none';
    
    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ n_predictions: parseInt(steps) })
        });
        
        const result = await response.json();
        
        document.getElementById('train-score').textContent = result.training_info.train_score.toFixed(4);
        document.getElementById('test-score').textContent = result.training_info.test_score.toFixed(4);
        
        if (result.prediction.first_future_prediction) {
            document.getElementById('next-prediction').textContent = `$${result.prediction.first_future_prediction.toFixed(4)}`;
        }
        
        createPredictionCharts(result.prediction);
        
        document.getElementById('prediction-results').style.display = 'block';
        
    } catch (error) {
        console.error('Error running prediction:', error);
        alert('预测失败，请稍后重试');
    } finally {
        hideLoading('prediction-loading');
    }
}

function createPredictionCharts(prediction) {
    const historical = prediction.historical;
    const future = prediction.future;
    
    const ctx1 = document.getElementById('predictionChart').getContext('2d');
    if (predictionChart) predictionChart.destroy();
    
    const sampleRate = Math.max(1, Math.floor(historical.length / 100));
    const sampledHistorical = historical.filter((_, i) => i % sampleRate === 0);
    
    predictionChart = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: sampledHistorical.map(d => d.timestamp),
            datasets: [
                {
                    label: '实际价格',
                    data: sampledHistorical.map(d => d.actual),
                    borderColor: '#007bff',
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: '拟合预测',
                    data: sampledHistorical.map(d => d.predicted),
                    borderColor: '#28a745',
                    borderDash: [5, 5],
                    pointRadius: 0,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 10 } },
                y: { title: { display: true, text: '价格 ($)' } }
            }
        }
    });
    
    const ctx2 = document.getElementById('futurePredictionChart').getContext('2d');
    if (futurePredictionChart) futurePredictionChart.destroy();
    
    futurePredictionChart = new Chart(ctx2, {
        type: 'line',
        data: {
            labels: future.map((_, i) => `T+${i + 1}`),
            datasets: [{
                label: '预测价格',
                data: future.map(d => d.predicted_price),
                borderColor: '#ffc107',
                backgroundColor: 'rgba(255, 193, 7, 0.2)',
                fill: true,
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { title: { display: true, text: '预测步数' } },
                y: { title: { display: true, text: '预测价格 ($)' } }
            }
        }
    });
}

async function generateReport() {
    const includeIndicators = document.getElementById('report-indicators').checked;
    const includePrediction = document.getElementById('report-prediction').checked;
    const includeCharts = document.getElementById('report-charts').checked;
    
    showLoading('report-loading');
    
    try {
        const response = await fetch('/api/report', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                stock: 'AAPL',
                include_indicators: includeIndicators,
                include_prediction: includePrediction,
                include_charts: includeCharts
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `stock_analysis_report_${new Date().toISOString().slice(0, 10)}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            throw new Error('Report generation failed');
        }
        
    } catch (error) {
        console.error('Error generating report:', error);
        alert('报告生成失败，请稍后重试');
    } finally {
        hideLoading('report-loading');
    }
}

async function loadReportPreview() {
    try {
        const response = await fetch('/api/summary');
        const summary = await response.json();
        
        document.getElementById('report-date').textContent = new Date().toLocaleDateString();
        
        const statsHtml = `
            <table class="table table-sm">
                <tr><td>最新价格</td><td><strong>$${summary.latest_price.toFixed(4)}</strong></td></tr>
                <tr><td>价格变化</td><td><strong class="${summary.price_change_pct >= 0 ? 'text-success' : 'text-danger'}">
                    ${summary.price_change >= 0 ? '+' : ''}$${summary.price_change.toFixed(4)} 
                    (${summary.price_change_pct >= 0 ? '+' : ''}${summary.price_change_pct.toFixed(2)}%)
                </strong></td></tr>
                <tr><td>当日最高</td><td>$${summary.day_high.toFixed(4)}</td></tr>
                <tr><td>当日最低</td><td>$${summary.day_low.toFixed(4)}</td></tr>
                <tr><td>成交量</td><td>${formatNumber(summary.volume)}</td></tr>
            </table>
        `;
        document.getElementById('preview-stats').innerHTML = statsHtml;
        
        const indicatorsHtml = `
            <table class="table table-sm">
                <tr><td>RSI</td><td>${summary.technical_signals.rsi ? summary.technical_signals.rsi.toFixed(2) : '-'}</td><td>${summary.technical_signals.rsi_signal || '-'}</td></tr>
                <tr><td>MACD</td><td>${summary.technical_signals.macd !== null ? summary.technical_signals.macd.toFixed(6) : '-'}</td><td>${summary.technical_signals.macd_crossover || '-'}</td></tr>
            </table>
            <p><strong>最近买入信号:</strong> ${summary.recent_signals.buy_signals.length} 个</p>
            <p><strong>最近卖出信号:</strong> ${summary.recent_signals.sell_signals.length} 个</p>
        `;
        document.getElementById('preview-indicators').innerHTML = indicatorsHtml;
        
    } catch (error) {
        console.error('Error loading report preview:', error);
    }
}

function updatePriceChartWithIndicators() {
    if (!stockData || !stockData.data) return;
    
    if (indicatorData) {
        createChartsWithIndicators();
    } else {
        loadIndicators().then(() => {
            createChartsWithIndicators();
        });
    }
}

function updateChartType(chartType) {
    if (!stockData || !stockData.data) return;
    
    createCharts(stockData.data, chartType);
}

function sampleData(data, maxPoints = 500) {
    if (data.length <= maxPoints) {
        return data;
    }
    const step = Math.floor(data.length / maxPoints);
    const sampled = [];
    for (let i = 0; i < data.length; i += step) {
        sampled.push(data[i]);
    }
    if (sampled[sampled.length - 1] !== data[data.length - 1]) {
        sampled.push(data[data.length - 1]);
    }
    console.log('Sampled data from', data.length, 'to', sampled.length, 'points');
    return sampled;
}

function createCharts(data, chartTypeOverride) {
    console.log('createCharts called, data length:', data ? data.length : 0);
    
    const sampledData = sampleData(data, 500);
    console.log('Using sampled data length:', sampledData.length);
    
    const selectedChartType = chartTypeOverride || document.getElementById('chart-type').value || 'line';
    console.log('Selected chart type:', selectedChartType);
    
    const priceCanvas = document.getElementById('priceChart');
    const volumeCanvas = document.getElementById('volumeChart');
    const changeCanvas = document.getElementById('changeChart');
    
    console.log('priceCanvas:', priceCanvas);
    console.log('volumeCanvas:', volumeCanvas);
    console.log('changeCanvas:', changeCanvas);
    
    if (!priceCanvas) {
        console.error('priceChart canvas not found!');
        return;
    }
    if (!volumeCanvas) {
        console.error('volumeChart canvas not found!');
    }
    if (!changeCanvas) {
        console.error('changeChart canvas not found!');
    }
    
    const labels = sampledData.map(d => d.timestamp);
    const closeData = sampledData.map(d => d.close);
    const highData = sampledData.map(d => d.high);
    const lowData = sampledData.map(d => d.low);
    const openData = sampledData.map(d => d.open);
    const volumeData = sampledData.map(d => d.volume);
    
    console.log('Volume data sample:', volumeData.slice(0, 10));
    console.log('Volume data sum:', volumeData.reduce((a, b) => a + b, 0));
    
    try {
        const ctx1 = priceCanvas.getContext('2d');
        if (priceChart) priceChart.destroy();
        
        let chartConfig = {
            type: selectedChartType === 'area' ? 'line' : selectedChartType,
            data: {
                labels: labels,
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 2,
                plugins: {
                    title: { display: false },
                    legend: { display: true, position: 'top' }
                },
                scales: {
                    x: {
                        ticks: { maxTicksLimit: 10 },
                        grid: { display: false }
                    },
                    y: {
                        title: { display: true, text: '价格 ($)' }
                    }
                }
            }
        };
        
        if (selectedChartType === 'line') {
            chartConfig.data.datasets = [
                {
                    label: '收盘价',
                    data: closeData,
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    fill: false,
                    tension: 0.1,
                    pointRadius: 0
                }
            ];
        } else if (selectedChartType === 'area') {
            chartConfig.data.datasets = [
                {
                    label: '收盘价',
                    data: closeData,
                    borderColor: '#007bff',
                    backgroundColor: 'rgba(0, 123, 255, 0.3)',
                    fill: true,
                    tension: 0.1,
                    pointRadius: 0
                }
            ];
        } else if (selectedChartType === 'candlestick') {
            chartConfig.type = 'bar';
            chartConfig.data.datasets = [
                {
                    label: 'K线图 (OHLC)',
                    data: closeData,
                    backgroundColor: closeData.map((c, i) => c >= openData[i] ? 'rgba(40, 167, 69, 0.7)' : 'rgba(220, 53, 69, 0.7)'),
                    borderColor: closeData.map((c, i) => c >= openData[i] ? '#28a745' : '#dc3545'),
                    borderWidth: 1
                }
            ];
        }
        
        priceChart = new Chart(ctx1, chartConfig);
        console.log('Price chart created successfully');
    } catch (error) {
        console.error('Error creating price chart:', error);
    }
    
    try {
        if (volumeCanvas) {
            const ctx2 = volumeCanvas.getContext('2d');
            if (volumeChart) volumeChart.destroy();
            
            console.log('Creating volume chart with data:', volumeData.length, 'points');
            
            volumeChart = new Chart(ctx2, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: '成交量',
                        data: volumeData,
                        backgroundColor: 'rgba(255, 193, 7, 0.7)',
                        borderColor: '#ffc107',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    aspectRatio: 1.5,
                    plugins: {
                        legend: { display: true, position: 'top' }
                    },
                    scales: {
                        x: { ticks: { maxTicksLimit: 8 }, grid: { display: false } },
                        y: { 
                            title: { display: true, text: '成交量' },
                            beginAtZero: true
                        }
                    }
                }
            });
            console.log('Volume chart created successfully');
        }
    } catch (error) {
        console.error('Error creating volume chart:', error);
    }
    
    try {
        if (changeCanvas) {
            const ctx3 = changeCanvas.getContext('2d');
            if (changeChart) changeChart.destroy();
            
            const changes = [];
            for (let i = 1; i < data.length; i++) {
                changes.push(data[i].close - data[i-1].close);
            }
            
            const bins = {};
            changes.forEach(c => {
                const bin = Math.round(c * 10000) / 10000;
                bins[bin] = (bins[bin] || 0) + 1;
            });
            
            const sortedBins = Object.keys(bins).sort((a, b) => parseFloat(a) - parseFloat(b));
            
            console.log('Change chart bins:', sortedBins.length, 'bins');
            
            changeChart = new Chart(ctx3, {
                type: 'bar',
                data: {
                    labels: sortedBins,
                    datasets: [{
                        label: '频次',
                        data: sortedBins.map(b => bins[b]),
                        backgroundColor: 'rgba(108, 117, 125, 0.7)',
                        borderColor: '#6c757d'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    aspectRatio: 1.5,
                    plugins: {
                        legend: { display: true, position: 'top' }
                    },
                    scales: {
                        x: { title: { display: true, text: '价格变化' } },
                        y: { title: { display: true, text: '频次' }, beginAtZero: true }
                    }
                }
            });
            console.log('Change chart created successfully');
        }
    } catch (error) {
        console.error('Error creating change chart:', error);
    }
}

function createChartsWithIndicators() {
    if (!indicatorData || !stockData || !stockData.data) return;
    
    const priceData = indicatorData.price_with_ma;
    const labels = priceData.map(d => d.timestamp);
    const closeData = priceData.map(d => d.close);
    
    const showMA5 = document.getElementById('show-ma5').checked;
    const showMA10 = document.getElementById('show-ma10').checked;
    const showMA20 = document.getElementById('show-ma20').checked;
    
    const ctx1 = document.getElementById('priceChart').getContext('2d');
    if (priceChart) priceChart.destroy();
    
    const datasets = [
        {
            label: '收盘价',
            data: closeData,
            borderColor: '#007bff',
            backgroundColor: 'rgba(0, 123, 255, 0.1)',
            fill: false,
            tension: 0.1,
            pointRadius: 0
        }
    ];
    
    if (showMA5 && priceData.some(d => d.ma_5 !== undefined)) {
        datasets.push({
            label: 'MA 5',
            data: priceData.map(d => d.ma_5),
            borderColor: '#ffc107',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    if (showMA10 && priceData.some(d => d.ma_10 !== undefined)) {
        datasets.push({
            label: 'MA 10',
            data: priceData.map(d => d.ma_10),
            borderColor: '#28a745',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    if (showMA20 && priceData.some(d => d.ma_20 !== undefined)) {
        datasets.push({
            label: 'MA 20',
            data: priceData.map(d => d.ma_20),
            borderColor: '#dc3545',
            borderWidth: 2,
            pointRadius: 0,
            fill: false
        });
    }
    
    priceChart = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: labels,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: { display: false }
            },
            scales: {
                x: {
                    ticks: { maxTicksLimit: 10 },
                    grid: { display: false }
                },
                y: {
                    title: { display: true, text: '价格 ($)' }
                }
            }
        }
    });
    
    const ctx2 = document.getElementById('volumeChart').getContext('2d');
    if (volumeChart) volumeChart.destroy();
    
    volumeChart = new Chart(ctx2, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: '成交量',
                data: priceData.map(d => {
                    const original = stockData.data.find(s => s.timestamp === d.timestamp);
                    return original ? original.volume : 0;
                }),
                backgroundColor: 'rgba(255, 193, 7, 0.7)',
                borderColor: '#ffc107',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { ticks: { maxTicksLimit: 8 }, grid: { display: false } },
                y: { title: { display: true, text: '成交量' } }
            }
        }
    });
}

function showLoading(id) {
    document.getElementById(id).style.display = 'block';
}

function hideLoading(id) {
    document.getElementById(id).style.display = 'none';
}

function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(2) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(2) + 'K';
    }
    return num.toString();
}
