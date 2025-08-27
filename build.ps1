# 构建脚本 (Windows PowerShell)

# 设置错误时停止
$ErrorActionPreference = "Stop"

Write-Host "=== WZB Streamlit App ===" -ForegroundColor Green

# 检查Python版本
Write-Host "Check Python Version..." -ForegroundColor Yellow
python --version

# # 创建虚拟环境
# Write-Host "Create virtual environment..." -ForegroundColor Yellow
# if (Test-Path ".build_env") {
#     Remove-Item -Recurse -Force ".build_env"
# }
# conda create --prefix ".\build_env" python=3.8.10

# # 激活虚拟环境
# Write-Host "Activate virtual environment..." -ForegroundColor Yellow
# conda activate ".\build_env\" 

# # 安装依赖
# Write-Host "安装生产依赖..." -ForegroundColor Yellow
# pip install -r requirements.txt

# Write-Host "安装开发依赖..." -ForegroundColor Yellow
# pip install -r dev-requirements.txt

# # 代码质量检查
# Write-Host "执行代码质量检查..." -ForegroundColor Yellow

# Write-Host "运行 flake8..." -ForegroundColor Blue
# flake8 src/ --max-line-length=88 --extend-ignore=E203, W503

# Write-Host "运行 black 检查..." -ForegroundColor Blue
# black --check src/

# Write-Host "运行 isort 检查..." -ForegroundColor Blue
# isort --check-only src/

# # 运行测试
# Write-Host "运行单元测试..." -ForegroundColor Yellow
# pytest tests/ -v --cov=src --cov-report=html --cov-report=term

# # 构建可执行文件
# Write-Host "构建可执行文件..." -ForegroundColor Yellow
# if (Test-Path "dist") {
#     Remove-Item -Recurse -Force "dist"
# }
# if (Test-Path "build") {
#     Remove-Item -Recurse -Force "build"
# }

# pyinstaller pyinstaller.spec

# # 复制配置文件到dist目录
# Write-Host "复制配置文件..." -ForegroundColor Yellow
# if (!(Test-Path "dist/config.ini")) {
#     Copy-Item "config.ini" "dist/" -ErrorAction SilentlyContinue
# }

# Write-Host "构建完成！" -ForegroundColor Green
# Write-Host "可执行文件位置: dist/wzb-streamlit-app.exe" -ForegroundColor Cyan
conda create -n wzb-streamlit --no-default-packages python=3.8.10 -y
conda activate wzb-streamlit
pip install -r requirements.txt -y
pip install -r dev-requirements.txt -y
conda run --live-stream --name wzb-streamlit streamlit run


conda create  --no-default-packages --prefix ".\build_env"  python=3.12.10 -y 
conda activate ".\build_env\" 
conda install -c conda-forge conda-pack --no-update-deps --freeze-installed -y
conda install python=3.12.10 -y
python -m pip uninstall pip -y
python -m ensurepip
conda install --file requirements.txt -y
conda install --file dev-requirements.txt -y
conda pack -p .\build_env\ -o myapp.tar.gz


#.\Scripts\activate.bat        # 激活环境（临时）
#.\Scripts\conda-unpack.exe 

#.\Scripts\activate.bat
#steamlit run app.py