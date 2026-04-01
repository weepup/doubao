#!/usr/bin/env python
"""
美股信号灯工具 - 命令行启动器
"""
import sys
import os
import subprocess
import webbrowser
import time

def print_menu():
    print("\n" + "="*50)
    print("🚦 美股信号灯工具 - 量化分析系统")
    print("="*50)
    print("1. 📊 启动Web应用 (Streamlit)")
    print("2. 🔄 手动更新数据")
    print("3. 🧪 运行系统测试")
    print("4. 📸 生成小红书图片")
    print("5. ⚙️  查看配置文件")
    print("6. 📈 查看数据统计")
    print("7. 🚪 退出")
    print("="*50)

def check_dependencies():
    """检查依赖包是否已安装"""
    required_packages = [
        'yfinance', 'pandas', 'numpy', 'matplotlib', 
        'streamlit', 'plotly', 'ta', 'schedule', 'pillow'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"⚠️  缺少依赖包: {', '.join(missing)}")
        print("请运行: pip install -r requirements.txt")
        return False
    return True

def start_web_app():
    """启动Streamlit Web应用"""
    print("正在启动Web应用...")
    print("浏览器将自动打开 http://localhost:8501")
    print("按 Ctrl+C 停止应用")
    
    # 启动Streamlit
    cmd = [sys.executable, "-m", "streamlit", "run", "app.py"]
    subprocess.run(cmd)

def update_data():
    """手动更新数据"""
    print("正在更新数据...")
    from data_fetcher import DataFetcher
    fetcher = DataFetcher()
    fetcher.update_data()
    print("数据更新完成！")

def run_tests():
    """运行系统测试"""
    print("正在运行系统测试...")
    subprocess.run([sys.executable, "test.py"])

def generate_images():
    """生成小红书图片"""
    print("正在生成小红书图片...")
    try:
        from data_fetcher import DataFetcher
        from indicators import IndicatorCalculator
        from signal_generator import SignalGenerator
        from image_generator import XiaohongshuImageGenerator
        from config import TICKERS
        import datetime
        
        fetcher = DataFetcher()
        
        for ticker in TICKERS:
            print(f"处理 {ticker}...")
            data = fetcher.fetch_daily_data(ticker)
            if data is None or data.empty:
                print(f"  {ticker} 数据为空，跳过")
                continue
            
            calculator = IndicatorCalculator(data)
            indicators_df = calculator.get_indicators_df()
            latest_indicators = calculator.get_latest_indicators()
            
            generator = SignalGenerator(indicators_df)
            signals = generator.generate_all_signals()
            signal_summary = generator.get_signal_summary()
            
            image_generator = XiaohongshuImageGenerator(
                ticker, 
                signal_summary, 
                latest_indicators,
                date=datetime.datetime.now().strftime("%Y-%m-%d")
            )
            
            # 生成所有图片
            signal_img = image_generator.create_signal_image()
            detail_img = image_generator.create_detailed_analysis_image()
            
            # 保存图片
            output_dir = "xiaohongshu_images"
            os.makedirs(output_dir, exist_ok=True)
            
            signal_img.save(f"{output_dir}/{ticker}_signal_{datetime.datetime.now().strftime('%Y%m%d')}.jpg", quality=95)
            detail_img.save(f"{output_dir}/{ticker}_detail_{datetime.datetime.now().strftime('%Y%m%d')}.jpg", quality=95)
            
            print(f"  {ticker} 图片生成成功")
        
        # 生成对比图（如果有SPY和QQQ）
        if len(TICKERS) >= 2:
            print("生成对比图...")
            # 这里可以添加对比图生成逻辑
            pass
        
        print(f"图片已保存到 {output_dir}/ 目录")
        
    except Exception as e:
        print(f"生成图片时出错: {e}")

def view_config():
    """查看配置文件"""
    print("\n当前配置:")
    with open("config.py", "r", encoding="utf-8") as f:
        print(f.read())

def view_stats():
    """查看数据统计"""
    try:
        from data_fetcher import DataFetcher
        from config import TICKERS
        
        fetcher = DataFetcher()
        
        for ticker in TICKERS:
            cache_path = os.path.join("data", f"{ticker}_daily.csv")
            if os.path.exists(cache_path):
                data = pd.read_csv(cache_path, index_col=0, parse_dates=True)
                print(f"\n{ticker} 数据统计:")
                print(f"  时间范围: {data.index[0].date()} 到 {data.index[-1].date()}")
                print(f"  交易日数: {len(data)}")
                print(f"  最新价格: ${data['Close'].iloc[-1]:.2f}")
                print(f"  价格变化: {((data['Close'].iloc[-1] / data['Close'].iloc[0]) - 1) * 100:.2f}%")
            else:
                print(f"\n{ticker} 无缓存数据")
    
    except Exception as e:
        print(f"查看统计时出错: {e}")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("🔍 检查依赖包...")
    if not check_dependencies():
        print("\n是否继续？(依赖包缺失可能导致功能异常)")
        choice = input("输入 y 继续，其他键退出: ")
        if choice.lower() != 'y':
            return
    
    while True:
        print_menu()
        
        try:
            choice = input("\n请选择操作 (1-7): ").strip()
            
            if choice == "1":
                start_web_app()
            elif choice == "2":
                update_data()
            elif choice == "3":
                run_tests()
            elif choice == "4":
                generate_images()
            elif choice == "5":
                view_config()
            elif choice == "6":
                view_stats()
            elif choice == "7":
                print("感谢使用美股信号灯工具！")
                break
            else:
                print("无效选择，请重新输入")
        
        except KeyboardInterrupt:
            print("\n\n操作已取消")
            continue
        except Exception as e:
            print(f"发生错误: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    # 确保导入路径
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    # 检查pandas是否可用
    try:
        import pandas as pd
    except ImportError:
        pd = None
    
    main()