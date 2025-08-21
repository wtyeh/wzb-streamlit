"""
专武干部管理系统 - 简化版主入口
适用于快速开发和单机部署
"""
import os
import sys
from pathlib import Path

import streamlit as st

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.database_new import init_database
from app.pages.militia_management import MilitiaManagementPage
from app.pages.officer_management_new import OfficerManagementPage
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


def init_app():
    """初始化应用程序"""
    # 创建必要的目录
    directories = ["data", "uploads", "uploads/officers"]
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(exist_ok=True)
    
    # 初始化数据库
    init_database()


def show_system_info():
    """显示系统信息"""
    with st.sidebar:
        st.header("📋 系统信息")
        
        # 获取统计数据
        officer_stats = officer_service.get_statistics()
        militia_stats = militia_service.get_statistics()
        
        st.metric("专武干部总数", officer_stats['total_officers'])
        st.metric("基干民兵总数", militia_stats['total_militias'])
        
        # 按职务统计
        if officer_stats['position_stats']:
            st.subheader("专武干部职务分布")
            for pos, count in officer_stats['position_stats'].items():
                st.write(f"• {pos}: {count}人")
        
        # 按部职别统计
        if militia_stats['position_stats']:
            st.subheader("基干民兵部职别分布")
            for pos, count in militia_stats['position_stats'].items():
                st.write(f"• {pos}: {count}人")
        
        st.divider()
        st.caption("💡 提示：双击表格行可编辑信息")


def main():
    """主程序入口"""
    setup_app()
    init_app()
    
    # 页面标题
    st.title("🎖️ 专武干部管理系统")
    st.caption("基层武装工作信息化管理平台")
    
    # 侧边栏
    show_system_info()
    
    # 主要功能选项卡
    tab1, tab2, tab3, tab4 = st.tabs(["👥 干部管理", "🎖️ 民兵管理", "📊 数据统计", "⚙️ 系统设置"])
    
    with tab1:
        officer_page = OfficerManagementPage()
        officer_page.render()
    
    with tab2:
        militia_page = MilitiaManagementPage()
        militia_page.render()
    
    with tab3:
        st.header("📊 数据统计")
        
        # 获取统计数据
        officer_stats = officer_service.get_statistics()
        militia_stats = militia_service.get_statistics()
        
        # 总体统计
        st.subheader("总体统计")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("专武干部总数", officer_stats['total_officers'])
        
        with col2:
            st.metric("基干民兵总数", militia_stats['total_militias'])
        
        with col3:
            total_people = officer_stats['total_officers'] + militia_stats['total_militias']
            st.metric("总人数", total_people)
        
        with col4:
            total_photos = officer_stats['has_photo_count'] + militia_stats['has_photo_count']
            st.metric("有照片人数", total_photos)
        
        # 专武干部统计
        if officer_stats['total_officers'] > 0:
            st.subheader("专武干部统计")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                教导员数 = officer_stats['position_stats'].get("武装部教导员", 0)
                st.metric("教导员", 教导员数)
            
            with col2:
                部长数 = officer_stats['position_stats'].get("武装部部长", 0)
                st.metric("部长", 部长数)
            
            with col3:
                干事数 = officer_stats['position_stats'].get("武装部干事", 0)
                st.metric("干事", 干事数)
            
            with col4:
                其他数 = officer_stats['total_officers'] - 教导员数 - 部长数 - 干事数
                st.metric("其他", 其他数)
        
        # 基干民兵统计
        if militia_stats['total_militias'] > 0:
            st.subheader("基干民兵统计")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                连长数 = militia_stats['position_stats'].get("连长", 0) + militia_stats['position_stats'].get("副连长", 0)
                st.metric("连级干部", 连长数)
            
            with col2:
                排长数 = militia_stats['position_stats'].get("排长", 0) + militia_stats['position_stats'].get("副排长", 0)
                st.metric("排级干部", 排长数)
            
            with col3:
                班长数 = militia_stats['position_stats'].get("班长", 0) + militia_stats['position_stats'].get("副班长", 0)
                st.metric("班级干部", 班长数)
            
            with col4:
                战士数 = militia_stats['position_stats'].get("战士", 0)
                st.metric("战士", 战士数)
        
        # 年龄统计
        st.subheader("年龄分布")
        col1, col2 = st.columns(2)
        
        with col1:
            if officer_stats['age_stats']:
                st.write("**专武干部年龄分布：**")
                for age in sorted(officer_stats['age_stats'].keys()):
                    st.write(f"- {age}岁: {officer_stats['age_stats'][age]}人")
            else:
                st.info("暂无专武干部年龄数据")
        
        with col2:
            if militia_stats['age_stats']:
                st.write("**基干民兵年龄分布：**")
                for age in sorted(militia_stats['age_stats'].keys()):
                    st.write(f"- {age}岁: {militia_stats['age_stats'][age]}人")
            else:
                st.info("暂无基干民兵年龄数据")
    
    with tab4:
        st.header("⚙️ 系统设置")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("数据管理")
            
            if st.button("📤 导出数据"):
                # 导出功能
                import csv
                import io
                from datetime import datetime

                officers = officer_service.get_all_officers()
                militias = militia_service.get_all_militias()
                
                if officers or militias:
                    # 创建CSV内容
                    output = io.StringIO()
                    writer = csv.writer(output)
                    
                    # 写入专武干部数据
                    if officers:
                        writer.writerow(["=== 专武干部数据 ==="])
                        writer.writerow([
                            "ID", "姓名", "出生年月", "职务", "联系方式", 
                            "任职时间", "服役经历", "培训情况", "资格认证情况"
                        ])
                        
                        for officer in officers:
                            writer.writerow([
                                officer.id,
                                officer.name,
                                officer.birth_date.strftime('%Y-%m-%d') if officer.birth_date else "",
                                officer.position or "",
                                officer.contact or "",
                                officer.start_date.strftime('%Y-%m-%d') if officer.start_date else "",
                                officer.service_experience or "",
                                officer.training or "",
                                officer.qualification or ""
                            ])
                        writer.writerow([])  # 空行分隔
                    
                    # 写入基干民兵数据
                    if militias:
                        writer.writerow(["=== 基干民兵数据 ==="])
                        writer.writerow([
                            "ID", "姓名", "出生年月", "身份证号", "部职别", "所在单位",
                            "联系方式", "家庭住址", "入伍时间", "服役年限", "专业特长"
                        ])
                        
                        for militia in militias:
                            writer.writerow([
                                militia.id,
                                militia.name,
                                militia.birth_date.strftime('%Y-%m-%d') if militia.birth_date else "",
                                militia.id_number or "",
                                militia.position or "",
                                militia.unit or "",
                                militia.contact or "",
                                militia.address or "",
                                militia.enlist_date.strftime('%Y-%m-%d') if militia.enlist_date else "",
                                militia.service_years or "",
                                militia.specialty or ""
                            ])
                    
                    csv_content = output.getvalue()
                    output.close()
                    
                    # 提供下载
                    st.download_button(
                        label="💾 下载CSV文件",
                        data=csv_content.encode('utf-8-sig'),
                        file_name=f"武装部人员数据_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("暂无数据可导出")
        
        with col2:
            st.subheader("系统信息")
            st.info(f"""
            **系统版本**: 1.0.0  
            **数据库**: SQLite  
            **框架**: Streamlit  
            **部署方式**: 单机版
            """)
        
        st.divider()
        st.subheader("关于系统")
        st.write("""
        本系统是基于Streamlit开发的专武干部管理系统，主要用于：
        
        • **人员管理**: 专武干部基本信息录入、编辑、删除
        • **照片管理**: 支持干部照片上传和显示
        • **数据统计**: 提供基本的统计分析功能
        • **数据导出**: 支持数据导出为CSV格式
        
        **技术特点**:
        - 🚀 **快速部署**: 单文件EXE，无需安装环境
        - 💾 **数据安全**: 本地SQLite数据库存储
        - 🎨 **界面友好**: 现代化Web界面
        - 📱 **响应式设计**: 支持不同屏幕尺寸
        """)


if __name__ == "__main__":
    init_database()
    main()
