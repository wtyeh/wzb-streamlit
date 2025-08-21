@echo off
echo ===================================
echo    专武干部管理系统 - EXE 打包工具
echo ===================================
echo.

REM 检查是否安装了 PyInstaller
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)

echo 开始打包...
echo.

REM 清理之前的构建文件
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "专武干部管理系统.exe" del "专武干部管理系统.exe"

REM 执行打包
pyinstaller main.spec

REM 检查打包结果
if exist "dist\专武干部管理系统.exe" (
    echo.
    echo ===================================
    echo       打包成功！
    echo ===================================
    echo.
    echo 可执行文件位置: dist\专武干部管理系统.exe
    echo.
    echo 现在可以将以下文件夹复制到目标机器：
    echo - dist\专武干部管理系统.exe
    echo - data\ (如果存在数据文件)
    echo - uploads\ (如果存在上传文件)
    echo.
    
    REM 移动到根目录
    move "dist\专武干部管理系统.exe" "专武干部管理系统.exe"
    echo 可执行文件已移动到项目根目录
) else (
    echo.
    echo ===================================
    echo       打包失败！
    echo ===================================
    echo 请检查错误信息并重试
)

echo.
pause
