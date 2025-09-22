"""
专武干部管理系统 - 简化版主入口
适用于快速开发和单机部署
"""

import os
import sys
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 尝试导入统计页面，如果失败则跳过
try:
    from app.pages.statistics import StatisticsPage

    STATISTICS_AVAILABLE = True
except ImportError as e:
    STATISTICS_AVAILABLE = False
    print(f"⚠️ 统计页面导入失败: {str(e)}")

from app.database import init_database
from app.pages.annual_training_roster import AnnualTrainingRosterPage
from app.pages.college_graduate_roster import CollegeGraduateRosterPage
from app.pages.dashboard import DashboardPage
from app.pages.enlistment_roster import enlistment_roster_page
from app.pages.grassroots_armed_work_record import (
    show_grassroots_armed_work_record_page,
)
from app.pages.important_matter_record import show_important_matter_record
from app.pages.militia_equipment_inventory import MilitiaEquipmentInventoryPage
from app.pages.militia_equipment_register import militia_equipment_register_page
from app.pages.militia_important_matter import MilitiaImportantMatterPage
from app.pages.militia_management import MilitiaManagementPage
from app.pages.militia_officer_roster import MilitiaOfficerRosterPage
from app.pages.militia_outing_register import MilitiaOutingRegisterPage
from app.pages.militia_political_education_record import (
    MilitiaPoliticalEducationRecordPage,
)
from app.pages.officer_management import OfficerManagementPage
from app.pages.ordinary_militia_roster import OrdinaryMilitiaRosterPage
from app.pages.settings import SettingsPage
from app.pages.training_statistics import TrainingStatisticsPage
from app.pages.veteran_roster import veteran_roster_page
from app.pages.war_readiness_supply_inventory import war_readiness_supply_inventory_page
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service
from app.utils.chinese_ui import apply_chinese_styling
from app.pages.armed_forces_record import show_armed_forces_record
from app.pages.armed_meeting_record import show_armed_meeting_record



def setup_app():
    """应用初始化设置"""
    st.set_page_config(
        page_title="专武干部管理系统",
        page_icon="🎖️",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={"Get Help": None, "Report a bug": None, "About": None},
    )

    # 应用中文界面样式
    apply_chinese_styling()


def init_app():
    """初始化应用程序"""
    # 创建必要的目录
    directories = ["data", "uploads", "uploads/officers"]
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(exist_ok=True)

    # 初始化数据库
    init_database()


def show_system_info(selected):
    """显示系统信息"""
    with st.sidebar:
        st.header("📋 系统信息")

        # 获取统计数据
        officer_stats = officer_service.get_statistics()
        militia_stats = militia_service.get_statistics()

        st.metric("专武干部总数", officer_stats["total_officers"])
        st.metric("基干民兵总数", militia_stats["total_militias"])

        # 按职务统计
        if officer_stats["position_stats"]:
            st.subheader("专武干部职务分布")
            for pos, count in officer_stats["position_stats"].items():
                st.write(f"• {pos}: {count}人")

        # 按部职别统计
        if militia_stats["position_stats"]:
            st.subheader("基干民兵部职别分布")
            for pos, count in militia_stats["position_stats"].items():
                st.write(f"• {pos}: {count}人")

        st.divider()

        # 记录并检测页面切换，用于按需重置特定页面的临时状态
        if "last_selected_page" not in st.session_state:
            st.session_state.last_selected_page = selected
        # 若是从其它页面切换进入“战备物资库一览表”，在进入时重置其报表显示状态
        entering_war_page = (
            selected == "战备物资库一览表" and st.session_state.last_selected_page != "战备物资库一览表"
        )
        if entering_war_page:
            try:
                st.session_state.report_generated = False
                st.session_state.current_report_data = []
            except Exception:
                pass
        st.caption("💡 提示：双击表格行可编辑信息")


def render_dashboard_page():
    """渲染仪表板页面"""
    st.header("📊 系统仪表板")

    # 获取统计数据
    officer_stats = officer_service.get_statistics()
    militia_stats = militia_service.get_statistics()

    # 关键指标卡片
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="👥 专武干部",
            value=officer_stats["total_officers"],
            help="当前系统中的专武干部总数",
        )

    with col2:
        st.metric(
            label="🎖️ 基干民兵",
            value=militia_stats["total_militias"],
            help="当前系统中的基干民兵总数",
        )

    with col3:
        total_people = officer_stats["total_officers"] + militia_stats["total_militias"]
        st.metric(
            label="👨‍👩‍👧‍👦 总计", value=total_people, help="专武干部和基干民兵总人数"
        )

    with col4:
        total_photos = officer_stats.get("has_photo_count", 0) + militia_stats.get(
            "has_photo_count", 0
        )
        st.metric(label="📷 有照片", value=total_photos, help="已上传照片的人员数量")

    st.markdown("---")

    # 快速操作
    st.subheader("🚀 快速操作")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("➕ 添加专武干部", use_container_width=True):
            st.info("请切换到专武干部管理页面进行添加")

    with col2:
        if st.button("➕ 添加基干民兵", use_container_width=True):
            st.info("请切换到基干民兵管理页面进行添加")

    with col3:
        if st.button("📊 查看统计", use_container_width=True):
            st.info("请切换到数据统计页面查看详细信息")

    with col4:
        if st.button("📤 导出数据", use_container_width=True):
            st.info("请切换到系统设置页面进行数据导出")


def render_statistics_page():
    """渲染数据统计页面"""
    st.header("📊 数据统计")

    # 获取统计数据
    officer_stats = officer_service.get_statistics()
    militia_stats = militia_service.get_statistics()

    # 总体统计
    st.subheader("📈 总体统计")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("专武干部总数", officer_stats["total_officers"])

    with col2:
        st.metric("基干民兵总数", militia_stats["total_militias"])

    with col3:
        total_people = officer_stats["total_officers"] + militia_stats["total_militias"]
        st.metric("总人数", total_people)

    with col4:
        total_photos = officer_stats.get("has_photo_count", 0) + militia_stats.get(
            "has_photo_count", 0
        )
        st.metric("有照片人数", total_photos)

    # 专武干部统计
    if officer_stats["total_officers"] > 0:
        st.subheader("👥 专武干部统计")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            教导员数 = officer_stats["position_stats"].get("武装部教导员", 0)
            st.metric("教导员", 教导员数)

        with col2:
            部长数 = officer_stats["position_stats"].get("武装部部长", 0)
            st.metric("部长", 部长数)

        with col3:
            干事数 = officer_stats["position_stats"].get("武装部干事", 0)
            st.metric("干事", 干事数)

        with col4:
            其他数 = officer_stats["total_officers"] - 教导员数 - 部长数 - 干事数
            st.metric("其他", 其他数)

    # 基干民兵统计
    if militia_stats["total_militias"] > 0:
        st.subheader("🎖️ 基干民兵统计")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            连长数 = militia_stats["position_stats"].get("连长", 0) + militia_stats[
                "position_stats"
            ].get("副连长", 0)
            st.metric("连级干部", 连长数)

        with col2:
            排长数 = militia_stats["position_stats"].get("排长", 0) + militia_stats[
                "position_stats"
            ].get("副排长", 0)
            st.metric("排级干部", 排长数)

        with col3:
            班长数 = militia_stats["position_stats"].get("班长", 0) + militia_stats[
                "position_stats"
            ].get("副班长", 0)
            st.metric("班级干部", 班长数)

        with col4:
            战士数 = militia_stats["position_stats"].get("战士", 0)
            st.metric("战士", 战士数)

    # 年龄统计
    st.subheader("📅 年龄分布")
    col1, col2 = st.columns(2)

    with col1:
        if officer_stats.get("age_stats"):
            st.write("**专武干部年龄分布：**")
            for age in sorted(officer_stats["age_stats"].keys()):
                st.write(f"- {age}岁: {officer_stats['age_stats'][age]}人")
        else:
            st.info("暂无专武干部年龄数据")

    with col2:
        if militia_stats.get("age_stats"):
            st.write("**基干民兵年龄分布：**")
            for age in sorted(militia_stats["age_stats"].keys()):
                st.write(f"- {age}岁: {militia_stats['age_stats'][age]}人")
        else:
            st.info("暂无基干民兵年龄数据")


def render_settings_page():
    """渲染系统设置页面"""
    st.header("⚙️ 系统设置")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📤 数据管理")

        if st.button("导出数据", use_container_width=True):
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
                    writer.writerow(
                        [
                            "ID",
                            "姓名",
                            "出生年月",
                            "职务",
                            "联系方式",
                            "任职时间",
                            "服役经历",
                            "培训情况",
                            "资格认证情况",
                        ]
                    )

                    for officer in officers:
                        writer.writerow(
                            [
                                officer.id,
                                officer.name,
                                (
                                    officer.birth_date.strftime("%Y-%m-%d")
                                    if officer.birth_date
                                    else ""
                                ),
                                officer.position or "",
                                officer.contact or "",
                                (
                                    officer.start_date.strftime("%Y-%m-%d")
                                    if officer.start_date
                                    else ""
                                ),
                                officer.service_experience or "",
                                officer.training or "",
                                officer.qualification or "",
                            ]
                        )
                    writer.writerow([])  # 空行分隔

                # 写入基干民兵数据
                if militias:
                    writer.writerow(["=== 基干民兵数据 ==="])
                    writer.writerow(
                        [
                            "ID",
                            "姓名",
                            "出生年月",
                            "身份证号",
                            "部职别",
                            "所在单位",
                            "联系方式",
                            "家庭住址",
                            "入伍时间",
                            "服役年限",
                            "专业特长",
                        ]
                    )

                    for militia in militias:
                        writer.writerow(
                            [
                                militia.id,
                                militia.name,
                                (
                                    militia.birth_date.strftime("%Y-%m-%d")
                                    if militia.birth_date
                                    else ""
                                ),
                                militia.id_number or "",
                                militia.position or "",
                                militia.unit or "",
                                militia.contact or "",
                                militia.address or "",
                                (
                                    militia.enlist_date.strftime("%Y-%m-%d")
                                    if militia.enlist_date
                                    else ""
                                ),
                                militia.service_years or "",
                                militia.specialty or "",
                            ]
                        )

                csv_content = output.getvalue()
                output.close()

                # 提供下载
                st.download_button(
                    label="💾 下载CSV文件",
                    data=csv_content.encode("utf-8-sig"),
                    file_name=f"武装部人员数据_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                )
            else:
                st.warning("暂无数据可导出")

    with col2:
        st.subheader("ℹ️ 系统信息")
        st.info(
            f"""
        **系统版本**: 1.0.0  
        **数据库**: SQLite  
        **框架**: Streamlit  
        **部署方式**: 单机版
        """
        )

    st.divider()
    st.subheader("📖 关于系统")
    st.write(
        """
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
    """
    )


def main():
    """主程序入口"""
    setup_app()
    init_app()

    # 页面标题
    st.title("🎖️ 基层武装工作信息化管理平台")
    # st.caption("")

    # 使用 st.expander 对 option_menu 进行分组归类
    with st.sidebar:
        st.header("📋 系统导航")

        menu_groups = [
            {
                "label": "基础信息管理",
                "options": [
                    "仪表板",
                    "专武干部",
                    "基干民兵花名册",
                    "民兵干部花名册",
                    "普通民兵花名册",
                    "年度参训民兵花名册",
                    "应征入伍人员花名册",
                    "退伍军人花名册",
                    "兵员潜力摸排花名册",
                ],
                "icons": [
                    "bar-chart-fill",
                    "people-fill",
                    "award-fill",
                    "clipboard-check",
                    "person-fill",
                    "journal-bookmark",
                    "person-plus-fill",
                    "shield-check",
                    "mortarboard-fill",
                ],
            },
            {
                "label": "民兵与武装工作",
                "options": [
                    "民兵外出登记本",
                    "民兵政治教育记录本",
                    "民兵要事登记本",
                    "武装要事记录本",
                    "武装会议记录本",
                    "重要事项登记",
                    "基层武装工作要事志",
                ],
                "icons": [
                    "airplane",
                    "book-fill",
                    "journal-check",
                    "shield-fill",
                    "chat-dots-fill",
                    "calendar-check-fill",
                    "journal-bookmark-fill",
                ],
            },
            {
                "label": "装备与统计",
                "options": [
                    "民兵装备器材出入库登记本",
                    "民兵装备器材登记簿",
                    "战备物资库一览表",
                    "训练统计",
                    "数据统计",
                ],
                "icons": [
                    "journal-text",
                    "box-seam",
                    "archive-fill",
                    "clipboard-data",
                    "graph-up",
                ],
            },
            {
                "label": "系统设置",
                "options": ["系统设置"],
                "icons": ["gear-fill"],
            },
        ]

        # 只允许所有分组菜单高亮和选中一个
        # 1. 从 session_state 获取当前选中项；首次进入不默认选中任何页面
        selected = st.session_state.get("main_selected_menu")

        # 2. 渲染所有分组菜单：选中组使用高亮样式；非选中组使用中性样式（不显示选中高亮）
        active_styles = {
            "container": {"padding": "0!important", "background-color": "#fafafa"},
            "icon": {"color": "#667eea", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "0px",
                "--hover-color": "#eee",
                "color": "#333",
            },
            "nav-link-selected": {"background-color": "#667eea", "color": "#fff"},
        }

        # 非选中分组使用与选中分组一致的样式，仅取消“选中态”的高亮
        neutral_styles = {
            "container": {"padding": "0!important", "background-color": "#fafafa"},
            "icon": {"color": "#667eea", "font-size": "18px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "left",
                "margin": "0px",
                "--hover-color": "#eee",
                "color": "#333",
            },
            # 让选中态与普通态一致，从视觉上取消高亮
            "nav-link-selected": {"background-color": "#fafafa", "color": "#333"},
        }

        # 记录每个分组上次的选择，用于非当前分组的默认显示；仅在实际变更时更新全局
        if "nav_selection" not in st.session_state:
            st.session_state["nav_selection"] = {}

        changed_selected = None

        for group in menu_groups:
            with st.expander(group["label"], expanded=True):
                label = group["label"]
                options = group["options"]
                prev_val = st.session_state["nav_selection"].get(label, options[0])

                is_current_group = selected in options
                show_val = selected if is_current_group else prev_val
                default_index = options.index(show_val) if show_val in options else 0

                cur_val = option_menu(
                    menu_title=None,
                    options=options,
                    icons=group["icons"],
                    menu_icon="cast",
                    default_index=default_index,
                    orientation="vertical",
                    styles=active_styles if is_current_group else neutral_styles,
                    key=f"nav_menu_{label}",
                )

                # 记录该分组本次的值
                st.session_state["nav_selection"][label] = cur_val

                # 若与上次不同，视为用户在该分组点击了菜单
                if cur_val != prev_val:
                    changed_selected = cur_val

        if changed_selected and changed_selected != selected:
            selected = changed_selected
            st.session_state["main_selected_menu"] = selected
            # 立即刷新，让高亮在本次点击后立刻生效
            st.rerun()

        st.divider()
        show_system_info(selected)

    # 根据选择显示不同页面内容
    if selected == "仪表板":
        dashboard_page = DashboardPage()
        dashboard_page.render()
    elif selected == "专武干部":
        officer_page = OfficerManagementPage()
        officer_page.render()
    elif selected == "基干民兵花名册":
        militia_page = MilitiaManagementPage()
        militia_page.render()
    elif selected == "民兵干部花名册":
        militia_officer_roster_page = MilitiaOfficerRosterPage()
        militia_officer_roster_page.render()
    elif selected == "普通民兵花名册":
        officer_page = OrdinaryMilitiaRosterPage()
        officer_page.render()
    elif selected == "年度参训民兵花名册":
        annual_training_roster_page = AnnualTrainingRosterPage()
        annual_training_roster_page.render()
    elif selected == "应征入伍人员花名册":
        enlistment_roster_page.render()
    elif selected == "退伍军人花名册":
        veteran_roster_page.render()
    elif selected == "兵员潜力摸排花名册":
        college_graduate_roster_page = CollegeGraduateRosterPage()
        college_graduate_roster_page.render()
    elif selected == "民兵外出登记本":
        militia_outing_register_page = MilitiaOutingRegisterPage()
        militia_outing_register_page.render()
    elif selected == "民兵政治教育记录本":
        militia_political_education_record_page = MilitiaPoliticalEducationRecordPage()
        militia_political_education_record_page.render()
    elif selected == "民兵要事登记本":
        militia_important_matter_page = MilitiaImportantMatterPage()
        militia_important_matter_page.render()
    elif selected == "武装要事记录本":
        show_armed_forces_record()
    elif selected == "武装会议记录本":
        show_armed_meeting_record()
    elif selected == "重要事项登记":
        show_important_matter_record()
    elif selected == "基层武装工作要事志":
        show_grassroots_armed_work_record_page()
    elif selected == "民兵装备器材出入库登记本":
        militia_equipment_register_page.render()
    elif selected == "民兵装备器材登记簿":
        militia_equipment_inventory = MilitiaEquipmentInventoryPage()
        militia_equipment_inventory.render()
    elif selected == "战备物资库一览表":
        war_readiness_supply_inventory_page.render()
    elif selected == "训练统计":
        training_page = TrainingStatisticsPage()
        training_page.render()
    elif selected == "数据统计":
        statistics_page = StatisticsPage()
        statistics_page.render()
    elif selected == "系统设置":
        setting_page = SettingsPage()
        setting_page.render()
    else:
        # 初始状态未选择任何菜单时的中性提示页
        st.header("欢迎 👋")
        st.info("请从左侧导航中选择要访问的页面。")

    # 更新上一次选中的页面名称（用于下次判断是否发生了页面切换）
    st.session_state.last_selected_page = selected


if __name__ == "__main__":
    main()
