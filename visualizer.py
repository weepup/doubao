"""
可视化模块
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from config import COLOR_GREEN, COLOR_YELLOW, COLOR_RED

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class StockVisualizer:
    def __init__(self, ticker, data, indicators_df, signals):
        self.ticker = ticker
        self.data = data.copy()
        self.indicators_df = indicators_df.copy()
        self.signals = signals
        self.fig = None
    
    def create_price_chart(self, last_days=252):
        """创建价格图表（最近一年）"""
        df = self.data.iloc[-last_days:].copy()
        fig, axes = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [3, 1]})
        
        # 价格和均线
        ax1 = axes[0]
        ax1.plot(df.index, df['Close'], label='收盘价', linewidth=2, color='black')
        if 'MA_Short' in self.indicators_df.columns:
            ma_short = self.indicators_df['MA_Short'].iloc[-last_days:]
            ax1.plot(df.index, ma_short, label=f'{self.ticker} 短期均线', linewidth=1.5, color='blue', alpha=0.7)
        if 'MA_Long' in self.indicators_df.columns:
            ma_long = self.indicators_df['MA_Long'].iloc[-last_days:]
            ax1.plot(df.index, ma_long, label=f'{self.ticker} 长期均线', linewidth=1.5, color='red', alpha=0.7)
        
        # 布林带
        if 'BB_Upper' in self.indicators_df.columns and 'BB_Lower' in self.indicators_df.columns:
            bb_upper = self.indicators_df['BB_Upper'].iloc[-last_days:]
            bb_lower = self.indicators_df['BB_Lower'].iloc[-last_days:]
            ax1.fill_between(df.index, bb_lower, bb_upper, alpha=0.2, color='gray', label='布林带')
        
        ax1.set_title(f'{self.ticker} 价格走势 (最近{last_days}个交易日)', fontsize=14, fontweight='bold')
        ax1.set_ylabel('价格 (USD)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 成交量
        ax2 = axes[1]
        ax2.bar(df.index, df['Volume'], color='skyblue', alpha=0.7)
        ax2.set_ylabel('成交量')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def create_indicators_chart(self, last_days=252):
        """创建技术指标图表"""
        df = self.indicators_df.iloc[-last_days:].copy()
        fig, axes = plt.subplots(3, 1, figsize=(12, 12))
        
        # RSI
        ax1 = axes[0]
        ax1.plot(df.index, df['RSI'], label='RSI', linewidth=2, color='purple')
        ax1.axhline(y=70, color='red', linestyle='--', alpha=0.5, label='超买线')
        ax1.axhline(y=30, color='green', linestyle='--', alpha=0.5, label='超卖线')
        ax1.fill_between(df.index, 30, 70, alpha=0.1, color='gray')
        ax1.set_title('RSI 指标', fontsize=12)
        ax1.set_ylabel('RSI')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # MACD
        ax2 = axes[1]
        ax2.plot(df.index, df['MACD'], label='MACD', linewidth=2, color='blue')
        ax2.plot(df.index, df['MACD_Signal'], label='信号线', linewidth=1.5, color='red')
        ax2.bar(df.index, df['MACD_Diff'], alpha=0.3, color='gray', label='MACD差值')
        ax2.set_title('MACD 指标', fontsize=12)
        ax2.set_ylabel('MACD')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 布林带宽度
        ax3 = axes[2]
        ax3.plot(df.index, df['BB_Width'], label='布林带宽度', linewidth=2, color='orange')
        ax3.set_title('布林带宽度', fontsize=12)
        ax3.set_ylabel('宽度')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def create_signal_light(self):
        """创建信号灯图"""
        signal = self.signals.get('overall', 'unknown')
        color = self.signals.get('overall_color', '#999999')
        text = self.signals.get('overall_text', '未知')
        score = self.signals.get('overall_score', 0)
        
        fig, ax = plt.subplots(figsize=(6, 8))
        
        # 绘制信号灯
        circle = plt.Circle((0.5, 0.5), 0.4, color=color, alpha=0.8)
        ax.add_artist(circle)
        
        # 添加文本
        ax.text(0.5, 0.5, signal.upper(), fontsize=32, fontweight='bold', 
                ha='center', va='center', color='white')
        ax.text(0.5, 0.15, text, fontsize=18, ha='center', va='center')
        ax.text(0.5, 0.05, f'得分: {score:.2f}', fontsize=14, ha='center', va='center')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title(f'{self.ticker} 信号灯', fontsize=16, fontweight='bold', pad=20)
        
        return fig
    
    def create_interactive_chart(self):
        """创建交互式图表 (Plotly)"""
        df = self.data.iloc[-252:].copy()
        indicators = self.indicators_df.iloc[-252:].copy()
        
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            subplot_titles=(f'{self.ticker} 价格走势', 'RSI', 'MACD', '成交量'),
            row_heights=[0.4, 0.2, 0.2, 0.2]
        )
        
        # 价格
        fig.add_trace(
            go.Scatter(x=df.index, y=df['Close'], name='收盘价', line=dict(color='black', width=2)),
            row=1, col=1
        )
        
        if 'MA_Short' in indicators.columns:
            fig.add_trace(
                go.Scatter(x=indicators.index, y=indicators['MA_Short'], name='短期均线', line=dict(color='blue', width=1)),
                row=1, col=1
            )
        
        if 'MA_Long' in indicators.columns:
            fig.add_trace(
                go.Scatter(x=indicators.index, y=indicators['MA_Long'], name='长期均线', line=dict(color='red', width=1)),
                row=1, col=1
            )
        
        # RSI
        if 'RSI' in indicators.columns:
            fig.add_trace(
                go.Scatter(x=indicators.index, y=indicators['RSI'], name='RSI', line=dict(color='purple', width=2)),
                row=2, col=1
            )
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        # MACD
        if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
            fig.add_trace(
                go.Scatter(x=indicators.index, y=indicators['MACD'], name='MACD', line=dict(color='blue', width=2)),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=indicators.index, y=indicators['MACD_Signal'], name='信号线', line=dict(color='red', width=1.5)),
                row=3, col=1
            )
        
        # 成交量
        colors = ['green' if df['Close'].iloc[i] >= df['Open'].iloc[i] else 'red' for i in range(len(df))]
        fig.add_trace(
            go.Bar(x=df.index, y=df['Volume'], name='成交量', marker_color=colors),
            row=4, col=1
        )
        
        fig.update_layout(
            height=1000,
            showlegend=True,
            title_text=f"{self.ticker} 技术分析",
            hovermode='x unified'
        )
        
        return fig
    
    def save_all_charts(self, output_dir="charts"):
        """保存所有图表"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # 价格图表
        price_fig = self.create_price_chart()
        price_fig.savefig(f"{output_dir}/{self.ticker}_price.png", dpi=150, bbox_inches='tight')
        plt.close(price_fig)
        
        # 指标图表
        indicators_fig = self.create_indicators_chart()
        indicators_fig.savefig(f"{output_dir}/{self.ticker}_indicators.png", dpi=150, bbox_inches='tight')
        plt.close(indicators_fig)
        
        # 信号灯
        signal_fig = self.create_signal_light()
        signal_fig.savefig(f"{output_dir}/{self.ticker}_signal.png", dpi=150, bbox_inches='tight')
        plt.close(signal_fig)
        
        print(f"图表已保存至 {output_dir}/")

if __name__ == "__main__":
    # 测试
    import yfinance as yf
    from indicators import IndicatorCalculator
    from signal_generator import SignalGenerator
    
    ticker = "SPY"
    data = yf.download(ticker, start="2023-01-01", end="2024-01-01", progress=False)
    calculator = IndicatorCalculator(data)
    df = calculator.get_indicators_df()
    
    generator = SignalGenerator(df)
    signals = generator.generate_all_signals()
    
    visualizer = StockVisualizer(ticker, data, df, signals)
    
    # 显示信号灯
    signal_fig = visualizer.create_signal_light()
    plt.show()