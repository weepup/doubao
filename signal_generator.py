"""
信号生成模块
"""
import pandas as pd
import numpy as np
from config import RSI_OVERBOUGHT, RSI_OVERSOLD, COLOR_GREEN, COLOR_YELLOW, COLOR_RED

class SignalGenerator:
    def __init__(self, indicators_df):
        """
        indicators_df: 包含技术指标的DataFrame
        """
        self.df = indicators_df.copy()
        self.signals = {}
    
    def generate_all_signals(self):
        """生成所有信号"""
        self._generate_ma_signal()
        self._generate_rsi_signal()
        self._generate_macd_signal()
        self._generate_bb_signal()
        self._generate_combined_signal()
        return self.signals
    
    def _generate_ma_signal(self):
        """均线信号"""
        latest = self.df.iloc[-1]
        # 金叉/死叉
        if latest['MA_Cross'] == 1:
            self.signals['ma'] = 'bullish'  # 看涨
        elif latest['MA_Cross'] == -1:
            self.signals['ma'] = 'bearish'  # 看跌
        else:
            self.signals['ma'] = 'neutral'  # 中性
        
        # 价格相对于均线位置
        price_vs_short = (latest['Close'] - latest['MA_Short']) / latest['MA_Short'] * 100
        price_vs_long = (latest['Close'] - latest['MA_Long']) / latest['MA_Long'] * 100
        self.signals['price_vs_ma_short'] = price_vs_short
        self.signals['price_vs_ma_long'] = price_vs_long
    
    def _generate_rsi_signal(self):
        """RSI信号"""
        latest = self.df.iloc[-1]
        rsi = latest['RSI']
        if pd.isna(rsi):
            self.signals['rsi'] = 'neutral'
            return
        
        if rsi > RSI_OVERBOUGHT:
            self.signals['rsi'] = 'overbought'  # 超买
        elif rsi < RSI_OVERSOLD:
            self.signals['rsi'] = 'oversold'    # 超卖
        else:
            self.signals['rsi'] = 'neutral'     # 中性
        self.signals['rsi_value'] = rsi
    
    def _generate_macd_signal(self):
        """MACD信号"""
        latest = self.df.iloc[-1]
        if latest['MACD_Signal_Cross'] == 1:
            self.signals['macd'] = 'bullish'
        elif latest['MACD_Signal_Cross'] == -1:
            self.signals['macd'] = 'bearish'
        else:
            self.signals['macd'] = 'neutral'
        self.signals['macd_diff'] = latest['MACD_Diff']
    
    def _generate_bb_signal(self):
        """布林带信号"""
        latest = self.df.iloc[-1]
        bb_position = latest['BB_Position']
        if pd.isna(bb_position):
            self.signals['bb'] = 'neutral'
            return
        
        if bb_position > 0.8:
            self.signals['bb'] = 'overbought'  # 接近上轨
        elif bb_position < 0.2:
            self.signals['bb'] = 'oversold'    # 接近下轨
        else:
            self.signals['bb'] = 'neutral'
        self.signals['bb_position'] = bb_position
    
    def _generate_combined_signal(self):
        """综合信号"""
        # 信号权重
        weights = {
            'ma': 0.3,
            'rsi': 0.25,
            'macd': 0.25,
            'bb': 0.2
        }
        
        # 信号得分映射
        score_map = {
            'bullish': 1,
            'oversold': 0.5,
            'neutral': 0,
            'overbought': -0.5,
            'bearish': -1
        }
        
        total_score = 0
        total_weight = 0
        
        for signal_name, weight in weights.items():
            if signal_name in self.signals:
                signal_value = self.signals[signal_name]
                if signal_value in score_map:
                    total_score += score_map[signal_value] * weight
                    total_weight += weight
        
        if total_weight > 0:
            normalized_score = total_score / total_weight
        else:
            normalized_score = 0
        
        # 根据得分确定信号灯
        if normalized_score >= 0.3:
            self.signals['overall'] = 'green'
            self.signals['overall_score'] = normalized_score
            self.signals['overall_color'] = COLOR_GREEN
            self.signals['overall_text'] = '看涨信号'
        elif normalized_score <= -0.3:
            self.signals['overall'] = 'red'
            self.signals['overall_score'] = normalized_score
            self.signals['overall_color'] = COLOR_RED
            self.signals['overall_text'] = '看跌信号'
        else:
            self.signals['overall'] = 'yellow'
            self.signals['overall_score'] = normalized_score
            self.signals['overall_color'] = COLOR_YELLOW
            self.signals['overall_text'] = '中性信号'
    
    def get_signal_summary(self):
        """获取信号摘要"""
        summary = {
            'overall_signal': self.signals.get('overall', 'unknown'),
            'overall_color': self.signals.get('overall_color', '#999999'),
            'overall_text': self.signals.get('overall_text', '未知'),
            'overall_score': self.signals.get('overall_score', 0),
            'details': {}
        }
        
        # 添加详细信号
        detail_keys = ['ma', 'rsi', 'macd', 'bb']
        for key in detail_keys:
            if key in self.signals:
                summary['details'][key] = self.signals[key]
        
        # 添加数值
        value_keys = ['rsi_value', 'macd_diff', 'bb_position', 'price_vs_ma_short', 'price_vs_ma_long']
        for key in value_keys:
            if key in self.signals:
                summary['details'][key] = self.signals[key]
        
        return summary

def compare_signals(spy_signals, qqq_signals):
    """比较SPY和QQQ信号"""
    comparison = {
        'spy': spy_signals,
        'qqq': qqq_signals,
        'relative_strength': None
    }
    
    # 计算相对强度
    spy_score = spy_signals.get('overall_score', 0)
    qqq_score = qqq_signals.get('overall_score', 0)
    
    if spy_score > qqq_score:
        comparison['relative_strength'] = 'SPY相对强势'
    elif spy_score < qqq_score:
        comparison['relative_strength'] = 'QQQ相对强势'
    else:
        comparison['relative_strength'] = '相对均衡'
    
    return comparison

if __name__ == "__main__":
    # 测试
    import yfinance as yf
    from indicators import IndicatorCalculator
    
    data = yf.download("SPY", start="2023-01-01", end="2024-01-01", progress=False)
    calculator = IndicatorCalculator(data)
    df = calculator.get_indicators_df()
    
    generator = SignalGenerator(df)
    signals = generator.generate_all_signals()
    summary = generator.get_signal_summary()
    
    print("信号摘要:")
    print(f"总体信号: {summary['overall_signal']} ({summary['overall_text']})")
    print(f"信号得分: {summary['overall_score']:.2f}")
    print("详细信号:")
    for key, value in summary['details'].items():
        print(f"  {key}: {value}")