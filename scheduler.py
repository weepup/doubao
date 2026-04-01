"""
自动化调度模块
"""
import schedule
import time
import datetime
import logging
import os
import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import DataFetcher
from indicators import IndicatorCalculator
from signal_generator import SignalGenerator
from image_generator import XiaohongshuImageGenerator

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('signal_light_scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def update_data_and_signals():
    """更新数据并生成信号"""
    logger.info("开始每日数据更新...")
    
    try:
        # 更新数据
        fetcher = DataFetcher()
        fetcher.update_data()
        
        # 为每个股票生成信号和图片
        from config import TICKERS
        
        all_signals = {}
        
        for ticker in TICKERS:
            logger.info(f"处理 {ticker}...")
            
            # 加载数据
            data = fetcher.fetch_daily_data(ticker)
            if data is None or data.empty:
                logger.warning(f"{ticker} 数据为空，跳过")
                continue
            
            # 计算指标
            calculator = IndicatorCalculator(data)
            indicators_df = calculator.get_indicators_df()
            
            # 生成信号
            generator = SignalGenerator(indicators_df)
            signals = generator.generate_all_signals()
            signal_summary = generator.get_signal_summary()
            
            # 获取最新指标值
            latest_indicators = calculator.get_latest_indicators()
            
            # 生成小红书图片
            image_generator = XiaohongshuImageGenerator(
                ticker, 
                signal_summary, 
                latest_indicators,
                date=datetime.datetime.now().strftime("%Y-%m-%d")
            )
            image_generator.save_images()
            
            all_signals[ticker] = signal_summary
            
            logger.info(f"{ticker} 信号: {signal_summary['overall_text']}, 得分: {signal_summary['overall_score']:.2f}")
        
        # 生成对比图
        if "SPY" in all_signals and "QQQ" in all_signals:
            from image_generator import XiaohongshuImageGenerator
            spy_indicators = all_signals["SPY"]
            qqq_indicators = all_signals["QQQ"]
            
            # 使用SPY的图片生成器创建对比图
            image_generator = XiaohongshuImageGenerator(
                "SPY",
                spy_indicators,
                {},
                date=datetime.datetime.now().strftime("%Y-%m-%d")
            )
            
            # 创建对比图（需要调整方法）
            try:
                comparison_img = image_generator.create_comparison_image(spy_indicators, qqq_indicators)
                output_dir = "xiaohongshu_images"
                os.makedirs(output_dir, exist_ok=True)
                comparison_img.save(f"{output_dir}/SPY_vs_QQQ_comparison_{datetime.datetime.now().strftime('%Y%m%d')}.jpg", quality=95)
                logger.info("SPY vs QQQ 对比图已生成")
            except Exception as e:
                logger.error(f"生成对比图失败: {e}")
        
        logger.info("每日数据更新完成")
        
    except Exception as e:
        logger.error(f"更新数据失败: {e}", exc_info=True)

def generate_daily_report():
    """生成每日报告"""
    logger.info("生成每日报告...")
    # 可以扩展：发送邮件、生成PDF报告等
    pass

def setup_scheduler():
    """设置调度器"""
    # 每日上午9点（市场开盘前）更新数据
    schedule.every().day.at("09:00").do(update_data_and_signals)
    
    # 每日下午4点（市场收盘后）生成报告
    schedule.every().day.at("16:00").do(generate_daily_report)
    
    # 立即运行一次
    update_data_and_signals()
    
    logger.info("调度器已启动，每日9:00和16:00运行")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次

def run_once():
    """单次运行"""
    update_data_and_signals()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="美股信号灯调度器")
    parser.add_argument("--once", action="store_true", help="单次运行")
    
    args = parser.parse_args()
    
    if args.once:
        run_once()
    else:
        setup_scheduler()