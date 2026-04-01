"""
配置参数
"""

# 股票代码
TICKERS = ["SPY", "QQQ"]

# 数据获取参数
START_DATE = "2020-01-01"
END_DATE = None  # 默认为今天

# 技术指标参数
MA_SHORT = 50   # 短期均线
MA_LONG = 200   # 长期均线
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# 信号阈值
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30

# 信号灯颜色
COLOR_GREEN = "#00FF00"
COLOR_YELLOW = "#FFFF00"
COLOR_RED = "#FF0000"

# 图片生成参数
IMAGE_WIDTH = 1080
IMAGE_HEIGHT = 1920  # 小红书竖图比例
BACKGROUND_COLOR = "#FFFFFF"
TEXT_COLOR = "#333333"
ACCENT_COLOR = "#FF2442"  # 小红书品牌色

# 数据存储路径
DATA_DIR = "data"
IMAGE_DIR = "images"