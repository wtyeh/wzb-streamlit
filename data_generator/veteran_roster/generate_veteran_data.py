"""
生成退伍军人花名册测试数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import init_database
from data_generator.veteran_roster.veteran_roster_generator import (
    veteran_roster_generator,
)


def main():
    """主函数"""
    print("🚀 初始化数据库...")
    init_database()

    print("📝 开始生成退伍军人花名册测试数据...")
    count = veteran_roster_generator.generate_batch_data(30)

    print(f"✅ 数据生成完成！共生成 {count} 条退伍军人记录")


if __name__ == "__main__":
    main()
