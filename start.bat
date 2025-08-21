@echo off
echo 正在启动专武干部管理系统...
echo.

REM 激活虚拟环境（如果存在）
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

REM 启动应用
python main.py

pause
