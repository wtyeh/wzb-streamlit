PY=python -m py_compile
.PHONY:
    help
    setup
    test
    lint
    format
    build
    clean
    run

help:
    @echo "可用命令:"
    @echo "  setup    - 设置开发环境"
    @echo "  test     - 运行测试"
    @echo "  lint     - 代码质量检查"
    @echo "  format   - 格式化代码"
    @echo "  build    - 构建可执行文件"
    @echo "  clean    - 清理构建文件"
    @echo "  run      - 运行应用程序"

setup:
    python -m venv venv
    ./venv/Scripts/pip install -r requirements.txt
    ./venv/Scripts/pip install -r dev-requirements.txt

test:
    ./venv/Scripts/python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint:
    ./venv/Scripts/flake8 src/ --max-line-length=88 --extend-ignore=E203,W503
    ./venv/Scripts/black --check src/
    ./venv/Scripts/isort --check-only src/

format:
    ./venv/Scripts/black src/
    ./venv/Scripts/isort src/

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
    python run.py
