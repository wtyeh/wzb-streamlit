.PHONY: help setup test lint format build clean run

CONDA = conda
VENV = .venv
PYTHON = python
PIP = pip
STREAMLIT = streamlit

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
    $(STREAMLIT) run app.py
