@echo off
chcp 65001 >nul
echo ========================================
echo    SSH远程连接配置工具
echo ========================================
echo.
echo 正在启动程序...
python "%~dp0ssh_config_tool.py"
pause
