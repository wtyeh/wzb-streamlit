# WZB Streamlit App

A Domain-Driven Design (DDD) based Streamlit application using SQLite database, supporting PyInstaller single-file packaging deployment.

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Windows 10/11

### Setup Development Environment

1. **Clone and navigate to the project**:
   ```bash
   cd d:\wangtao\workspace\projects\chj\wzb\wzb-steamlit
   ```

2. **Install dependencies**:
   ```bash
   # Install production dependencies
   python -m pip install -r requirements.txt
   
   # Install development dependencies
   python -m pip install -r dev-requirements.txt
   ```

3. **Run the application**:
   ```bash
   # Using Python
   python -m streamlit run app.py
   
   # Or using VS Code task
   # Press Ctrl+Shift+P and search for "Tasks: Run Task" -> "Run Streamlit App"
   ```

4. **Access the application**:
   Open your browser and navigate to: http://localhost:8501

### VS Code Tasks Available

- **Install Dependencies**: Install production dependencies
- **Install Dev Dependencies**: Install development dependencies  
- **Run Streamlit App**: Start the Streamlit application
- **Run Tests**: Execute all tests
- **Run Tests with Coverage**: Execute tests with coverage report
- **Format Code (Black)**: Format code using Black
- **Sort Imports (isort)**: Organize imports
- **Lint Code (flake8)**: Check code quality
- **Type Check (mypy)**: Static type checking

### Environment Configuration

Copy `.env.example` to `.env` and configure your settings:
```bash
cp .env.example .env
```

## 🏗️ Architecture Design

```mermaid
graph TB
    UI[Streamlit Interface Layer] --> APP[Application Layer]
    APP --> DOMAIN[Domain Layer]
    APP --> INFRA[Infrastructure Layer]
    
    subgraph "Interface Layer"
        UI --> STREAMLIT[Streamlit Pages]
    end
    
    subgraph "Application Layer"
        APP --> APPSERVICE[Application Services]
        APP --> DTO[DTOs]
    end
    
    subgraph "Domain Layer"
        DOMAIN --> ENTITY[Entities]
        DOMAIN --> REPO[Repository Interfaces]
        DOMAIN --> DOMAINSERVICE[Domain Services]
    end
    
    subgraph "Infrastructure Layer"
        INFRA --> DATABASE[SQLite Database]
        INFRA --> CONFIG[Configuration]
        INFRA --> DI[Dependency Injection]
        INFRA --> UTILS[Utilities]
    end
    
    INFRA --> DOMAIN
```

## 📁 项目结构

```
wzb-steamlit/
├── src/                        # 源代码
│   ├── domain/                 # 领域层
│   │   ├── entities/          # 实体
│   │   ├── repositories/      # 仓储接口
│   │   └── services/          # 领域服务
│   ├── application/           # 应用层
│   │   ├── services/          # 应用服务
│   │   └── dtos/              # 数据传输对象
│   ├── infrastructure/        # 基础设施层
│   │   ├── database/          # 数据库实现
│   │   ├── config/            # 配置管理
│   │   ├── di/                # 依赖注入
│   │   └── utils/             # 工具类
│   └── interface/             # 接口层
│       └── streamlit/         # Streamlit界面
├── tests/                     # 测试文件
├── data/                      # 数据目录
├── storage/                   # 存储目录
├── dist/                      # 构建输出
├── config.ini                # 配置文件
├── requirements.txt           # 生产依赖
├── dev-requirements.txt       # 开发依赖
├── pyinstaller.spec          # PyInstaller配置
├── build.ps1                 # Windows构建脚本
├── Makefile                  # 构建命令
└── README.md                 # 文档
```

## 🚀 快速开始

### 环境要求

- Python 3.8+ （兼容Windows 7）
- Windows 7/10/11
- PowerShell 5.1+

### 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd wzb-steamlit

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install -r dev-requirements.txt
```

### 运行应用

#### 开发模式

```bash
# 直接运行
python run.py

# 或使用Makefile
make run
```

#### 生产模式

```bash
# 构建可执行文件
make build

# 运行可执行文件
.\dist\wzb-streamlit-app.exe
```

## 🔧 开发指南

### 代码质量检查

```bash
# 运行所有检查
make lint

# 格式化代码
make format

# 运行测试
make test
```

### 项目特性

#### 1. 领域驱动设计 (DDD)

- **领域层**: 包含业务实体、值对象、领域服务和仓储接口
- **应用层**: 包含应用服务、命令处理器和DTO
- **基础设施层**: 包含数据库实现、配置管理、依赖注入
- **接口层**: 包含Streamlit UI和其他外部接口

#### 2. 依赖注入

使用轻量级依赖注入容器管理服务生命周期：

```python
from src.infrastructure.di.container import container
from src.application.services.user_service import UserApplicationService

# 获取服务实例
user_service = container.get(UserApplicationService)
```

#### 3. 配置管理

外部化配置，支持PyInstaller打包：

```python
from src.infrastructure.config.config_manager import config_manager

# 获取配置值
port = config_manager.getint('STREAMLIT', 'port', 8501)
```

#### 4. 路径适配

兼容PyInstaller单文件部署：

```python
from src.infrastructure.utils.path_utils import get_database_path

# 自动适配开发/打包环境的路径
db_path = get_database_path()
```

### 数据库设计

#### 用户表 (users)

| 字段       | 类型    | 说明             |
| ---------- | ------- | ---------------- |
| id         | TEXT    | 主键，UUID       |
| name       | TEXT    | 用户姓名         |
| email      | TEXT    | 用户邮箱（唯一） |
| is_active  | BOOLEAN | 是否激活         |
| created_at | TEXT    | 创建时间         |
| updated_at | TEXT    | 更新时间         |

## 📦 构建部署

### 本地构建

```bash
# Windows PowerShell
.\build.ps1

# 或使用Makefile
make build
```

### CI/CD 构建

项目包含GitHub Actions配置，支持：

- 多Python版本测试 (3.8, 3.9, 3.10, 3.11)
- 代码质量检查
- 自动构建可执行文件
- 发布Release

### 部署结构

构建后的部署包结构：

```
dist/
├── wzb-streamlit-app.exe      # 主程序
├── config.ini                # 配置文件
└── data/                      # 数据目录（运行时创建）
    └── app.db                 # SQLite数据库
```

## 🔒 数据库加密

项目支持SQLCipher加密数据库（可选）：

```python
# 安装加密依赖
pip install pysqlcipher3

# 在连接字符串中使用密码
db_path = "file:encrypted.db?password=your_password"
```

## 🧪 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 生成覆盖率报告
pytest --cov=src --cov-report=html

# 运行特定测试
pytest tests/domain/test_user_entity.py
```

### 测试覆盖率

项目包含三层测试：

1. **领域层测试**: 实体、值对象、领域服务
2. **应用层测试**: 应用服务、命令处理器
3. **基础设施层测试**: 数据库、配置、工具类

## 📝 开发规范

### 代码风格

- 使用 Black 格式化代码
- 使用 isort 排序导入
- 使用 flake8 进行代码检查
- 遵循 PEP 8 规范

### 提交规范

```
feat: 新功能
fix: 修复bug
docs: 文档更新
style: 代码格式调整
refactor: 重构
test: 测试相关
chore: 构建/工具链相关
```

## 🐛 故障排除

### 常见问题

1. **Windows 7 兼容性**
   - 确保使用Python 3.8+
   - 使用兼容的依赖版本

2. **PyInstaller打包问题**
   - 检查 `pyinstaller.spec` 配置
   - 确保所有依赖都在 `hiddenimports` 中

3. **数据库路径问题**
   - 使用 `path_utils` 获取正确路径
   - 确保数据目录有写权限

### 日志调试

```python
import logging

# 启用调试日志
logging.basicConfig(level=logging.DEBUG)
```

## 📄 许可证

[MIT License](LICENSE)

## 🤝 贡献

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📧 联系方式

- 项目主页: [GitHub Repository](https://github.com/your-username/wzb-steamlit)
- 问题反馈: [Issues](https://github.com/your-username/wzb-steamlit/issues)

---

**注意**: 本项目遵循领域驱动设计原则，代码结构清晰，易于维护和扩展。适用于中小型企业应用开发。
