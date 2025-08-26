"""
专武干部管理系统 - 修复版主入口
适用于快速开发和单机部署
"""
import os
import sys
from pathlib import Path
from datetime import datetime

import streamlit as st
from streamlit_option_menu import option_menu

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.database_new import init_database
from app.pages.dashboard import DashboardPage
from app.pages.settings import SettingsPage

# 条件导入统计页面
try:
    from app.pages.statistics import StatisticsPage
    STATISTICS_AVAILABLE = True
except ImportError as e:
    STATISTICS_AVAILABLE = False
    print(f"⚠️ 统计页面导入失败: {str(e)}")

from app.pages.militia_management import MilitiaManagementPage
from app.pages.officer_management_new import OfficerManagementPage
from app.pages.training_statistics import TrainingStatisticsPage
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service


def setup_app():
    """应用初始化设置"""
    st.set_page_config(
        page_title="专武干部管理系统",
        page_icon="🎖️",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def main():
    """主函数"""
    try:
        # 初始化数据库
        init_database()
        
        # 设置应用
        setup_app()
        
        # 标题
        st.title("🎖️ 专武干部管理系统")
        st.markdown("---")
        
        # 创建菜单
        selected = option_menu(
            None,
            options=["📊 仪表板", "👥 专武干部", "🎖️ 基干民兵", "🎯 训练统计", "📈 数据统计", "⚙️ 系统设置"],
            icons=["house", "person", "people", "target", "graph-up", "gear"],
            menu_icon="cast",
            default_index=0,
            orientation="horizontal",
            styles={
                "container": {"padding": "0!important", "background-color": "#fafafa"},
                "icon": {"color": "orange", "font-size": "16px"},
                "nav-link": {"font-size": "16px", "text-align": "center", "margin": "0px", "--hover-color": "#eee"},
                "nav-link-selected": {"background-color": "#02ab21"},
            }
        )
        
        # 根据选择渲染对应页面
        if selected == "📊 仪表板":
            dashboard_page = DashboardPage()
            dashboard_page.render()
        elif selected == "👥 专武干部":
            officer_page = OfficerManagementPage()
            officer_page.render()
        elif selected == "🎖️ 基干民兵":
            militia_page = MilitiaManagementPage()
            militia_page.render()
        elif selected == "🎯 训练统计":
            training_page = TrainingStatisticsPage()
            training_page.render()
        elif selected == "📈 数据统计":
            if STATISTICS_AVAILABLE:
                statistics_page = StatisticsPage()
                statistics_page.render()
            else:
                st.error("⚠️ 数据统计功能不可用：缺少必要的依赖包（pandas）")
                st.info("💡 请联系管理员解决依赖包问题，或使用其他功能模块")
                st.markdown("### 可用的功能：")
                st.success("✅ 仪表板 - 系统概览")
                st.success("✅ 专武干部管理 - 人员管理")
                st.success("✅ 基干民兵管理 - 民兵管理")
                st.success("✅ 训练统计 - 训练记录管理")
                st.success("✅ 系统设置 - 配置管理")
        elif selected == "⚙️ 系统设置":
            setting_page = SettingsPage()
            setting_page.render()
            
    except Exception as e:
        st.error(f"应用启动失败: {str(e)}")
        st.info("请检查系统配置或联系管理员")


if __name__ == "__main__":
    main()
