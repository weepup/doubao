@echo off
cd /d "%~dp0"
echo 美股信号灯工具 - 自动化调度器
echo 开始时间: %date% %time%
python scheduler.py
echo 结束时间: %date% %time%
pause