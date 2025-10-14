"""
专武干部管理系统 - 简化版主入口
适用于快速开发和单机部署
"""

import base64
import importlib
import os
import sys
from pathlib import Path

import streamlit as st
from app.pages.test import TestPage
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
from app.pages.armed_forces_record import show_armed_forces_record
from app.pages.armed_meeting_record import show_armed_meeting_record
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
from app.pages.militia_training_record import MilitiaTrainingRecordPage
from app.pages.officer_management import OfficerManagementPage
from app.pages.ordinary_militia_roster import OrdinaryMilitiaRosterPage
from app.pages.settings import SettingsPage
from app.pages.veteran_roster import veteran_roster_page
from app.pages.war_readiness_supply_inventory import war_readiness_supply_inventory_page
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service
from app.utils.chinese_ui import apply_chinese_styling


def get_image_as_base64(path: str) -> str:
    """将图片文件转换为Base64编码的字符串"""
    try:
        with open(path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        # 如果文件未找到，可以返回一个空字符串或默认的Base64图像
        print(f"Warning: Image file not found at {path}")
        return ""
    except Exception as e:
        print(f"Error encoding image {path}: {e}")
        return ""


def get_disable_sidebar_html() -> str:
    """
    返回一段 HTML/CSS/JS 字符串，用于注入到页面以尝试禁用侧边栏的折叠功能。

    说明：
    - 使用 CSS 隐藏常见的折叠/切换按钮选择器，覆盖显示样式。
    - 周期性（短轮询）重置 localStorage 中可能控制侧边栏折叠的键（如 'st_sidebar_hidden'），
      从而减少其它脚本或浏览器行为将其折叠的可能性。
    - 由于 Streamlit 在不同版本和部署下 DOM 结构可能不同，这段代码尝试覆盖常见情形。
    - 这只是在客户端层面做“强制可见”的尝试，某些环境可能由于 CSP 或 Streamlit 版本限制导致注入失败。
    """
    return """
    <style>
    /* 强制 sidebar 始终显示 */
    [data-testid="stSidebar"]{ display: block !important; transform: none !important; }
    /* 隐藏可能的内置折叠/切换按钮（不同版本的 Streamlit 使用不同的属性） */
    button[aria-label*="Toggle"], button[aria-label*="toggle"],
    button[aria-label*="sidebar"], button[title*="Toggle"], button[title*="侧边栏"]{
        display: none !important; visibility: hidden !important; pointer-events: none !important;
    }
    /* 还可以隐藏任何常见的折叠图标容器 */
    .stSidebar [role="button"]{ display: none !important; }
    </style>
    <script>
    (function(){
        try{
            // 不断重置本地存储中用于控制侧边栏折叠的键，防止页面或自定义脚本把它设为 '1'
            if(window.localStorage){
                window.localStorage.setItem('st_sidebar_hidden','0');
                setInterval(function(){
                    try{ if(window.localStorage.getItem('st_sidebar_hidden') === '1') window.localStorage.setItem('st_sidebar_hidden','0'); }catch(e){}
                }, 250);
            }

            // 如果侧边栏被隐藏（某些情况下会设置为 display:none），尝试恢复其显示样式
            function ensureSidebarVisible(){
                var sidebar = document.querySelector('[data-testid="stSidebar"]') || document.querySelector('div[role="complementary"]') || document.querySelector('aside');
                if(sidebar){
                    try{ sidebar.style.display = ''; sidebar.style.transform = 'none'; }catch(e){}
                }
            }
            // 以短轮询方式确保侧边栏保持可见
            setInterval(ensureSidebarVisible, 300);
        }catch(e){/* 忽略 */}
    })();
    </script>

    """


def render_page_by_name(page_name: str):
    """根据页面名称渲染对应的页面内容（用于 tabs 内）。"""
    # 总览
    if page_name in ("仪表板", "系统仪表板"):
        dashboard_page = DashboardPage()
        dashboard_page.render()
        return

    if page_name in ("训练统计",):
        try:
            mod = importlib.import_module("app.pages.training_statistics")
            TrainingStatisticsPage = getattr(mod, "TrainingStatisticsPage", None)
            if TrainingStatisticsPage is None:
                raise ImportError("TrainingStatisticsPage not found in module")
            training_page = TrainingStatisticsPage()
            training_page.render()
        except Exception:
            st.warning("训练统计页面不可用：相关模块未成功导入或渲染失败。")
        return

    if page_name in ("数据统计", "数据统计分析"):
        if STATISTICS_AVAILABLE:
            try:
                statistics_page = StatisticsPage()
                statistics_page.render()
            except Exception:
                st.warning("统计页面不可用：模块渲染失败。")
        else:
            st.warning("统计页面不可用：相关模块未成功导入。")
        return

    # 基本情况 & 花名册等
    if page_name in ("专武干部", "专武干部情况"):
        officer_page = OfficerManagementPage()
        officer_page.render()
        return

    if page_name in ("基干民兵花名册",):
        militia_page = MilitiaManagementPage()
        militia_page.render()
        return

    if page_name in ("民兵干部花名册",):
        militia_officer_roster_page = MilitiaOfficerRosterPage()
        militia_officer_roster_page.render()
        return

    if page_name in ("普通民兵花名册",):
        ordinary_page = OrdinaryMilitiaRosterPage()
        ordinary_page.render()
        return

    if page_name in ("年度参训民兵花名册",):
        annual_training_roster_page = AnnualTrainingRosterPage()
        annual_training_roster_page.render()
        return

    if page_name in ("应征入伍人员花名册",):
        enlistment_roster_page.render()
        return

    if page_name in ("退伍军人花名册",):
        veteran_roster_page.render()
        return

    if page_name in ("辖区适龄大学毕业生兵员潜力摸排花名册", "兵员潜力摸排花名册"):
        college_graduate_roster_page = CollegeGraduateRosterPage()
        college_graduate_roster_page.render()
        return

    if page_name in ("民兵外出登记本",):
        militia_outing_register_page = MilitiaOutingRegisterPage()
        militia_outing_register_page.render()
        return

    if page_name in ("民兵政治教育记录本",):
        militia_political_education_record_page = MilitiaPoliticalEducationRecordPage()
        militia_political_education_record_page.render()
        return

    if page_name in ("民兵要事登记本",):
        militia_important_matter_page = MilitiaImportantMatterPage()
        militia_important_matter_page.render()
        return

    if page_name in ("基础数据管理",):
        try:
            from app.pages.base_data_management import BaseDataManagementPage

            page = BaseDataManagementPage()
            page.render()
        except Exception as e:
            # Show detailed exception to help debugging
            st.error(
                "无法加载基础数据管理页面：请检查模块导入或代码错误。错误信息如下："
            )
            st.exception(e)
        return

    if page_name in ("测试页面",):
        test_page = TestPage()
        test_page.render()
        return

    if page_name in ("武装要事记录本",):
        show_armed_forces_record()
        return

    if page_name in ("武装会议记录本",):
        show_armed_meeting_record()
        return

    if page_name in ("基层武装工作要事志",):
        show_grassroots_armed_work_record_page()
        return

    if page_name in ("重要事项登记",):
        # 重要事项登记页面
        show_important_matter_record()
        return

    if page_name in ("民兵装备器材出入库登记本",):
        militia_equipment_register_page.render()
        return

    if page_name in ("民兵装备器材登记簿",):
        militia_equipment_inventory = MilitiaEquipmentInventoryPage()
        militia_equipment_inventory.render()
        return

    if page_name in ("物资器材一览表",):
        war_readiness_supply_inventory_page.render()
        return

    if page_name in ("民兵军事训练统计表",):
        militia_training_record_page = MilitiaTrainingRecordPage()
        militia_training_record_page.render()
        return

    if page_name in ("基干民兵队伍情况", "普通民兵队伍情况"):
        st.info("该页面正在建设中，敬请期待。")
        return

    if page_name in ("系统设置",):
        setting_page = SettingsPage()
        setting_page.render()
        return

    # 未匹配到的情况
    st.warning(f"未实现的页面：{page_name}")


def setup_app():
    """应用初始化设置"""
    # 尝试使用项目内的 logo 作为页面图标（优先使用文件，找不到则使用 emoji）
    try:
        logo_path = project_root / "app" / "images" / "logo.png"
        if logo_path.exists():
            page_icon = str(logo_path)
        else:
            page_icon = "🎖️"
    except Exception:
        page_icon = "🎖️"

    st.set_page_config(
        page_title="专武干部管理系统",
        page_icon=page_icon,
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


def show_system_info(selected_category: str):
    """显示系统信息（侧边栏），并在切换到特定分类时执行必要的状态重置。"""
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

        # 记录并检测分类切换：当切换进入“装备器材管理”分类时，重置“物资器材一览表”的报表显示状态
        if "last_selected_category" not in st.session_state:
            st.session_state.last_selected_category = selected_category

        entering_equipment_category = (
            selected_category == "装备器材管理"
            and st.session_state.last_selected_category != "装备器材管理"
        )
        if entering_equipment_category:
            try:
                st.session_state.report_generated = False
                st.session_state.current_report_data = []
            except Exception:
                pass

        # 更新上一次选中的分类
        st.session_state.last_selected_category = selected_category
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
    # st.title("🎖️ 基层武装工作信息化管理平台")
    logo_path = project_root / "app" / "images" / "logo.png"
    logo_base64 = get_image_as_base64(str(logo_path))

    st.markdown(
        f"""
        <div style="display: flex; align-items: center; justify-content: flex-start;">
            <img src="data:image/png;base64,{logo_base64}" width="40" style="margin-right: 10px; border-radius: 4px;">
            <h1 style="margin: 0; font-size: 28px; font-weight: 700;">基层武装工作信息化管理平台</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
    # st.caption("")

    # 使用 streamlit-option-menu 创建侧边导航栏
    with st.sidebar:
        st.header("📋 系统导航")

        # 目录分组与页面映射（按需归类）
        nav_structure = {
            # "总览": {
            #     "icon": "grid-fill",
            #     "pages": [
            #         ("系统仪表板", "bar-chart-fill"),
            #         ("训练统计", "clipboard-data"),
            #         ("数据统计分析", "graph-up"),
            #     ],
            # },
            "基本情况": {
                "icon": "people-fill",
                "pages": [
                    ("测试页面", "person-badge"),
                    ("专武干部情况", "people-fill"),
                    # ("基干民兵队伍情况", "award-fill"),  # placeholder
                    # ("普通民兵队伍情况", "person-fill"),  # placeholder
                ],
            },
            "日常登统计": {
                "icon": "journal-text",
                "pages": [
                    ("民兵军事训练统计表", "clipboard-data"),
                    ("基干民兵花名册", "award-fill"),
                    ("民兵干部花名册", "clipboard-check"),
                    ("普通民兵花名册", "person-fill"),
                    ("年度参训民兵花名册", "journal-bookmark"),
                    ("民兵外出登记本", "airplane"),
                    ("民兵政治教育记录本", "book-fill"),
                    ("民兵要事登记本", "journal-check"),
                ],
            },
            "兵役征集": {
                "icon": "person-plus-fill",
                "pages": [
                    ("辖区适龄大学毕业生兵员潜力摸排花名册", "mortarboard-fill"),
                    ("应征入伍人员花名册", "person-plus-fill"),
                    ("退伍军人花名册", "shield-check"),
                ],
            },
            "装备器材管理": {
                "icon": "box-seam",
                "pages": [
                    ("物资器材一览表", "archive-fill"),
                    ("民兵装备器材登记簿", "box-seam"),
                    ("民兵装备器材出入库登记本", "journal-text"),
                ],
            },
            "武装工作": {
                "icon": "shield-fill",
                "pages": [
                    ("武装要事记录本", "shield-fill"),
                    ("武装会议记录本", "chat-dots-fill"),
                    ("基层武装工作要事志", "journal-bookmark-fill"),
                    ("重要事项登记", "calendar-check-fill"),
                ],
            },
            # 保留系统设置
            "系统": {
                "icon": "gear-fill",
                "pages": [
                    # ("系统设置", "gear-fill"),
                    ("基础数据管理", "person-badge"),
                ],
            },
        }

        # 样式：区分类别与页面菜单
        category_menu_styles = {
            "container": {
                "padding": "6px 8px",
                "background-color": "#fff",  # 白色
                "border-radius": "8px",
                "box-shadow": "0 2px 8px rgba(0,0,0,0.04)",
            },
            "icon": {"color": "#2563eb", "font-size": "18px"},  # 蓝色
            "nav-link": {
                "font-size": "15px",
                "font-weight": "700",
                "text-align": "left",
                "margin": "2px 0",
                "--hover-color": "#e0e7ef",  # hover浅蓝
                "color": "#222",  # 深色文字
                "padding": "8px 10px",
                "border-radius": "6px",
                "letter-spacing": "0.3px",
            },
            "nav-link-selected": {
                "background-color": "#2563eb",  # 蓝色
                "color": "#fff",  # 选中白字
            },
        }

        # 一级：类别选择
        categories = list(nav_structure.keys())
        category_icons = [nav_structure[c]["icon"] for c in categories]
        selected_category = option_menu(
            None,
            categories,
            icons=category_icons,
            menu_icon="cast",
            default_index=0,
            orientation="vertical",
            styles=category_menu_styles,
            key="nav_category",
        )

        # 显示当前分类（子页面将在右侧以 tabs 的形式呈现）
        st.caption(f"当前分类：{selected_category}")

        st.divider()

        # 禁用侧边栏折叠功能：通过注入 CSS/JS 强制侧边栏始终可见并隐藏折叠控件。
        # 这样可以屏蔽内置的收起/展开按钮以及自定义的浮动切换按钮，防止侧边栏被折叠。
        disable_sidebar_html = """
        <style>
        /* 强制 sidebar 始终显示 */
        [data-testid="stSidebar"]{ display: block !important; transform: none !important; }
        /* 隐藏可能的内置折叠/切换按钮（不同版本的 Streamlit 使用不同的属性） */
        button[aria-label*="Toggle"], button[aria-label*="toggle"],
        button[aria-label*="sidebar"], button[title*="Toggle"], button[title*="侧边栏"]{
            display: none !important; visibility: hidden !important; pointer-events: none !important;
        }
        /* 还可以隐藏任何常见的折叠图标容器 */
        .stSidebar [role="button"]{ display: none !important; }
        </style>
        <script>
        (function(){
            try{
                // 不断重置本地存储中用于控制侧边栏折叠的键，防止页面或自定义脚本把它设为 '1'
                if(window.localStorage){
                    window.localStorage.setItem('st_sidebar_hidden','0');
                    setInterval(function(){
                        try{ if(window.localStorage.getItem('st_sidebar_hidden') === '1') window.localStorage.setItem('st_sidebar_hidden','0'); }catch(e){}
                    }, 250);
                }

                // 如果侧边栏被隐藏（某些情况下会设置为 display:none），尝试恢复其显示样式
                function ensureSidebarVisible(){
                    var sidebar = document.querySelector('[data-testid="stSidebar"]') || document.querySelector('div[role="complementary"]') || document.querySelector('aside');
                    if(sidebar){
                        try{ sidebar.style.display = ''; sidebar.style.transform = 'none'; }catch(e){}
                    }
                }
                // 以短轮询方式确保侧边栏保持可见
                setInterval(ensureSidebarVisible, 300);
            }catch(e){/* 忽略 */}
        })();
        </script>

        """

        try:
            st.markdown(get_disable_sidebar_html(), unsafe_allow_html=True)
        except Exception:
            # 某些环境可能限制 unsafe html 注入，忽略错误
            pass

    # 右侧内容区域：根据当前分类，以 tabs 展示该分类下的所有子页面
    pages = nav_structure[selected_category]["pages"]
    page_names = [p[0] for p in pages]

    # 创建 tabs
    tabs = st.tabs(page_names)

    # 在各自的 tab 中渲染对应页面
    for tab, page_name in zip(tabs, page_names):
        with tab:
            render_page_by_name(page_name)


if __name__ == "__main__":
    main()
