"""
小红书图片生成模块
"""
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os
from datetime import datetime
from config import (
    IMAGE_WIDTH, IMAGE_HEIGHT, BACKGROUND_COLOR, TEXT_COLOR, 
    ACCENT_COLOR, COLOR_GREEN, COLOR_YELLOW, COLOR_RED
)

class XiaohongshuImageGenerator:
    def __init__(self, ticker, signals, indicators, date=None):
        self.ticker = ticker
        self.signals = signals
        self.indicators = indicators
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.image = None
        
        # 字体路径（假设使用默认字体，实际可能需要指定）
        try:
            self.font_large = ImageFont.truetype("arial.ttf", 72)
            self.font_medium = ImageFont.truetype("arial.ttf", 48)
            self.font_small = ImageFont.truetype("arial.ttf", 36)
            self.font_tiny = ImageFont.truetype("arial.ttf", 24)
        except:
            # 如果找不到字体，使用默认字体
            self.font_large = ImageFont.load_default()
            self.font_medium = ImageFont.load_default()
            self.font_small = ImageFont.load_default()
            self.font_tiny = ImageFont.load_default()
    
    def create_signal_image(self):
        """创建信号灯主图"""
        img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), color=BACKGROUND_COLOR)
        draw = ImageDraw.Draw(img)
        
        # 标题
        title = f"{self.ticker} 美股信号灯"
        draw.text((IMAGE_WIDTH//2, 150), title, font=self.font_large, fill=TEXT_COLOR, anchor="mm")
        
        # 日期
        date_text = f"更新日期: {self.date}"
        draw.text((IMAGE_WIDTH//2, 250), date_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # 信号灯
        signal = self.signals.get('overall', 'unknown')
        color = self.signals.get('overall_color', '#999999')
        text = self.signals.get('overall_text', '未知')
        score = self.signals.get('overall_score', 0)
        
        # 绘制大信号灯
        light_radius = 300
        light_center = (IMAGE_WIDTH//2, IMAGE_HEIGHT//2 - 50)
        draw.ellipse([light_center[0]-light_radius, light_center[1]-light_radius,
                      light_center[0]+light_radius, light_center[1]+light_radius],
                     fill=color, outline=None)
        
        # 信号文字
        draw.text(light_center, signal.upper(), font=self.font_large, fill='white', anchor="mm")
        
        # 信号描述
        draw.text((IMAGE_WIDTH//2, light_center[1] + light_radius + 80), 
                  text, font=self.font_medium, fill=TEXT_COLOR, anchor="mm")
        
        # 信号得分
        score_text = f"信号强度: {score:.2f}"
        draw.text((IMAGE_WIDTH//2, light_center[1] + light_radius + 140), 
                  score_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # 关键指标
        indicators_text = self._format_indicators_text()
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT - 300), 
                  indicators_text, font=self.font_tiny, fill=TEXT_COLOR, anchor="mm")
        
        # 底部水印
        watermark = "美股信号灯工具 | 量化分析"
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT - 100), 
                  watermark, font=self.font_tiny, fill="#999999", anchor="mm")
        
        self.image = img
        return img
    
    def create_comparison_image(self, spy_signals, qqq_signals):
        """创建SPY vs QQQ对比图"""
        img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), color=BACKGROUND_COLOR)
        draw = ImageDraw.Draw(img)
        
        # 标题
        title = "SPY vs QQQ 信号对比"
        draw.text((IMAGE_WIDTH//2, 150), title, font=self.font_large, fill=TEXT_COLOR, anchor="mm")
        
        # 日期
        date_text = f"更新日期: {self.date}"
        draw.text((IMAGE_WIDTH//2, 250), date_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # SPY信号灯
        spy_signal = spy_signals.get('overall', 'unknown')
        spy_color = spy_signals.get('overall_color', '#999999')
        spy_text = spy_signals.get('overall_text', '未知')
        
        spy_center = (IMAGE_WIDTH//4, IMAGE_HEIGHT//2 - 50)
        spy_radius = 200
        draw.ellipse([spy_center[0]-spy_radius, spy_center[1]-spy_radius,
                      spy_center[0]+spy_radius, spy_center[1]+spy_radius],
                     fill=spy_color, outline=None)
        draw.text(spy_center, "SPY", font=self.font_medium, fill='white', anchor="mm")
        draw.text((spy_center[0], spy_center[1] + spy_radius + 60), 
                  spy_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # QQQ信号灯
        qqq_signal = qqq_signals.get('overall', 'unknown')
        qqq_color = qqq_signals.get('overall_color', '#999999')
        qqq_text = qqq_signals.get('overall_text', '未知')
        
        qqq_center = (3*IMAGE_WIDTH//4, IMAGE_HEIGHT//2 - 50)
        qqq_radius = 200
        draw.ellipse([qqq_center[0]-qqq_radius, qqq_center[1]-qqq_radius,
                      qqq_center[0]+qqq_radius, qqq_center[1]+qqq_radius],
                     fill=qqq_color, outline=None)
        draw.text(qqq_center, "QQQ", font=self.font_medium, fill='white', anchor="mm")
        draw.text((qqq_center[0], qqq_center[1] + qqq_radius + 60), 
                  qqq_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # 相对强度
        spy_score = spy_signals.get('overall_score', 0)
        qqq_score = qqq_signals.get('overall_score', 0)
        
        if spy_score > qqq_score:
            strength_text = "SPY 相对强势"
        elif spy_score < qqq_score:
            strength_text = "QQQ 相对强势"
        else:
            strength_text = "两者相对均衡"
        
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT//2 + 200), 
                  strength_text, font=self.font_medium, fill=ACCENT_COLOR, anchor="mm")
        
        # 详细指标对比
        comparison_text = self._format_comparison_text(spy_signals, qqq_signals)
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT - 300), 
                  comparison_text, font=self.font_tiny, fill=TEXT_COLOR, anchor="mm")
        
        # 底部水印
        watermark = "美股信号灯工具 | 量化分析"
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT - 100), 
                  watermark, font=self.font_tiny, fill="#999999", anchor="mm")
        
        return img
    
    def create_detailed_analysis_image(self):
        """创建详细分析图"""
        img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), color=BACKGROUND_COLOR)
        draw = ImageDraw.Draw(img)
        
        # 标题
        title = f"{self.ticker} 详细技术分析"
        draw.text((IMAGE_WIDTH//2, 120), title, font=self.font_large, fill=TEXT_COLOR, anchor="mm")
        
        # 日期
        date_text = f"更新日期: {self.date}"
        draw.text((IMAGE_WIDTH//2, 200), date_text, font=self.font_small, fill=TEXT_COLOR, anchor="mm")
        
        # 信号灯（小）
        signal = self.signals.get('overall', 'unknown')
        color = self.signals.get('overall_color', '#999999')
        text = self.signals.get('overall_text', '未知')
        
        signal_center = (IMAGE_WIDTH//2, 350)
        signal_radius = 80
        draw.ellipse([signal_center[0]-signal_radius, signal_center[1]-signal_radius,
                      signal_center[0]+signal_radius, signal_center[1]+signal_radius],
                     fill=color, outline=None)
        draw.text(signal_center, signal.upper(), font=self.font_medium, fill='white', anchor="mm")
        
        # 信号描述
        draw.text((IMAGE_WIDTH//2, 450), text, font=self.font_medium, fill=TEXT_COLOR, anchor="mm")
        
        # 详细指标
        y_offset = 550
        details = [
            ("📈 价格", f"${self.indicators.get('price', 0):.2f}"),
            ("📊 RSI", f"{self.indicators.get('rsi', 0):.1f}"),
            ("🔀 MACD", f"{self.indicators.get('macd_diff', 0):.3f}"),
            ("📏 均线交叉", self._get_ma_cross_text()),
            ("🎯 布林带位置", f"{self.indicators.get('bb_position', 0):.1%}"),
            ("📉 ATR", f"{self.indicators.get('atr', 0):.2f}")
        ]
        
        for label, value in details:
            draw.text((200, y_offset), label, font=self.font_small, fill=TEXT_COLOR, anchor="lm")
            draw.text((IMAGE_WIDTH - 200, y_offset), value, font=self.font_small, fill=ACCENT_COLOR, anchor="rm")
            y_offset += 70
        
        # 分析结论
        conclusion = self._generate_conclusion()
        draw.text((IMAGE_WIDTH//2, y_offset + 50), "分析结论", font=self.font_medium, fill=TEXT_COLOR, anchor="mm")
        draw.text((IMAGE_WIDTH//2, y_offset + 120), conclusion, font=self.font_small, fill=TEXT_COLOR, anchor="mm", align="center")
        
        # 底部水印
        watermark = "美股信号灯工具 | 量化分析"
        draw.text((IMAGE_WIDTH//2, IMAGE_HEIGHT - 80), 
                  watermark, font=self.font_tiny, fill="#999999", anchor="mm")
        
        return img
    
    def _format_indicators_text(self):
        """格式化指标文本"""
        lines = []
        lines.append(f"📊 RSI: {self.indicators.get('rsi', 0):.1f}")
        lines.append(f"🔀 MACD差值: {self.indicators.get('macd_diff', 0):.3f}")
        lines.append(f"📏 价格/长期均线: {self.indicators.get('price_vs_ma_long', 0):.1f}%")
        lines.append(f"🎯 布林带位置: {self.indicators.get('bb_position', 0):.1%}")
        return "\n".join(lines)
    
    def _format_comparison_text(self, spy_signals, qqq_signals):
        """格式化对比文本"""
        lines = []
        lines.append("📈 关键指标对比:")
        lines.append(f"SPY RSI: {spy_signals.get('details', {}).get('rsi_value', 0):.1f} | QQQ RSI: {qqq_signals.get('details', {}).get('rsi_value', 0):.1f}")
        lines.append(f"SPY MACD差值: {spy_signals.get('details', {}).get('macd_diff', 0):.3f} | QQQ MACD差值: {qqq_signals.get('details', {}).get('macd_diff', 0):.3f}")
        lines.append(f"SPY 信号得分: {spy_signals.get('overall_score', 0):.2f} | QQQ 信号得分: {qqq_signals.get('overall_score', 0):.2f}")
        return "\n".join(lines)
    
    def _get_ma_cross_text(self):
        """获取均线交叉文本"""
        ma_cross = self.signals.get('details', {}).get('ma', 'neutral')
        if ma_cross == 'bullish':
            return "金叉看涨"
        elif ma_cross == 'bearish':
            return "死叉看跌"
        else:
            return "中性"
    
    def _generate_conclusion(self):
        """生成分析结论"""
        signal = self.signals.get('overall', 'unknown')
        rsi = self.indicators.get('rsi', 50)
        macd_diff = self.indicators.get('macd_diff', 0)
        
        if signal == 'green':
            if rsi > 70:
                return f"强势看涨，但RSI已超买({rsi:.1f})，建议谨慎追高"
            else:
                return f"看涨信号明确，MACD差值({macd_diff:.3f})为正，趋势向好"
        elif signal == 'red':
            if rsi < 30:
                return f"弱势看跌，但RSI已超卖({rsi:.1f})，可能接近底部"
            else:
                return f"看跌信号明显，MACD差值({macd_diff:.3f})为负，注意风险"
        else:
            return f"市场震荡整理，RSI({rsi:.1f})中性，建议观望"
    
    def save_images(self, output_dir="xiaohongshu_images"):
        """保存所有图片"""
        os.makedirs(output_dir, exist_ok=True)
        
        # 信号灯主图
        signal_img = self.create_signal_image()
        signal_img.save(f"{output_dir}/{self.ticker}_signal_{self.date.replace('-', '')}.jpg", quality=95)
        
        # 详细分析图
        detail_img = self.create_detailed_analysis_image()
        detail_img.save(f"{output_dir}/{self.ticker}_analysis_{self.date.replace('-', '')}.jpg", quality=95)
        
        print(f"小红书图片已保存至 {output_dir}/")

if __name__ == "__main__":
    # 测试
    test_signals = {
        'overall': 'green',
        'overall_color': COLOR_GREEN,
        'overall_text': '看涨信号',
        'overall_score': 0.75,
        'details': {
            'ma': 'bullish',
            'rsi_value': 65.5,
            'macd_diff': 0.023,
            'price_vs_ma_long': 5.2,
            'bb_position': 0.65
        }
    }
    
    test_indicators = {
        'price': 450.32,
        'rsi': 65.5,
        'macd_diff': 0.023,
        'price_vs_ma_long': 5.2,
        'bb_position': 0.65,
        'atr': 3.21
    }
    
    generator = XiaohongshuImageGenerator("SPY", test_signals, test_indicators)
    generator.save_images()