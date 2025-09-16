"""
退伍军人花名册页面 - 严格参考ordinary_militia_roster.py样式
"""

import os
import re
from datetime import date, datetime
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.veteran_roster import VeteranRoster
from ..services.veteran_roster_service import veteran_roster_service
from ..utils.chinese_quill_editor import ChineseQuillEditor


class VeteranRosterPage:
    """退伍军人花名册页面类"""

    def __init__(self):
        self.roster_service = veteran_roster_service
        # 初始化session state
        if "selected_veteran_rosters" not in st.session_state:
            st.session_state.selected_veteran_rosters = []

    def _clean_html_for_display(self, html_content: str, max_length: int = 50) -> str:
        """清理HTML内容用于表格显示"""
        if not html_content:
            return ""

        # 移除HTML标签
        clean_text = re.sub(r"<[^>]+>", "", html_content)
        # 移除多余的空白字符
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        # 如果内容太长，截断并添加省略号
        if len(clean_text) > max_length:
            return clean_text[:max_length] + "..."
        return clean_text

    def render(self):
        """渲染页面"""

        try:
            # 先获取所有数据
            all_rosters = self.roster_service.get_all_rosters()

            # 根据筛选条件生成标题
            county = st.session_state.get("veteran_roster_county_filter", "")
            town = st.session_state.get("veteran_roster_town_filter", "")
            village = st.session_state.get("veteran_roster_village_filter", "")

            title = self.roster_service.get_roster_title(county, town, village)
            st.header(f"🎖️ {title}")

            # 添加填写说明
            with st.expander("填写说明", expanded=False):
                st.markdown(
                    """
                **各栏目填写要求：**
                
                * **"民族"栏**填写"汉族""回族"等。
                * **"政治面貌"栏**填写"党员""团员""群众"。
                * **"文化程度"栏**填写"大学""高中""初中"等。
                * **"户籍地"栏**填写户口所在地详细地址。
                * **"家庭住址"栏**填写"XX市XX县（区）XX乡镇（街道）XX村（社区）XX号（小区名称）X栋X单元X-X"。
                * **"军兵种"栏**填写"陆军""海军""空军""火箭军""战略支援部队""武警部队"等。
                * **"军衔"栏**填写退役时的军衔，如"上等兵""下士""中士""上士"等。
                """
                )

            # 数据表格
            if all_rosters:
                # 应用筛选条件
                filtered_rosters = self._apply_filters(all_rosters)
                self._render_rosters_table(filtered_rosters, len(all_rosters))
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _apply_filters(self, rosters: List[VeteranRoster]) -> List[VeteranRoster]:
        """应用筛选条件"""
        # 获取重置计数器，用于强制重新创建组件
        reset_counter = st.session_state.get("filter_reset_counter", 0)

        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 3, 1.5])

            with col1:
                # 县（区）筛选
                available_counties = [""] + self.roster_service.get_counties()
                selected_county = st.selectbox(
                    "县（区）",
                    options=available_counties,
                    key=f"veteran_roster_county_filter_{reset_counter}",
                )

            with col2:
                # 镇（街道）筛选
                if selected_county:
                    available_towns = [""] + self.roster_service.get_towns(
                        selected_county
                    )
                else:
                    available_towns = [""] + self.roster_service.get_towns()

                selected_town = st.selectbox(
                    "镇（街道）",
                    options=available_towns,
                    key=f"veteran_roster_town_filter_{reset_counter}",
                )

            with col3:
                # 村（社区）筛选
                if selected_county and selected_town:
                    available_villages = [""] + self.roster_service.get_villages(
                        selected_county, selected_town
                    )
                elif selected_county:
                    available_villages = [""] + self.roster_service.get_villages(
                        selected_county
                    )
                else:
                    available_villages = [""] + self.roster_service.get_villages()

                selected_village = st.selectbox(
                    "村（社区）",
                    options=available_villages,
                    key=f"veteran_roster_village_filter_{reset_counter}",
                )

            with col4:
                # 军兵种筛选
                available_branches = [""] + self.roster_service.get_military_branches()
                selected_branch = st.selectbox(
                    "军兵种",
                    options=available_branches,
                    key=f"veteran_roster_branch_filter_{reset_counter}",
                )

            with col5:
                # 重置按钮
                if st.button("🔄 清空筛选", help="清空所有筛选条件"):
                    # 增加重置计数器，强制重新创建所有筛选组件
                    st.session_state.filter_reset_counter = reset_counter + 1
                    st.session_state.selected_veteran_rosters = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

        # 应用筛选逻辑
        filtered_rosters = rosters.copy()

        # 地区筛选
        if selected_county and selected_county.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.county == selected_county.strip()
            ]

        if selected_town and selected_town.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.town == selected_town.strip()
            ]

        if selected_village and selected_village.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.village == selected_village.strip()
            ]

        # 军兵种筛选
        if selected_branch and selected_branch.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.military_branch == selected_branch.strip()
            ]

        # 显示筛选结果统计
        total_count = len(rosters)
        filtered_count = len(filtered_rosters)

        if filtered_count < total_count:
            st.info(f"📊 筛选结果：显示 {filtered_count} 条记录（共 {total_count} 条）")

        return filtered_rosters

    def _render_empty_state(self):
        """渲染无数据状态"""
        # 仍在顶部显示操作按钮区域，但没有数据时
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button("➕ 新增", type="primary"):
                self._show_add_roster_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        with col5:
            if st.button("🔄 重置"):
                # 增加重置计数器，强制重新创建所有筛选组件
                current_reset_counter = st.session_state.get("filter_reset_counter", 0)
                st.session_state.filter_reset_counter = current_reset_counter + 1
                st.session_state.selected_veteran_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总数量", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_rosters_table(
        self, rosters: List[VeteranRoster], total_count: int = None
    ):
        """渲染花名册表格"""
        if not rosters:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            self._render_pandas_table(rosters)
        else:
            self._render_simple_table(rosters)

        st.markdown("---")

        # 构建操作按钮区域 - 6列统一风格
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])
        with col1:
            if st.button("➕ 新增", type="primary"):
                self._show_add_roster_dialog()

        # 检查是否有选中项
        selected_count = len(st.session_state.selected_veteran_rosters)

        with col2:
            if st.button("👁️ 查看", disabled=selected_count != 1):
                if selected_count == 1:
                    self._show_view_roster_dialog(
                        st.session_state.selected_veteran_rosters[0]
                    )

        with col3:
            if st.button("✏️ 编辑", disabled=selected_count != 1):
                if selected_count == 1:
                    self._show_edit_roster_dialog(
                        st.session_state.selected_veteran_rosters[0]
                    )

        with col4:
            if st.button("🗑️ 删除", disabled=selected_count == 0):
                if selected_count > 0:
                    self._show_delete_confirmation()

        with col5:
            if st.button("🔄 重置"):
                # 增加重置计数器，强制重新创建所有筛选组件
                current_reset_counter = st.session_state.get("filter_reset_counter", 0)
                st.session_state.filter_reset_counter = current_reset_counter + 1
                st.session_state.selected_veteran_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                st.metric("总数量", len(rosters))
            with col6_2:
                st.metric("已选中", selected_count)

    def _render_pandas_table(self, rosters: List[VeteranRoster]):
        """使用pandas渲染表格"""
        # 构建表格数据
        table_data = []
        for idx, roster in enumerate(rosters):
            # 序号、姓名、别名、民族、身份证号、政治面貌、文化程度、户籍地、家庭住址、联系人、联系电话、工作单位、入伍年月、入伍地、军兵种、退役部队、专业类别、专业名称、军衔、退伍年月、是否服预备役情况
            enlistment_str = ""
            if roster.enlistment_date:
                enlistment_str = roster.enlistment_date.strftime("%Y年%m月")

            discharge_str = ""
            if roster.discharge_date:
                discharge_str = roster.discharge_date.strftime("%Y年%m月")

            table_data.append(
                {
                    "选择": False,
                    "序号": roster.serial_number or (idx + 1),
                    "姓名": roster.name or "",
                    "别名": roster.alias or "",
                    "民族": roster.ethnicity or "",
                    "身份证号": roster.id_number or "",
                    "政治面貌": roster.political_status or "",
                    "文化程度": roster.education_level or "",
                    "户籍地": roster.household_registration or "",
                    "家庭住址": roster.home_address or "",
                    "联系人": roster.contact_person or "",
                    "联系电话": roster.contact_phone or "",
                    "工作单位": roster.work_unit or "",
                    "入伍年月": enlistment_str,
                    "入伍地": roster.enlistment_location or "",
                    "军兵种": roster.military_branch or "",
                    "退役部队": roster.discharge_unit or "",
                    "专业类别": roster.professional_category or "",
                    "专业名称": roster.professional_name or "",
                    "军衔": roster.military_rank or "",
                    "退伍年月": discharge_str,
                    "是否服预备役情况": roster.reserve_service_status or "",
                    "ID": roster.id,  # 隐藏列，用于选择操作
                }
            )

        df = pd.DataFrame(table_data)

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            disabled=[
                "序号",
                "姓名",
                "别名",
                "民族",
                "身份证号",
                "政治面貌",
                "文化程度",
                "户籍地",
                "家庭住址",
                "联系人",
                "联系电话",
                "工作单位",
                "入伍年月",
                "入伍地",
                "军兵种",
                "退役部队",
                "专业类别",
                "专业名称",
                "军衔",
                "退伍年月",
                "是否服预备役情况",
                "ID",
            ],
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择要操作的记录",
                    default=False,
                ),
                "序号": st.column_config.NumberColumn("序号", width="small"),
                "姓名": st.column_config.TextColumn("姓名", width="medium"),
                "别名": st.column_config.TextColumn("别名", width="medium"),
                "民族": st.column_config.TextColumn("民族", width="small"),
                "身份证号": st.column_config.TextColumn("身份证号", width="large"),
                "政治面貌": st.column_config.TextColumn("政治面貌", width="medium"),
                "文化程度": st.column_config.TextColumn("文化程度", width="medium"),
                "户籍地": st.column_config.TextColumn("户籍地", width="large"),
                "家庭住址": st.column_config.TextColumn("家庭住址", width="large"),
                "联系人": st.column_config.TextColumn("联系人", width="medium"),
                "联系电话": st.column_config.TextColumn("联系电话", width="medium"),
                "工作单位": st.column_config.TextColumn("工作单位", width="large"),
                "入伍年月": st.column_config.TextColumn("入伍年月", width="medium"),
                "入伍地": st.column_config.TextColumn("入伍地", width="medium"),
                "军兵种": st.column_config.TextColumn("军兵种", width="medium"),
                "退役部队": st.column_config.TextColumn("退役部队", width="large"),
                "专业类别": st.column_config.TextColumn("专业类别", width="medium"),
                "专业名称": st.column_config.TextColumn("专业名称", width="medium"),
                "军衔": st.column_config.TextColumn("军衔", width="small"),
                "退伍年月": st.column_config.TextColumn("退伍年月", width="medium"),
                "是否服预备役情况": st.column_config.TextColumn(
                    "是否服预备役情况", width="large"
                ),
                "ID": None,  # 隐藏ID列
            },
            key=f"veteran_roster_table_{st.session_state.get('table_reset_counter', 0)}",
        )

        # 处理选中状态变化
        if edited_df is not None:
            # 获取选中的记录ID
            selected_ids = []
            for idx, row in edited_df.iterrows():
                if row["选择"]:
                    selected_ids.append(row["ID"])

            # 更新session state中的选中记录
            st.session_state.selected_veteran_rosters = selected_ids

        # 显示选择状态
        if st.session_state.selected_veteran_rosters:
            selected_count = len(st.session_state.selected_veteran_rosters)
            selected_names = []
            for roster_id in st.session_state.selected_veteran_rosters:
                roster = next((r for r in rosters if r.id == roster_id), None)
                if roster:
                    selected_names.append(f"{roster.name}-{roster.village}")
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}")

    def _render_simple_table(self, rosters: List[VeteranRoster]):
        """简单表格渲染（无pandas）"""
        st.write("注意：当前环境未安装pandas，使用简单表格显示")

        for idx, roster in enumerate(rosters):
            enlistment_str = ""
            if roster.enlistment_date:
                enlistment_str = roster.enlistment_date.strftime("%Y年%m月")

            discharge_str = ""
            if roster.discharge_date:
                discharge_str = roster.discharge_date.strftime("%Y年%m月")

            with st.expander(
                f"{roster.serial_number or idx+1}. {roster.name} - {roster.military_branch or '未知军兵种'}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**别名**: {roster.alias or '无'}")
                    st.write(f"**民族**: {roster.ethnicity or '未填写'}")
                    st.write(f"**身份证号**: {roster.id_number or '未填写'}")
                    st.write(f"**政治面貌**: {roster.political_status or '未填写'}")
                    st.write(f"**文化程度**: {roster.education_level or '未填写'}")
                    st.write(f"**户籍地**: {roster.household_registration or '未填写'}")
                    st.write(f"**家庭住址**: {roster.home_address or '未填写'}")
                    st.write(f"**联系人**: {roster.contact_person or '未填写'}")
                    st.write(f"**联系电话**: {roster.contact_phone or '未填写'}")
                    st.write(f"**工作单位**: {roster.work_unit or '未填写'}")
                with col2:
                    st.write(f"**入伍年月**: {enlistment_str or '未填写'}")
                    st.write(f"**入伍地**: {roster.enlistment_location or '未填写'}")
                    st.write(f"**军兵种**: {roster.military_branch or '未填写'}")
                    st.write(f"**退役部队**: {roster.discharge_unit or '未填写'}")
                    st.write(
                        f"**专业类别**: {roster.professional_category or '未填写'}"
                    )
                    st.write(f"**专业名称**: {roster.professional_name or '未填写'}")
                    st.write(f"**军衔**: {roster.military_rank or '未填写'}")
                    st.write(f"**退伍年月**: {discharge_str or '未填写'}")
                    st.write(
                        f"**是否服预备役情况**: {roster.reserve_service_status or '未填写'}"
                    )

                # 操作按钮
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                with col_btn1:
                    if st.button(f"查看_{roster.id}", key=f"view_{roster.id}"):
                        self._show_view_roster_dialog(roster.id)
                with col_btn2:
                    if st.button(f"编辑_{roster.id}", key=f"edit_{roster.id}"):
                        self._show_edit_roster_dialog(roster.id)
                with col_btn3:
                    if st.button(f"删除_{roster.id}", key=f"delete_{roster.id}"):
                        self._show_single_delete_confirmation(roster.id)

    @st.dialog("新增退伍军人", width="large")
    def _show_add_roster_dialog(self):
        """显示新增花名册对话框"""
        try:
            # 初始化dialog状态
            if "add_dialog_open" not in st.session_state:
                st.session_state.add_dialog_open = True

            # 应用中文富文本编辑器样式
            ChineseQuillEditor.apply_chinese_styles()

            with st.form("add_veteran_roster_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input("姓名 *", placeholder="请输入姓名")
                    name_error_placeholder = st.empty()

                    alias = st.text_input("别名", placeholder="请输入别名")

                    ethnicity = st.selectbox(
                        "民族",
                        [
                            "",
                            "汉族",
                            "蒙古族",
                            "回族",
                            "藏族",
                            "维吾尔族",
                            "苗族",
                            "彝族",
                            "壮族",
                            "布依族",
                            "朝鲜族",
                            "满族",
                            "侗族",
                            "瑶族",
                            "白族",
                            "土家族",
                            "哈尼族",
                            "哈萨克族",
                            "傣族",
                        ],
                    )

                    id_number = st.text_input(
                        "身份证号 *", placeholder="请输入18位身份证号"
                    )
                    id_number_error_placeholder = st.empty()

                with col2:
                    political_status = st.selectbox(
                        "政治面貌",
                        [
                            "",
                            "中共党员",
                            "中共预备党员",
                            "共青团员",
                            "民革党员",
                            "民盟盟员",
                            "民建会员",
                            "民进会员",
                            "农工党党员",
                            "致公党党员",
                            "九三学社社员",
                            "台盟盟员",
                            "群众",
                        ],
                    )

                    education_level = st.selectbox(
                        "文化程度",
                        [
                            "",
                            "小学",
                            "初中",
                            "高中",
                            "中专",
                            "大专",
                            "本科",
                            "硕士",
                            "博士",
                        ],
                    )

                    gender = st.selectbox("性别", ["", "男", "女"])
                    birth_date = st.date_input(
                        "出生年月", value=None, help="请选择出生日期"
                    )

                # 地址信息
                st.subheader("地址信息")
                col3, col4 = st.columns(2)

                with col3:
                    household_registration = st.text_area(
                        "户籍地", placeholder="请输入户籍地"
                    )
                    home_address = st.text_area(
                        "家庭住址", placeholder="请输入家庭住址"
                    )

                with col4:
                    contact_person = st.text_input("联系人", placeholder="请输入联系人")
                    contact_phone = st.text_input(
                        "联系电话", placeholder="请输入联系电话"
                    )

                # 工作信息
                st.subheader("工作信息")
                col5, col6 = st.columns(2)

                with col5:
                    work_unit = st.text_input("工作单位", placeholder="请输入工作单位")
                    email = st.text_input("电子邮箱", placeholder="请输入电子邮箱")

                with col6:
                    emergency_contact = st.text_input(
                        "紧急联系人", placeholder="请输入紧急联系人"
                    )
                    emergency_phone = st.text_input(
                        "紧急联系电话", placeholder="请输入紧急联系电话"
                    )

                # 军事信息
                st.subheader("军事信息")
                col7, col8 = st.columns(2)

                with col7:
                    enlistment_date = st.date_input(
                        "入伍年月", value=None, help="请选择入伍日期"
                    )
                    enlistment_location = st.text_input(
                        "入伍地", placeholder="请输入入伍地"
                    )
                    military_branch = st.selectbox(
                        "军兵种",
                        [
                            "",
                            "陆军",
                            "海军",
                            "空军",
                            "火箭军",
                            "战略支援部队",
                            "武警部队",
                        ],
                    )
                    discharge_unit = st.text_input(
                        "退役部队", placeholder="请输入退役部队"
                    )

                with col8:
                    professional_category = st.text_input(
                        "专业类别", placeholder="请输入专业类别"
                    )
                    professional_name = st.text_input(
                        "专业名称", placeholder="请输入专业名称"
                    )
                    military_rank = st.selectbox(
                        "军衔",
                        [
                            "",
                            "列兵",
                            "上等兵",
                            "下士",
                            "中士",
                            "上士",
                            "四级军士长",
                            "三级军士长",
                            "二级军士长",
                            "一级军士长",
                            "少尉",
                            "中尉",
                            "上尉",
                            "少校",
                            "中校",
                            "上校",
                            "大校",
                            "少将",
                            "中将",
                            "上将",
                        ],
                    )
                    discharge_date = st.date_input(
                        "退伍年月", value=None, help="请选择退伍日期"
                    )

                # 预备役信息
                st.subheader("预备役信息")
                col9, col10 = st.columns(2)

                with col9:
                    reserve_service_status = st.selectbox(
                        "是否服预备役情况",
                        ["", "在服预备役", "未服预备役", "已退出预备役"],
                    )
                    uploaded_file = st.file_uploader(
                        "上传照片", type=["jpg", "jpeg", "png"]
                    )

                with col10:
                    # 空列用于布局
                    pass

                # 管理信息
                st.subheader("管理信息")
                col11, col12 = st.columns(2)

                with col11:
                    county = st.text_input("县（区） *", placeholder="请输入县（区）")
                    county_error_placeholder = st.empty()
                    town = st.text_input("镇（街道） *", placeholder="请输入镇（街道）")
                    town_error_placeholder = st.empty()

                with col12:
                    village = st.text_input(
                        "村（社区） *", placeholder="请输入村（社区）"
                    )
                    village_error_placeholder = st.empty()
                    fill_date = st.date_input("填报时间", value=datetime.now().date())

                # 备注（富文本编辑器）
                st.subheader("备注")
                remarks = ChineseQuillEditor.render_editor(
                    key="add_veteran_remarks", placeholder="请输入备注信息", value=""
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    submit_clicked = st.form_submit_button(
                        "保存", type="primary", use_container_width=True
                    )
                with col_submit2:
                    cancel_clicked = st.form_submit_button(
                        "取消", use_container_width=True
                    )

                # 处理表单提交
                if submit_clicked:
                    # 验证数据
                    roster_data = {
                        "name": name,
                        "alias": alias,
                        "ethnicity": ethnicity,
                        "id_number": id_number,
                        "political_status": political_status,
                        "education_level": education_level,
                        "gender": gender,
                        "birth_date": birth_date,
                        "household_registration": household_registration,
                        "home_address": home_address,
                        "contact_person": contact_person,
                        "contact_phone": contact_phone,
                        "work_unit": work_unit,
                        "email": email,
                        "emergency_contact": emergency_contact,
                        "emergency_phone": emergency_phone,
                        "enlistment_date": enlistment_date,
                        "enlistment_location": enlistment_location,
                        "military_branch": military_branch,
                        "discharge_unit": discharge_unit,
                        "professional_category": professional_category,
                        "professional_name": professional_name,
                        "military_rank": military_rank,
                        "discharge_date": discharge_date,
                        "reserve_service_status": reserve_service_status,
                        "county": county,
                        "town": town,
                        "village": village,
                        "fill_date": fill_date,
                        "remarks": remarks,
                    }

                    # 验证数据
                    errors = self.roster_service.validate_roster_data(roster_data)

                    if errors:
                        # 显示错误信息
                        error_count = len(errors)
                        st.toast(f"❌ 数据验证失败，共 {error_count} 个错误", icon="❌")

                        # 显示具体错误
                        if "姓名不能为空" in errors:
                            name_error_placeholder.error("姓名不能为空")
                        if any("身份证号" in error for error in errors):
                            id_error = next((e for e in errors if "身份证号" in e), "")
                            id_number_error_placeholder.error(id_error)
                        if "县（区）不能为空" in errors:
                            county_error_placeholder.error("县（区）不能为空")
                        if "镇（街道）不能为空" in errors:
                            town_error_placeholder.error("镇（街道）不能为空")
                        if "村（社区）不能为空" in errors:
                            village_error_placeholder.error("村（社区）不能为空")
                    else:
                        try:
                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_photo(
                                    uploaded_file, name
                                )
                                roster_data["photo"] = photo_path

                            # 保存数据
                            self.roster_service.create_roster(roster_data)
                            st.toast("✅ 退伍军人添加成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.session_state.add_dialog_open = False
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 保存失败：{str(e)}", icon="❌")

                elif cancel_clicked:
                    st.session_state.add_dialog_open = False
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")
        finally:
            # 确保ESC或X关闭时调用st.rerun()
            if st.session_state.get("add_dialog_open", False):
                if not submit_clicked and not cancel_clicked:
                    st.session_state.add_dialog_open = False
                    st.rerun()

    @st.dialog("查看退伍军人信息", width="large")
    def _show_view_roster_dialog(self, roster_id: int):
        """显示查看花名册对话框"""
        try:
            # 初始化dialog状态
            if "view_dialog_open" not in st.session_state:
                st.session_state.view_dialog_open = True

            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("姓名", value=roster.name or "", disabled=True)
                st.text_input("别名", value=roster.alias or "", disabled=True)
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)

            with col2:
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )
                st.text_input(
                    "文化程度", value=roster.education_level or "", disabled=True
                )
                st.text_input("性别", value=roster.gender or "", disabled=True)
                if roster.birth_date:
                    st.date_input("出生年月", value=roster.birth_date, disabled=True)
                else:
                    st.text_input("出生年月", value="", disabled=True)

            # 地址信息
            st.subheader("地址信息")
            col3, col4 = st.columns(2)

            with col3:
                st.text_area(
                    "户籍地", value=roster.household_registration or "", disabled=True
                )
                st.text_area("家庭住址", value=roster.home_address or "", disabled=True)

            with col4:
                st.text_input(
                    "联系人", value=roster.contact_person or "", disabled=True
                )
                st.text_input(
                    "联系电话", value=roster.contact_phone or "", disabled=True
                )

            # 工作信息
            st.subheader("工作信息")
            col5, col6 = st.columns(2)

            with col5:
                st.text_input("工作单位", value=roster.work_unit or "", disabled=True)
                st.text_input("电子邮箱", value=roster.email or "", disabled=True)

            with col6:
                st.text_input(
                    "紧急联系人", value=roster.emergency_contact or "", disabled=True
                )
                st.text_input(
                    "紧急联系电话", value=roster.emergency_phone or "", disabled=True
                )

            # 军事信息
            st.subheader("军事信息")
            col7, col8 = st.columns(2)

            with col7:
                if roster.enlistment_date:
                    st.date_input(
                        "入伍年月", value=roster.enlistment_date, disabled=True
                    )
                else:
                    st.text_input("入伍年月", value="", disabled=True)
                st.text_input(
                    "入伍地", value=roster.enlistment_location or "", disabled=True
                )
                st.text_input(
                    "军兵种", value=roster.military_branch or "", disabled=True
                )
                st.text_input(
                    "退役部队", value=roster.discharge_unit or "", disabled=True
                )

            with col8:
                st.text_input(
                    "专业类别", value=roster.professional_category or "", disabled=True
                )
                st.text_input(
                    "专业名称", value=roster.professional_name or "", disabled=True
                )
                st.text_input("军衔", value=roster.military_rank or "", disabled=True)
                if roster.discharge_date:
                    st.date_input(
                        "退伍年月", value=roster.discharge_date, disabled=True
                    )
                else:
                    st.text_input("退伍年月", value="", disabled=True)

            # 预备役信息
            st.subheader("预备役信息")
            col9, col10 = st.columns(2)

            with col9:
                st.text_input(
                    "是否服预备役情况",
                    value=roster.reserve_service_status or "",
                    disabled=True,
                )

            with col10:
                # 显示照片
                if roster.photo and os.path.exists(roster.photo):
                    st.image(roster.photo, caption="个人照片", width=200)
                else:
                    st.text("暂无照片")

            # 管理信息
            st.subheader("管理信息")
            col11, col12 = st.columns(2)

            with col11:
                st.text_input("县（区）", value=roster.county or "", disabled=True)
                st.text_input("镇（街道）", value=roster.town or "", disabled=True)

            with col12:
                st.text_input("村（社区）", value=roster.village or "", disabled=True)
                if roster.fill_date:
                    st.date_input("填报时间", value=roster.fill_date, disabled=True)
                else:
                    st.text_input("填报时间", value="", disabled=True)

            # 备注
            st.subheader("备注")
            if roster.remarks:
                st.markdown(roster.remarks, unsafe_allow_html=True)
            else:
                st.text("无备注")

            if st.button("❌ 关闭", use_container_width=True):
                st.session_state.view_dialog_open = False
                st.rerun()

        except Exception as e:
            st.error(f"查看时发生错误: {str(e)}")
        finally:
            # 确保ESC或X关闭时调用st.rerun()
            if st.session_state.get("view_dialog_open", False):
                st.session_state.view_dialog_open = False
                st.rerun()

    @st.dialog("编辑退伍军人信息", width="large")
    def _show_edit_roster_dialog(self, roster_id: int):
        """显示编辑花名册对话框"""
        try:
            # 初始化dialog状态
            if "edit_dialog_open" not in st.session_state:
                st.session_state.edit_dialog_open = True

            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 应用中文富文本编辑器样式
            ChineseQuillEditor.apply_chinese_styles()

            with st.form("edit_veteran_roster_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名 *", value=roster.name or "", placeholder="请输入姓名"
                    )
                    name_error_placeholder = st.empty()

                    alias = st.text_input(
                        "别名", value=roster.alias or "", placeholder="请输入别名"
                    )

                    ethnicities = [
                        "",
                        "汉族",
                        "蒙古族",
                        "回族",
                        "藏族",
                        "维吾尔族",
                        "苗族",
                        "彝族",
                        "壮族",
                        "布依族",
                        "朝鲜族",
                        "满族",
                        "侗族",
                        "瑶族",
                        "白族",
                        "土家族",
                        "哈尼族",
                        "哈萨克族",
                        "傣族",
                    ]
                    ethnicity = st.selectbox(
                        "民族",
                        ethnicities,
                        index=(
                            ethnicities.index(roster.ethnicity)
                            if roster.ethnicity in ethnicities
                            else 0
                        ),
                    )

                    id_number = st.text_input(
                        "身份证号 *",
                        value=roster.id_number or "",
                        placeholder="请输入18位身份证号",
                    )
                    id_number_error_placeholder = st.empty()

                with col2:
                    political_statuses = [
                        "",
                        "中共党员",
                        "中共预备党员",
                        "共青团员",
                        "民革党员",
                        "民盟盟员",
                        "民建会员",
                        "民进会员",
                        "农工党党员",
                        "致公党党员",
                        "九三学社社员",
                        "台盟盟员",
                        "群众",
                    ]
                    political_status = st.selectbox(
                        "政治面貌",
                        political_statuses,
                        index=(
                            political_statuses.index(roster.political_status)
                            if roster.political_status in political_statuses
                            else 0
                        ),
                    )

                    education_levels = [
                        "",
                        "小学",
                        "初中",
                        "高中",
                        "中专",
                        "大专",
                        "本科",
                        "硕士",
                        "博士",
                    ]
                    education_level = st.selectbox(
                        "文化程度",
                        education_levels,
                        index=(
                            education_levels.index(roster.education_level)
                            if roster.education_level in education_levels
                            else 0
                        ),
                    )

                    gender = st.selectbox(
                        "性别",
                        ["", "男", "女"],
                        index=(
                            ["", "男", "女"].index(roster.gender)
                            if roster.gender in ["", "男", "女"]
                            else 0
                        ),
                    )

                    birth_date = st.date_input(
                        "出生年月", value=roster.birth_date, help="请选择出生日期"
                    )

                # 地址信息
                st.subheader("地址信息")
                col3, col4 = st.columns(2)

                with col3:
                    household_registration = st.text_area(
                        "户籍地",
                        value=roster.household_registration or "",
                        placeholder="请输入户籍地",
                    )
                    home_address = st.text_area(
                        "家庭住址",
                        value=roster.home_address or "",
                        placeholder="请输入家庭住址",
                    )

                with col4:
                    contact_person = st.text_input(
                        "联系人",
                        value=roster.contact_person or "",
                        placeholder="请输入联系人",
                    )
                    contact_phone = st.text_input(
                        "联系电话",
                        value=roster.contact_phone or "",
                        placeholder="请输入联系电话",
                    )

                # 工作信息
                st.subheader("工作信息")
                col5, col6 = st.columns(2)

                with col5:
                    work_unit = st.text_input(
                        "工作单位",
                        value=roster.work_unit or "",
                        placeholder="请输入工作单位",
                    )
                    email = st.text_input(
                        "电子邮箱",
                        value=roster.email or "",
                        placeholder="请输入电子邮箱",
                    )

                with col6:
                    emergency_contact = st.text_input(
                        "紧急联系人",
                        value=roster.emergency_contact or "",
                        placeholder="请输入紧急联系人",
                    )
                    emergency_phone = st.text_input(
                        "紧急联系电话",
                        value=roster.emergency_phone or "",
                        placeholder="请输入紧急联系电话",
                    )

                # 军事信息
                st.subheader("军事信息")
                col7, col8 = st.columns(2)

                with col7:
                    enlistment_date = st.date_input(
                        "入伍年月", value=roster.enlistment_date, help="请选择入伍日期"
                    )
                    enlistment_location = st.text_input(
                        "入伍地",
                        value=roster.enlistment_location or "",
                        placeholder="请输入入伍地",
                    )

                    branches = [
                        "",
                        "陆军",
                        "海军",
                        "空军",
                        "火箭军",
                        "战略支援部队",
                        "武警部队",
                    ]
                    military_branch = st.selectbox(
                        "军兵种",
                        branches,
                        index=(
                            branches.index(roster.military_branch)
                            if roster.military_branch in branches
                            else 0
                        ),
                    )

                    discharge_unit = st.text_input(
                        "退役部队",
                        value=roster.discharge_unit or "",
                        placeholder="请输入退役部队",
                    )

                with col8:
                    professional_category = st.text_input(
                        "专业类别",
                        value=roster.professional_category or "",
                        placeholder="请输入专业类别",
                    )
                    professional_name = st.text_input(
                        "专业名称",
                        value=roster.professional_name or "",
                        placeholder="请输入专业名称",
                    )

                    ranks = [
                        "",
                        "列兵",
                        "上等兵",
                        "下士",
                        "中士",
                        "上士",
                        "四级军士长",
                        "三级军士长",
                        "二级军士长",
                        "一级军士长",
                        "少尉",
                        "中尉",
                        "上尉",
                        "少校",
                        "中校",
                        "上校",
                        "大校",
                        "少将",
                        "中将",
                        "上将",
                    ]
                    military_rank = st.selectbox(
                        "军衔",
                        ranks,
                        index=(
                            ranks.index(roster.military_rank)
                            if roster.military_rank in ranks
                            else 0
                        ),
                    )

                    discharge_date = st.date_input(
                        "退伍年月", value=roster.discharge_date, help="请选择退伍日期"
                    )

                # 预备役信息
                st.subheader("预备役信息")
                col9, col10 = st.columns(2)

                with col9:
                    statuses = ["", "在服预备役", "未服预备役", "已退出预备役"]
                    reserve_service_status = st.selectbox(
                        "是否服预备役情况",
                        statuses,
                        index=(
                            statuses.index(roster.reserve_service_status)
                            if roster.reserve_service_status in statuses
                            else 0
                        ),
                    )

                    uploaded_file = st.file_uploader(
                        "上传照片", type=["jpg", "jpeg", "png"]
                    )
                    if roster.photo and os.path.exists(roster.photo):
                        st.image(roster.photo, caption="当前照片", width=150)

                with col10:
                    # 空列用于布局
                    pass

                # 管理信息
                st.subheader("管理信息")
                col11, col12 = st.columns(2)

                with col11:
                    county = st.text_input(
                        "县（区） *",
                        value=roster.county or "",
                        placeholder="请输入县（区）",
                    )
                    county_error_placeholder = st.empty()
                    town = st.text_input(
                        "镇（街道） *",
                        value=roster.town or "",
                        placeholder="请输入镇（街道）",
                    )
                    town_error_placeholder = st.empty()

                with col12:
                    village = st.text_input(
                        "村（社区） *",
                        value=roster.village or "",
                        placeholder="请输入村（社区）",
                    )
                    village_error_placeholder = st.empty()
                    fill_date = st.date_input(
                        "填报时间", value=roster.fill_date or datetime.now().date()
                    )

                # 备注（富文本编辑器）
                st.subheader("备注")
                remarks = ChineseQuillEditor.render_editor(
                    key="edit_veteran_remarks",
                    placeholder="请输入备注信息",
                    value=roster.remarks or "",
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    submit_clicked = st.form_submit_button(
                        "✅ 保存", type="primary", use_container_width=True
                    )
                with col_submit2:
                    cancel_clicked = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                # 处理表单提交
                if submit_clicked:
                    # 验证数据
                    roster_data = {
                        "name": name,
                        "alias": alias,
                        "ethnicity": ethnicity,
                        "id_number": id_number,
                        "political_status": political_status,
                        "education_level": education_level,
                        "gender": gender,
                        "birth_date": birth_date,
                        "household_registration": household_registration,
                        "home_address": home_address,
                        "contact_person": contact_person,
                        "contact_phone": contact_phone,
                        "work_unit": work_unit,
                        "email": email,
                        "emergency_contact": emergency_contact,
                        "emergency_phone": emergency_phone,
                        "enlistment_date": enlistment_date,
                        "enlistment_location": enlistment_location,
                        "military_branch": military_branch,
                        "discharge_unit": discharge_unit,
                        "professional_category": professional_category,
                        "professional_name": professional_name,
                        "military_rank": military_rank,
                        "discharge_date": discharge_date,
                        "reserve_service_status": reserve_service_status,
                        "county": county,
                        "town": town,
                        "village": village,
                        "fill_date": fill_date,
                        "remarks": remarks,
                    }

                    # 验证数据
                    errors = self.roster_service.validate_roster_data(
                        roster_data, exclude_id=roster_id
                    )

                    if errors:
                        # 显示错误信息
                        error_count = len(errors)
                        st.toast(f"❌ 数据验证失败，共 {error_count} 个错误", icon="❌")

                        # 显示具体错误
                        if "姓名不能为空" in errors:
                            name_error_placeholder.error("姓名不能为空")
                        if any("身份证号" in error for error in errors):
                            id_error = next((e for e in errors if "身份证号" in e), "")
                            id_number_error_placeholder.error(id_error)
                        if "县（区）不能为空" in errors:
                            county_error_placeholder.error("县（区）不能为空")
                        if "镇（街道）不能为空" in errors:
                            town_error_placeholder.error("镇（街道）不能为空")
                        if "村（社区）不能为空" in errors:
                            village_error_placeholder.error("村（社区）不能为空")
                    else:
                        try:
                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_photo(
                                    uploaded_file, name
                                )
                                roster_data["photo"] = photo_path

                            # 更新数据
                            self.roster_service.update_roster(roster_id, roster_data)
                            st.toast("✅ 退伍军人信息更新成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.session_state.edit_dialog_open = False
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

                elif cancel_clicked:
                    st.session_state.edit_dialog_open = False
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")
        finally:
            # 确保ESC或X关闭时调用st.rerun()
            if st.session_state.get("edit_dialog_open", False):
                if not submit_clicked and not cancel_clicked:
                    st.session_state.edit_dialog_open = False
                    st.rerun()

    @st.dialog("确认删除")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        try:
            # 初始化dialog状态
            if "delete_dialog_open" not in st.session_state:
                st.session_state.delete_dialog_open = True

            selected_count = len(st.session_state.selected_veteran_rosters)
            st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        deleted_count = self.roster_service.delete_rosters(
                            st.session_state.selected_veteran_rosters
                        )
                        st.toast(f"✅ 已成功删除 {deleted_count} 条记录", icon="✅")
                        st.session_state.selected_veteran_rosters = []
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.session_state.delete_dialog_open = False
                        st.rerun()
                    except Exception as e:
                        st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

            with col2:
                if st.button("取消"):
                    st.session_state.delete_dialog_open = False
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")
        finally:
            # 确保ESC或X关闭时调用st.rerun()
            if st.session_state.get("delete_dialog_open", False):
                st.session_state.delete_dialog_open = False
                st.rerun()

    @st.dialog("确认删除")
    def _show_single_delete_confirmation(self, roster_id: int):
        """显示单条记录删除确认对话框"""
        try:
            # 初始化dialog状态
            if "single_delete_dialog_open" not in st.session_state:
                st.session_state.single_delete_dialog_open = True

            roster = self.roster_service.get_roster_by_id(roster_id)
            if roster:
                st.warning(f"确定要删除 {roster.name} 的记录吗？此操作不可撤销！")
            else:
                st.error("记录不存在")
                return

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        success = self.roster_service.delete_roster(roster_id)
                        if success:
                            st.toast(f"✅ 已成功删除 {roster.name} 的记录", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.session_state.single_delete_dialog_open = False
                            st.rerun()
                        else:
                            st.toast("❌ 删除失败：记录不存在", icon="❌")
                    except Exception as e:
                        st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

            with col2:
                if st.button("取消"):
                    st.session_state.single_delete_dialog_open = False
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")
        finally:
            # 确保ESC或X关闭时调用st.rerun()
            if st.session_state.get("single_delete_dialog_open", False):
                st.session_state.single_delete_dialog_open = False
                st.rerun()


# 创建页面实例
veteran_roster_page = VeteranRosterPage()
