# 🚦 美股信号灯工具

基于量化分析的美股 SPY/QQQ 技术信号可视化系统，自动生成信号灯和小红书风格图片。

## 功能特性

- **自动数据获取**: 从 Yahoo Finance 获取 SPY/QQQ 每日股价数据
- **技术指标计算**: 移动平均线、RSI、MACD、布林带等
- **智能信号生成**: 综合多个指标生成红黄绿信号灯
- **可视化展示**: 交互式图表、信号灯显示、历史数据查看
- **社交媒体图片**: 自动生成小红书风格图片，用于社交媒体发布
- **自动化调度**: 支持每日自动更新数据和生成信号

## 系统架构

```
美股信号灯工具/
├── app.py                 # Streamlit Web应用
├── config.py              # 配置文件
├── data_fetcher.py        # 数据获取模块
├── indicators.py          # 技术指标计算模块
├── signal_generator.py    # 信号生成模块
├── visualizer.py          # 可视化模块
├── image_generator.py     # 小红书图片生成模块
├── scheduler.py           # 自动化调度模块
├── requirements.txt       # 依赖包列表
└── README.md              # 本文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**网络问题解决方案**:
```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或逐个安装核心包
pip install yfinance pandas numpy matplotlib streamlit plotly ta schedule pillow requests python-dotenv
```

### 2. 系统验证

```bash
python check_system.py
```

### 3. 启动工具（多种方式）

**方式一：菜单界面（推荐）**
```bash
python run.py
```

**方式二：Web应用**
```bash
streamlit run app.py
```

**方式三：命令行操作**
```bash
# 手动更新数据
python scheduler.py --once

# 启动自动化调度器
python scheduler.py

# 运行测试
python test.py
```

## 配置说明

在 `config.py` 中可调整以下参数：

- **股票代码**: 默认 `["SPY", "QQQ"]`
- **技术指标参数**: 均线周期、RSI周期、MACD参数等
- **信号阈值**: RSI超买超卖阈值
- **图片生成参数**: 图片尺寸、颜色主题等

## 信号逻辑

系统基于以下技术指标综合判断：

1. **移动平均线交叉**: 50日 vs 200日均线
2. **RSI指标**: 14日RSI，超买(>70)/超卖(<30)
3. **MACD指标**: 金叉/死叉信号
4. **布林带位置**: 价格在布林带中的相对位置

综合得分 > 0.3 → 绿色信号（看涨）  
综合得分 < -0.3 → 红色信号（看跌）  
介于之间 → 黄色信号（中性）

## 图片生成

系统自动生成以下类型的小红书风格图片：

1. **信号灯主图**: 包含股票代码、信号灯、关键指标
2. **详细分析图**: 包含详细技术指标和分析结论
3. **对比图**: SPY vs QQQ 信号对比

图片保存在 `xiaohongshu_images/` 目录，文件名包含日期信息。

## 自动化部署

### Windows 任务计划

1. 创建批处理文件 `run_scheduler.bat`:
   ```batch
   cd /d "C:\路径\到\项目"
   python scheduler.py
   ```

2. 使用任务计划程序设置每日定时运行

### Linux/Mac cron

```bash
# 每日上午9点运行
0 9 * * * cd /路径/到/项目 && python scheduler.py --once >> /var/log/signal_light.log 2>&1
```

## 注意事项

1. **数据源依赖**: 需要稳定的 Yahoo Finance API 访问
2. **网络要求**: 需要能够访问金融数据源
3. **存储空间**: 每日数据约占用 1-2MB/年
4. **时间同步**: 确保系统时间准确，避免数据更新延迟

## 免责声明

本工具仅供量化分析研究和学习使用，提供的信号仅供参考，不构成任何投资建议。投资者应独立判断并承担相应风险。

## 更新日志

- **v1.0.0** (2026-04-01): 初始版本发布
  - 基础数据获取和指标计算
  - 信号灯生成和可视化
  - 小红书图片自动生成
  - 自动化调度支持

## 问题反馈

如遇到问题，请检查：
1. 网络连接是否正常
2. 依赖包是否安装完整
3. 数据文件权限是否正确

如需功能建议或错误报告，请提交 Issue。