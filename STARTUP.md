# 🚀 美股信号灯工具 - 快速启动指南

## 系统要求
- Python 3.8+
- 稳定的网络连接（用于获取美股数据）

## 第一步：安装依赖

### 方案A：使用国内镜像（推荐）
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方案B：逐个安装核心包
```bash
pip install yfinance pandas numpy matplotlib streamlit plotly ta schedule pillow requests python-dotenv
```

### 方案C：如果网络有问题，使用离线包
联系项目维护者获取离线安装包。

## 第二步：测试系统

运行测试脚本验证所有模块：
```bash
python test.py
```

如果出现速率限制错误，请等待几分钟后重试，或使用以下方法：
1. 使用VPN访问国际网络
2. 修改 `config.py` 中的 `START_DATE` 为更早的日期（如 "2023-01-01"）
3. 使用缓存数据（如果已存在）

## 第三步：启动Web应用

```bash
streamlit run app.py
```

浏览器将自动打开 `http://localhost:8501`。

首次运行需要下载历史数据（约1-2分钟）。

## 第四步：每日自动更新

### Windows（任务计划程序）
1. 编辑 `run_scheduler.bat`
2. 使用任务计划程序设置每日上午9点运行

### Linux/Mac（cron）
```bash
# 每日上午9点运行
0 9 * * * cd /项目路径 && python scheduler.py --once >> /var/log/signal_light.log
```

### 手动运行
```bash
python scheduler.py --once
```

## 常见问题解决

### 1. 速率限制错误（YFRateLimitError）
- 等待15-30分钟后重试
- 使用VPN更换IP地址
- 降低数据获取频率

### 2. Streamlit无法安装
- 检查Python版本：`python --version`
- 升级pip：`python -m pip install --upgrade pip`
- 使用管理员权限运行

### 3. 缺少字体错误
- Windows：安装Arial字体
- Linux：`sudo apt-get install fonts-liberation`
- Mac：系统已包含

### 4. 数据为空
- 检查网络连接
- 确认股票代码正确（SPY, QQQ）
- 修改 `config.py` 中的时间范围

## 自定义配置

编辑 `config.py` 文件调整：
- 股票代码
- 技术指标参数
- 信号阈值
- 图片样式

## 信号逻辑说明

系统基于4个技术指标：
1. 移动平均线交叉（50日 vs 200日）
2. RSI（14日，超买>70/超卖<30）
3. MACD金叉死叉
4. 布林带位置

综合得分：
- 🟢 绿色（看涨）：得分 > 0.3
- 🟡 黄色（中性）：-0.3 ≤ 得分 ≤ 0.3
- 🔴 红色（看跌）：得分 < -0.3

## 社交媒体图片

生成的小红书图片保存在 `xiaohongshu_images/` 目录：
1. 信号灯主图
2. 详细分析图
3. SPY vs QQQ对比图

图片格式：1080×1920 竖版

## 技术支持

如需帮助：
1. 检查日志文件：`signal_light_scheduler.log`
2. 运行诊断：`python test.py`
3. 查看最新数据：检查 `data/` 目录中的CSV文件

---

**免责声明**：本工具提供的信息仅供参考，不构成投资建议。投资有风险，入市需谨慎。