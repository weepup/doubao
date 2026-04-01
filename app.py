"""
美股信号灯工具 - Streamlit Web应用
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import DataFetcher
from indicators import IndicatorCalculator
from signal_generator import SignalGenerator, compare_signals
from visualizer import StockVisualizer
from image_generator import XiaohongshuImageGenerator
from config import TICKERS, COLOR_GREEN, COLOR_YELLOW, COLOR_RED

# 页面配置
st.set_page_config(
    page_title="美股信号灯工具",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 标题
st.title("🚦 美股信号灯工具")
st.markdown("基于量化分析的美股SPY/QQQ技术信号可视化系统")

# 侧边栏
with st.sidebar:
    st.header("设置")
    
    # 数据更新
    if st.button("🔄 更新数据", use_container_width=True):
        with st.spinner("正在更新数据..."):
            fetcher = DataFetcher()
            fetcher.update_data()
            st.success("数据更新完成！")
    
    # 股票选择
    selected_tickers = st.multiselect(
        "选择股票",
        TICKERS,
        default=TICKERS
    )
    
    # 时间范围
    time_range = st.selectbox(
        "时间范围",
        ["最近1个月", "最近3个月", "最近6个月", "最近1年", "最近2年"],
        index=3
    )
    
    # 生成小红书图片
    if st.button("📸 生成小红书图片", use_container_width=True):
        with st.spinner("正在生成图片..."):
            # 这里需要实际数据，暂时用示例
            st.info("图片生成功能需要先更新数据")
    
    st.markdown("---")
    st.markdown("### 关于")
    st.markdown("""
    本工具基于技术分析指标自动生成美股信号灯，
    提供量化交易参考。信号仅供参考，不构成投资建议。
    """)

# 主内容区
@st.cache_data(ttl=3600)  # 缓存1小时
def load_data(ticker):
    """加载数据"""
    fetcher = DataFetcher()
    data = fetcher.fetch_daily_data(ticker)
    if data is not None:
        calculator = IndicatorCalculator(data)
        indicators_df = calculator.get_indicators_df()
        generator = SignalGenerator(indicators_df)
        signals = generator.generate_all_signals()
        signal_summary = generator.get_signal_summary()
        return data, indicators_df, signals, signal_summary
    return None, None, None, None

# 显示信号灯
st.header("📊 实时信号灯")

if not selected_tickers:
    st.warning("请至少选择一只股票")
else:
    cols = st.columns(len(selected_tickers))
    
    for idx, ticker in enumerate(selected_tickers):
        with cols[idx]:
            data, indicators_df, signals, signal_summary = load_data(ticker)
            
            if data is None:
                st.error(f"无法加载 {ticker} 数据")
                continue
            
            # 信号灯显示
            signal_color = signal_summary['overall_color']
            signal_text = signal_summary['overall_text']
            signal_score = signal_summary['overall_score']
            
            # 使用HTML自定义样式
            st.markdown(f"""
            <div style="text-align: center; padding: 20px; border-radius: 15px; background-color: {signal_color}20; border: 3px solid {signal_color};">
                <h1 style="color: {signal_color}; font-size: 48px;">{ticker}</h1>
                <div style="width: 150px; height: 150px; border-radius: 50%; background-color: {signal_color}; margin: 20px auto; display: flex; align-items: center; justify-content: center;">
                    <span style="color: white; font-size: 36px; font-weight: bold;">{signal_summary['overall_signal'].upper()}</span>
                </div>
                <h2 style="color: {signal_color};">{signal_text}</h2>
                <p style="font-size: 18px;">信号强度: {signal_score:.2f}</p>
                <p style="font-size: 14px; color: #666;">最新价格: ${data['Close'].iloc[-1]:.2f}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 关键指标
            with st.expander("查看详细指标"):
                if 'details' in signal_summary:
                    details = signal_summary['details']
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("RSI", f"{details.get('rsi_value', 0):.1f}")
                        st.metric("MACD差值", f"{details.get('macd_diff', 0):.3f}")
                    with col2:
                        st.metric("价格/长期均线", f"{details.get('price_vs_ma_long', 0):.1f}%")
                        st.metric("布林带位置", f"{details.get('bb_position', 0):.1%}")

# SPY vs QQQ对比
if "SPY" in selected_tickers and "QQQ" in selected_tickers:
    st.header("⚖️ SPY vs QQQ 对比")
    
    spy_data, spy_indicators, spy_signals, spy_summary = load_data("SPY")
    qqq_data, qqq_indicators, qqq_signals, qqq_summary = load_data("QQQ")
    
    if spy_data is not None and qqq_data is not None:
        comparison = compare_signals(spy_summary, qqq_summary)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            st.metric("SPY信号", spy_summary['overall_text'], 
                     delta=f"{spy_summary['overall_score']:.2f}")
        
        with col2:
            st.metric("QQQ信号", qqq_summary['overall_text'],
                     delta=f"{qqq_summary['overall_score']:.2f}")
        
        with col3:
            st.metric("相对强度", comparison['relative_strength'])
        
        # 价格对比图表
        fig = go.Figure()
        
        # 计算归一化价格（以起始日为100）
        spy_prices = spy_data['Close'].iloc[-252:]  # 最近一年
        qqq_prices = qqq_data['Close'].iloc[-252:]
        
        spy_normalized = spy_prices / spy_prices.iloc[0] * 100
        qqq_normalized = qqq_prices / qqq_prices.iloc[0] * 100
        
        fig.add_trace(go.Scatter(
            x=spy_normalized.index,
            y=spy_normalized.values,
            name="SPY",
            line=dict(color='blue', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=qqq_normalized.index,
            y=qqq_normalized.values,
            name="QQQ",
            line=dict(color='red', width=2)
        ))
        
        fig.update_layout(
            title="SPY vs QQQ 价格走势对比（归一化）",
            xaxis_title="日期",
            yaxis_title="归一化价格 (起始日=100)",
            hovermode="x unified",
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)

# 技术分析图表
st.header("📈 技术分析图表")

selected_ticker = st.selectbox("选择股票查看图表", selected_tickers)

if selected_ticker:
    data, indicators_df, signals, signal_summary = load_data(selected_ticker)
    
    if data is not None:
        # 创建可视化器
        visualizer = StockVisualizer(selected_ticker, data, indicators_df, signals)
        
        # 价格图表
        st.subheader(f"{selected_ticker} 价格走势")
        price_fig = visualizer.create_interactive_chart()
        st.plotly_chart(price_fig, use_container_width=True)
        
        # 指标图表
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("RSI 指标")
            rsi_fig = go.Figure()
            rsi_fig.add_trace(go.Scatter(
                x=indicators_df.index[-252:],
                y=indicators_df['RSI'].iloc[-252:],
                name="RSI",
                line=dict(color='purple', width=2)
            ))
            rsi_fig.add_hline(y=70, line_dash="dash", line_color="red")
            rsi_fig.add_hline(y=30, line_dash="dash", line_color="green")
            rsi_fig.update_layout(height=400)
            st.plotly_chart(rsi_fig, use_container_width=True)
        
        with col2:
            st.subheader("MACD 指标")
            macd_fig = go.Figure()
            macd_fig.add_trace(go.Scatter(
                x=indicators_df.index[-252:],
                y=indicators_df['MACD'].iloc[-252:],
                name="MACD",
                line=dict(color='blue', width=2)
            ))
            macd_fig.add_trace(go.Scatter(
                x=indicators_df.index[-252:],
                y=indicators_df['MACD_Signal'].iloc[-252:],
                name="信号线",
                line=dict(color='red', width=1.5)
            ))
            macd_fig.update_layout(height=400)
            st.plotly_chart(macd_fig, use_container_width=True)

# 数据表
st.header("📋 历史数据")
if selected_ticker and data is not None:
    show_days = st.slider("显示天数", 30, 252, 90)
    
    display_df = data.iloc[-show_days:].copy()
    display_df['Date'] = display_df.index
    
    # 计算每日涨跌
    display_df['Change'] = display_df['Close'].pct_change() * 100
    display_df['Change'] = display_df['Change'].round(2)
    
    st.dataframe(
        display_df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Change']].sort_index(ascending=False),
        use_container_width=True
    )

# 页脚
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 14px;">
    <p>🚦 美股信号灯工具 | 量化分析系统 | 数据来源: Yahoo Finance</p>
    <p>⚠️ 免责声明: 本工具提供的信息仅供参考，不构成投资建议。投资有风险，入市需谨慎。</p>
    <p>📅 最后更新: {}</p>
</div>
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)