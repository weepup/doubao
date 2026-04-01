"""
测试脚本 - 验证整个流程
"""
import os
import sys
from datetime import datetime, timedelta

# 创建必要目录
os.makedirs("data", exist_ok=True)
os.makedirs("images", exist_ok=True)
os.makedirs("xiaohongshu_images", exist_ok=True)
os.makedirs("charts", exist_ok=True)

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("美股信号灯工具 - 系统测试")
print("=" * 50)

try:
    from data_fetcher import DataFetcher
    print("[OK] 数据获取模块导入成功")
except Exception as e:
    print(f"[ERROR] 数据获取模块导入失败: {e}")
    sys.exit(1)

try:
    from indicators import IndicatorCalculator
    print("[OK] 指标计算模块导入成功")
except Exception as e:
    print(f"[ERROR] 指标计算模块导入失败: {e}")
    sys.exit(1)

try:
    from signal_generator import SignalGenerator
    print("[OK] 信号生成模块导入成功")
except Exception as e:
    print(f"[ERROR] 信号生成模块导入失败: {e}")
    sys.exit(1)

try:
    from image_generator import XiaohongshuImageGenerator
    print("[OK] 图片生成模块导入成功")
except Exception as e:
    print(f"[ERROR] 图片生成模块导入失败: {e}")
    sys.exit(1)

print("\n测试数据获取...")
fetcher = DataFetcher()

# 获取SPY数据（使用较短的时间范围以加快测试）
end_date = datetime.now().strftime("%Y-%m-%d")
start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

print(f"获取SPY数据，时间范围: {start_date} 到 {end_date}")
spy_data = fetcher.fetch_daily_data("SPY", start_date=start_date, end_date=end_date)

if spy_data is None or spy_data.empty:
    print("[ERROR] 获取SPY数据失败")
    # 尝试使用更早的日期
    start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    print(f"尝试更早的时间范围: {start_date} 到 {end_date}")
    spy_data = fetcher.fetch_daily_data("SPY", start_date=start_date, end_date=end_date)

if spy_data is None or spy_data.empty:
    print("[ERROR] 无法获取SPY数据，测试终止")
    sys.exit(1)

print(f"[OK] SPY数据获取成功: 形状 {spy_data.shape}, 最新日期 {spy_data.index[-1].date()}")

print("\n测试指标计算...")
calculator = IndicatorCalculator(spy_data)
indicators_df = calculator.get_indicators_df()
latest_indicators = calculator.get_latest_indicators()

print(f"[OK] 指标计算成功，共 {len(indicators_df.columns)} 个指标列")
print("最新指标值:")
for key, value in list(latest_indicators.items())[:5]:  # 显示前5个
    print(f"  {key}: {value:.4f}")

print("\n测试信号生成...")
generator = SignalGenerator(indicators_df)
signals = generator.generate_all_signals()
signal_summary = generator.get_signal_summary()

print(f"[OK] 信号生成成功")
print(f"总体信号: {signal_summary['overall_signal']} ({signal_summary['overall_text']})")
print(f"信号得分: {signal_summary['overall_score']:.2f}")
print("详细信号:")
for key, value in signal_summary['details'].items():
    if isinstance(value, float):
        print(f"  {key}: {value:.4f}")
    else:
        print(f"  {key}: {value}")

print("\n测试小红书图片生成...")
# 创建测试用的指标数据
test_indicators = {
    'price': latest_indicators.get('price', 450.32),
    'rsi': latest_indicators.get('rsi', 50),
    'macd_diff': latest_indicators.get('macd_diff', 0),
    'price_vs_ma_long': latest_indicators.get('price_vs_ma_long', 0),
    'bb_position': latest_indicators.get('bb_position', 0.5),
    'atr': latest_indicators.get('atr', 0)
}

image_generator = XiaohongshuImageGenerator(
    "SPY", 
    signal_summary, 
    test_indicators,
    date=datetime.now().strftime("%Y-%m-%d")
)

try:
    # 生成信号灯图片
    signal_img = image_generator.create_signal_image()
    signal_img.save("test_signal_image.jpg", quality=95)
    print("[OK] 信号灯图片生成成功: test_signal_image.jpg")
    
    # 生成详细分析图片
    detail_img = image_generator.create_detailed_analysis_image()
    detail_img.save("test_detail_image.jpg", quality=95)
    print("[OK] 详细分析图片生成成功: test_detail_image.jpg")
    
except Exception as e:
    print(f"[ERROR] 图片生成失败: {e}")

print("\n测试Streamlit应用导入...")
try:
    import streamlit as st
    print("[OK] Streamlit导入成功")
except Exception as e:
    print(f"[ERROR] Streamlit导入失败: {e}")

print("\n" + "=" * 50)
print("[SUCCESS] 系统测试完成！")
print("\n下一步:")
print("1. 运行 'python app.py' 启动Web应用")
print("2. 运行 'python scheduler.py --once' 手动更新数据")
print("3. 设置定时任务运行 'python scheduler.py' 实现每日自动化")