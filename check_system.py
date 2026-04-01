#!/usr/bin/env python
"""
系统验证脚本
检查所有模块是否能正常导入和运行
"""
import sys
import os

def print_section(title):
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def check_imports():
    """检查所有必要的导入"""
    print_section("1. 检查依赖包导入")
    
    required = [
        ('yfinance', 'yfinance'),
        ('pandas', 'pd'),
        ('numpy', 'np'),
        ('matplotlib', 'matplotlib'),
        ('plotly', 'plotly'),
        ('ta', 'ta'),
        ('PIL', 'PIL'),
        ('schedule', 'schedule'),
    ]
    
    all_ok = True
    for module_name, import_name in required:
        try:
            __import__(module_name)
            print(f"[OK] {import_name} 导入成功")
        except ImportError as e:
            print(f"[ERROR] {import_name} 导入失败: {e}")
            all_ok = False
    
    return all_ok

def check_modules():
    """检查项目模块"""
    print_section("2. 检查项目模块")
    
    modules = [
        'config',
        'data_fetcher',
        'indicators', 
        'signal_generator',
        'visualizer',
        'image_generator',
        'scheduler'
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"[OK] {module}.py 导入成功")
        except Exception as e:
            print(f"[ERROR] {module}.py 导入失败: {e}")
            all_ok = False
    
    return all_ok

def test_data_fetcher():
    """测试数据获取模块"""
    print_section("3. 测试数据获取")
    
    try:
        from data_fetcher import DataFetcher
        fetcher = DataFetcher()
        print("[OK] DataFetcher 实例化成功")
        
        # 测试获取SPY数据
        print("正在获取SPY数据...")
        data = fetcher.fetch_daily_data("SPY", start_date="2025-01-01")
        
        if data is None:
            print("[WARNING] 数据获取返回None，将使用备用数据")
            return False
        
        print(f"[OK] 数据获取成功: 形状 {data.shape}")
        print(f"   时间范围: {data.index[0].date()} 到 {data.index[-1].date()}")
        print(f"   最新价格: ${data['Close'].iloc[-1]:.2f}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 数据获取测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_signal_generation():
    """测试信号生成"""
    print_section("4. 测试信号生成")
    
    try:
        # 创建模拟数据
        import pandas as pd
        import numpy as np
        from datetime import datetime, timedelta
        
        dates = pd.date_range(start='2025-01-01', periods=100, freq='D')
        prices = 400 + np.cumsum(np.random.randn(100) * 2)
        
        data = pd.DataFrame({
            'Open': prices * 0.99,
            'High': prices * 1.02,
            'Low': prices * 0.98,
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, 100)
        }, index=dates)
        
        # 计算指标
        from indicators import IndicatorCalculator
        calculator = IndicatorCalculator(data)
        indicators_df = calculator.get_indicators_df()
        
        print(f"[OK] 指标计算成功，{len(indicators_df.columns)} 个指标列")
        
        # 生成信号
        from signal_generator import SignalGenerator
        generator = SignalGenerator(indicators_df)
        signals = generator.generate_all_signals()
        summary = generator.get_signal_summary()
        
        print(f"[OK] 信号生成成功")
        print(f"   总体信号: {summary['overall_signal']} ({summary['overall_text']})")
        print(f"   信号得分: {summary['overall_score']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 信号生成测试失败: {e}")
        return False

def test_image_generation():
    """测试图片生成"""
    print_section("5. 测试图片生成")
    
    try:
        from image_generator import XiaohongshuImageGenerator
        
        # 创建测试数据
        test_signals = {
            'overall': 'neutral',
            'overall_score': 0.1,
            'overall_text': '中性信号',
            'overall_color': '#FFFF00',
            'details': {
                'rsi_value': 55.5,
                'macd_diff': 0.02,
                'price_vs_ma_long': 2.5,
                'bb_position': 0.6,
                'ma_signal': 'neutral',
                'rsi_signal': 'neutral',
                'macd_signal': 'neutral',
                'bb_signal': 'neutral'
            }
        }
        
        test_indicators = {
            'price': 450.32,
            'rsi': 55.5,
            'macd_diff': 0.02,
            'price_vs_ma_long': 2.5,
            'bb_position': 0.6,
            'atr': 3.2
        }
        
        generator = XiaohongshuImageGenerator(
            "SPY", test_signals, test_indicators, "2026-04-01"
        )
        
        # 生成图片
        signal_img = generator.create_signal_image()
        detail_img = generator.create_detailed_analysis_image()
        
        # 保存测试图片
        os.makedirs("test_output", exist_ok=True)
        signal_img.save("test_output/test_signal.jpg", quality=90)
        detail_img.save("test_output/test_detail.jpg", quality=90)
        
        print("[OK] 图片生成测试成功")
        print("   生成文件: test_output/test_signal.jpg")
        print("            test_output/test_detail.jpg")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 图片生成测试失败: {e}")
        return False

def main():
    print("美股信号灯工具 - 系统验证")
    print("开始检查系统完整性...")
    
    results = []
    
    # 检查导入
    results.append(("依赖包导入", check_imports()))
    results.append(("项目模块导入", check_modules()))
    results.append(("数据获取", test_data_fetcher()))
    results.append(("信号生成", test_signal_generation()))
    results.append(("图片生成", test_image_generation()))
    
    # 总结
    print_section("验证结果")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    
    print(f"总计测试项: {total}")
    print(f"通过项: {passed}")
    print(f"失败项: {total - passed}")
    
    if total - passed > 0:
        print("\n[ERROR] 系统验证失败，请解决以下问题:")
        for name, success in results:
            if not success:
                print(f"  - {name}")
    else:
        print("\n[OK] 系统验证通过！所有模块正常运行")
        print("\n下一步建议:")
        print("1. 运行 'python run.py' 启动菜单界面")
        print("2. 运行 'streamlit run app.py' 启动Web应用")
        print("3. 运行 'python scheduler.py --once' 手动更新数据")

if __name__ == "__main__":
    # 添加当前目录到路径
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    main()