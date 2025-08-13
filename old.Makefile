.PHONY: help setup test lint format build clean run

help:
    @echo "可用命令:"
    @echo "  setup    - 设置开发环境"
    @echo "  test     - 运行测试"
    @echo "  lint     - 代码质量检查"
    @echo "  format   - 格式化代码"
    @echo "  build    - 构建可执行文件"
    @echo "  clean    - 清理构建文件"
    @echo "  run      - 运行应用程序"

VENV = venv
PYTHON = $(VENV)/Scripts/python
PIP = $(VENV)/Scripts/pip

setup:
    python -m venv $(VENV)
    $(PIP) install -r requirements.txt
    $(PIP) install -r dev-requirements.txt

test:
    $(PYTHON) -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint:
    $(PYTHON) -m flake8 src/ --max-line-length=88 --extend-ignore=E203,W503
    $(PYTHON) -m black --check src/
    $(PYTHON) -m isort --check-only src/

format:
    $(PYTHON) -m black src/
    $(PYTHON) -m isort src/

build:
    powershell -ExecutionPolicy Bypass -File build.ps1

clean:
    @if exist "dist" rmdir /s /q "dist"
    @if exist "build" rmdir /s /q "build"
    @if exist "*.spec" del "*.spec"
    @if exist "__pycache__" rmdir /s /q "__pycache__"
    @for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
    @for /r . %%f in (*.pyc) do @del "%%f"

run:
    $(PYTHON) run.py
