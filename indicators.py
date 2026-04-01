"""
技术指标计算模块
"""
import pandas as pd
import numpy as np
import ta
from config import MA_SHORT, MA_LONG, RSI_PERIOD, MACD_FAST, MACD_SLOW, MACD_SIGNAL

class IndicatorCalculator:
    def __init__(self, data):
        """
        data: DataFrame with columns ['Open', 'High', 'Low', 'Close', 'Volume']
        """
        self.data = data.copy()
        self.calculate_all()
    
    def calculate_all(self):
        """计算所有指标"""
        self._calculate_moving_averages()
        self._calculate_rsi()
        self._calculate_macd()
        self._calculate_bollinger_bands()
        self._calculate_atr()
    
    def _calculate_moving_averages(self):
        """计算移动平均线"""
        self.data['MA_Short'] = self.data['Close'].rolling(window=MA_SHORT).mean()
        self.data['MA_Long'] = self.data['Close'].rolling(window=MA_LONG).mean()
        # 金叉死叉信号
        self.data['MA_Cross'] = np.where(
            self.data['MA_Short'] > self.data['MA_Long'], 1, 
            np.where(self.data['MA_Short'] < self.data['MA_Long'], -1, 0)
        )
    
    def _calculate_rsi(self):
        """计算RSI"""
        self.data['RSI'] = ta.momentum.RSIIndicator(
            close=self.data['Close'], window=RSI_PERIOD
        ).rsi()
    
    def _calculate_macd(self):
        """计算MACD"""
        macd_indicator = ta.trend.MACD(
            close=self.data['Close'],
            window_slow=MACD_SLOW,
            window_fast=MACD_FAST,
            window_sign=MACD_SIGNAL
        )
        self.data['MACD'] = macd_indicator.macd()
        self.data['MACD_Signal'] = macd_indicator.macd_signal()
        self.data['MACD_Diff'] = macd_indicator.macd_diff()
        # MACD信号
        self.data['MACD_Signal_Cross'] = np.where(
            self.data['MACD'] > self.data['MACD_Signal'], 1,
            np.where(self.data['MACD'] < self.data['MACD_Signal'], -1, 0)
        )
    
    def _calculate_bollinger_bands(self):
        """计算布林带"""
        bb_indicator = ta.volatility.BollingerBands(
            close=self.data['Close'], window=20, window_dev=2
        )
        self.data['BB_Upper'] = bb_indicator.bollinger_hband()
        self.data['BB_Lower'] = bb_indicator.bollinger_lband()
        self.data['BB_Middle'] = bb_indicator.bollinger_mavg()
        # 布林带宽度
        self.data['BB_Width'] = (self.data['BB_Upper'] - self.data['BB_Lower']) / self.data['BB_Middle']
        # 价格相对于布林带的位置
        self.data['BB_Position'] = (self.data['Close'] - self.data['BB_Lower']) / (self.data['BB_Upper'] - self.data['BB_Lower'])
    
    def _calculate_atr(self):
        """计算平均真实波幅"""
        self.data['ATR'] = ta.volatility.AverageTrueRange(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=14
        ).average_true_range()
    
    def get_latest_indicators(self):
        """获取最新指标值"""
        latest = self.data.iloc[-1]
        indicators = {
            'price': latest['Close'],
            'ma_short': latest['MA_Short'],
            'ma_long': latest['MA_Long'],
            'ma_cross': latest['MA_Cross'],
            'rsi': latest['RSI'],
            'macd': latest['MACD'],
            'macd_signal': latest['MACD_Signal'],
            'macd_diff': latest['MACD_Diff'],
            'macd_signal_cross': latest['MACD_Signal_Cross'],
            'bb_upper': latest['BB_Upper'],
            'bb_lower': latest['BB_Lower'],
            'bb_middle': latest['BB_Middle'],
            'bb_width': latest['BB_Width'],
            'bb_position': latest['BB_Position'],
            'atr': latest['ATR']
        }
        return indicators
    
    def get_indicators_df(self):
        """返回包含所有指标的DataFrame"""
        return self.data.copy()

if __name__ == "__main__":
    # 测试
    import yfinance as yf
    data = yf.download("SPY", start="2023-01-01", end="2024-01-01", progress=False)
    calculator = IndicatorCalculator(data)
    latest = calculator.get_latest_indicators()
    print("最新指标:")
    for key, value in latest.items():
        print(f"{key}: {value:.4f}")