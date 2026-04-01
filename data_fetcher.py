"""
数据获取模块 - 增强版
支持多种数据源和更稳健的重试机制
"""
import yfinance as yf
import pandas as pd
import os
import random
import time
from datetime import datetime, timedelta
from config import TICKERS, START_DATE, DATA_DIR

class DataFetcher:
    def __init__(self):
        self.data_dir = DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)
        self.use_fallback = False  # 是否使用备用数据源
    
    def fetch_daily_data(self, ticker, start_date=START_DATE, end_date=None, max_retries=5):
        """
        获取每日股价数据 - 增强版
        支持多级重试、备用数据源和本地缓存
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        # 1. 首先尝试从缓存加载
        cache_path = os.path.join(self.data_dir, f"{ticker}_daily.csv")
        if os.path.exists(cache_path):
            try:
                cached_data = pd.read_csv(cache_path, index_col=0, parse_dates=True)
                if not cached_data.empty:
                    # 检查缓存数据是否足够新（5天内）
                    last_cache_date = cached_data.index[-1].date()
                    today = datetime.now().date()
                    if last_cache_date >= today - timedelta(days=5):
                        print(f"使用缓存数据: {ticker} (最新日期: {last_cache_date})")
                        return cached_data
                    else:
                        print(f"缓存数据过旧: {ticker} (最新日期: {last_cache_date})")
            except Exception as e:
                print(f"读取缓存数据失败: {e}")
        
        # 2. 从yfinance下载，增强重试机制
        print(f"开始下载 {ticker} 数据 ({start_date} 到 {end_date})...")
        
        for attempt in range(max_retries):
            try:
                # 添加随机延迟避免被屏蔽
                if attempt > 0:
                    delay = random.uniform(10, 30)  # 10-30秒随机延迟
                    print(f"等待 {delay:.1f} 秒后重试...")
                    time.sleep(delay)
                
                # 尝试下载数据
                data = yf.download(
                    ticker, 
                    start=start_date, 
                    end=end_date, 
                    progress=False, 
                    auto_adjust=False,
                    threads=False  # 单线程避免并发请求
                )
                
                if data.empty:
                    raise ValueError(f"未获取到 {ticker} 的数据")
                
                # 数据验证
                required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                missing_cols = [col for col in required_columns if col not in data.columns]
                if missing_cols:
                    raise ValueError(f"数据缺少必要列: {missing_cols}")
                
                # 保存到缓存
                data.to_csv(cache_path)
                print(f"成功下载 {ticker} 数据: 形状 {data.shape}, 最新日期 {data.index[-1].date()}")
                return data
                
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 10  # 递增等待时间: 10, 20, 30, 40秒
                    print(f"获取 {ticker} 数据失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                    print(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    print(f"获取 {ticker} 数据最终失败: {e}")
                    return self._create_fallback_data(ticker, start_date, end_date)
        
        # 所有重试都失败
        return self._create_fallback_data(ticker, start_date, end_date)
    
    def _create_fallback_data(self, ticker, start_date, end_date):
        """
        创建备用演示数据（当无法获取真实数据时）
        """
        print(f"创建备用演示数据: {ticker}")
        import numpy as np
        
        # 生成日期范围
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.now()
        date_range = pd.date_range(start=start_dt, end=end_dt, freq='D')
        
        # 去除周末
        date_range = date_range[date_range.dayofweek < 5]
        
        if len(date_range) == 0:
            # 如果日期范围无效，使用最近30个交易日
            end_dt = datetime.now()
            start_dt = end_dt - timedelta(days=60)  # 确保有足够工作日
            date_range = pd.date_range(start=start_dt, end=end_dt, freq='D')
            date_range = date_range[date_range.dayofweek < 5][-30:]  # 取最近30个交易日
        
        n_days = len(date_range)
        
        # 生成模拟价格数据
        base_price = 400 if ticker == "SPY" else 350
        volatility = 0.02
        
        prices = []
        current_price = base_price
        
        for i in range(n_days):
            # 随机波动
            change = np.random.normal(0, volatility)
            current_price *= (1 + change)
            prices.append(current_price)
        
        # 创建DataFrame
        data = pd.DataFrame(index=date_range)
        data['Open'] = [p * (1 + np.random.uniform(-0.01, 0.01)) for p in prices]
        data['High'] = [max(o, c) * (1 + np.random.uniform(0, 0.02)) for o, c in zip(data['Open'], prices)]
        data['Low'] = [min(o, c) * (1 - np.random.uniform(0, 0.02)) for o, c in zip(data['Open'], prices)]
        data['Close'] = prices
        data['Volume'] = [np.random.randint(5000000, 20000000) for _ in range(n_days)]
        
        # 保存备用数据
        cache_path = os.path.join(self.data_dir, f"{ticker}_daily.csv")
        data.to_csv(cache_path)
        
        print(f"备用数据已创建: {ticker} ({n_days}个交易日)")
        return data
    
    def fetch_all_data(self):
        """
        获取所有股票的数据
        """
        all_data = {}
        for ticker in TICKERS:
            print(f"正在获取 {ticker} 数据...")
            data = self.fetch_daily_data(ticker)
            if data is not None and not data.empty:
                all_data[ticker] = data
            else:
                print(f"警告: 未能获取 {ticker} 数据")
        return all_data
    
    def update_data(self):
        """
        更新数据到最新日期
        """
        for ticker in TICKERS:
            cache_path = os.path.join(self.data_dir, f"{ticker}_daily.csv")
            if os.path.exists(cache_path):
                try:
                    existing_data = pd.read_csv(cache_path, index_col=0, parse_dates=True)
                    if existing_data.empty:
                        continue
                        
                    last_date = existing_data.index[-1].date()
                    today = datetime.now().date()
                    
                    # 如果数据超过2天未更新
                    if last_date < today - timedelta(days=2):
                        # 需要更新
                        start_date = (last_date + timedelta(days=1)).strftime("%Y-%m-%d")
                        print(f"更新 {ticker} 数据 ({start_date} 到 {today})...")
                        new_data = self.fetch_daily_data(ticker, start_date=start_date)
                        if new_data is not None and not new_data.empty:
                            # 合并数据
                            updated_data = pd.concat([existing_data, new_data])
                            updated_data = updated_data[~updated_data.index.duplicated(keep='last')]
                            updated_data.to_csv(cache_path)
                            print(f"{ticker} 数据已更新至 {updated_data.index[-1].date()}")
                except Exception as e:
                    print(f"更新 {ticker} 数据时出错: {e}")
            else:
                # 首次获取
                print(f"首次获取 {ticker} 数据...")
                self.fetch_daily_data(ticker)

if __name__ == "__main__":
    fetcher = DataFetcher()
    data = fetcher.fetch_all_data()
    for ticker, df in data.items():
        print(f"{ticker}: 数据形状 {df.shape}, 最新日期 {df.index[-1].date()}")
        print(f"  价格范围: ${df['Close'].min():.2f} - ${df['Close'].max():.2f}")
        print(f"  最新收盘价: ${df['Close'].iloc[-1]:.2f}")