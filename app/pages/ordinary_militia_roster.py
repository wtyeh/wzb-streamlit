"""
普通民兵花名册页面 - 参考民兵干部花名册页面样式
"""

import csv
import io
import os
from datetime import date, datetime
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.ordinary_militia_roster import OrdinaryMilitiaRoster
from ..services.ordinary_militia_roster_service import ordinary_militia_roster_service
from ..utils.key_helpers import mk


class OrdinaryMilitiaRosterPage:
    """普通民兵花名册页面类"""

    def __init__(self):
        self.roster_service = ordinary_militia_roster_service
        # 初始化session state
        if "selected_ordinary_militia_rosters" not in st.session_state:
            st.session_state.selected_ordinary_militia_rosters = []
        # 页面级 key 前缀
        self.key_prefix = "ordinary_militia_roster"

    def render(self):
        """渲染页面"""

        try:
            # 先获取所有数据
            all_rosters = self.roster_service.get_all_rosters()

            # 根据筛选条件生成标题
            county = st.session_state.get(mk(self.key_prefix, "county_filter"), "")
            town = st.session_state.get(mk(self.key_prefix, "town_filter"), "")
            village = st.session_state.get(mk(self.key_prefix, "village_filter"), "")

            title = self.roster_service.get_roster_title(county, town, village)
            st.subheader(f"{title}")

            # 数据表格
            if all_rosters:
                # 应用筛选条件
                filtered_rosters = self._apply_filters(all_rosters)
                self._render_rosters_table(filtered_rosters, len(all_rosters))
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _apply_filters(
        self, rosters: List[OrdinaryMilitiaRoster]
    ) -> List[OrdinaryMilitiaRoster]:
        """应用筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 3, 1.5])

            with col1:
                # 县（区）筛选
                available_counties = [""] + self.roster_service.get_counties()
                selected_county = st.selectbox(
                    "县（区）",
                    options=available_counties,
                    index=0 if reset_filters else None,
                    key=mk(self.key_prefix, "county_filter"),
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
                    index=0 if reset_filters else None,
                    key=mk(self.key_prefix, "town_filter"),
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
                    index=0 if reset_filters else None,
                    key=mk(self.key_prefix, "village_filter"),
                )

            with col4:
                # 填报时间区间筛选
                fill_col1, fill_col2 = st.columns(2)

                with fill_col1:
                    fill_date_start = st.date_input(
                        "填报时间 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get(
                                f"{self.key_prefix}_fill_date_start"
                            )
                        ),
                        help="选择填报时间起始日期",
                        key=f"{self.key_prefix}_fill_date_start",
                    )

                with fill_col2:
                    fill_date_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get(
                                f"{self.key_prefix}_fill_date_end"
                            )
                        ),
                        help="选择填报时间结束日期",
                        key=f"{self.key_prefix}_fill_date_end",
                    )

            with col5:
                # 重置按钮
                if st.button(
                    "🔄 清空筛选",
                    help="清空所有筛选条件",
                    key=f"{self.key_prefix}_clear_filters",
                ):
                    st.session_state.reset_filters = True
                    st.session_state.selected_ordinary_militia_rosters = []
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

        # 填报时间筛选
        if fill_date_start:
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.fill_date and roster.fill_date >= fill_date_start
            ]

        if fill_date_end:
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.fill_date and roster.fill_date <= fill_date_end
            ]

        # 显示筛选结果统计
        total_count = len(rosters)
        filtered_count = len(filtered_rosters)

        return filtered_rosters

    def _render_empty_state(self):
        """渲染无数据状态"""
        # 仍在顶部显示操作按钮区域，但没有数据时
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_empty")
            ):
                self._show_add_roster_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        with col5:
            if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_empty")):
                st.session_state.reset_filters = True
                st.session_state.selected_ordinary_militia_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总数量", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_rosters_table(
        self, rosters: List[OrdinaryMilitiaRoster], total_count: int = None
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

        # 统一的操作按钮行，严格参考 officer_management.py
        selected_count = len(st.session_state.selected_ordinary_militia_rosters)
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增",
                type="primary",
                key=mk(self.key_prefix, "add_btn_table"),
                width="stretch",
            ):
                self._show_add_roster_dialog()

        with col2:
            can_view = selected_count == 1
            if can_view:
                view_id = st.session_state.selected_ordinary_militia_rosters[0]
                if st.button(
                    "👁️ 查看",
                    key=mk(self.key_prefix, "view_btn_table"),
                    help="查看选中的普通民兵详情",
                    width="stretch",
                ):
                    self._show_view_roster_dialog(view_id)
            else:
                st.button(
                    "👁️ 查看",
                    disabled=True,
                    key=mk(self.key_prefix, "view_btn_table_disabled"),
                    help="请选择一个普通民兵进行查看",
                    width="stretch",
                )

        with col3:
            can_edit = selected_count == 1
            if can_edit:
                edit_id = st.session_state.selected_ordinary_militia_rosters[0]
                if st.button(
                    "✏️ 编辑",
                    key=mk(self.key_prefix, "edit_btn_table"),
                    help="编辑选中的普通民兵信息",
                    width="stretch",
                ):
                    self._show_edit_roster_dialog(edit_id)
            else:
                st.button(
                    "✏️ 编辑",
                    disabled=True,
                    key=mk(self.key_prefix, "edit_btn_table_disabled"),
                    help="请选择一个普通民兵进行编辑",
                    width="stretch",
                )

        with col4:
            has_selection = selected_count > 0
            if st.button(
                "🗑️ 删除",
                disabled=not has_selection,
                key=mk(self.key_prefix, "delete_btn_table"),
                width="stretch",
            ):
                if has_selection:
                    self._show_delete_confirmation()

        with col5:
            if st.button(
                "🔄 重置", key=mk(self.key_prefix, "refresh_btn_table"), width="stretch"
            ):
                st.session_state.reset_filters = True
                st.session_state.selected_ordinary_militia_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                # 筛选数量和总数 delta
                if total_count is not None and total_count != len(rosters):
                    st.metric("筛选", len(rosters), delta=f"共{total_count}")
                else:
                    st.metric("总共", len(rosters))
            with col6_2:
                st.metric("已选中", selected_count)

    def _render_pandas_table(self, rosters: List[OrdinaryMilitiaRoster]):
        """使用pandas渲染表格"""
        # 构建表格数据
        table_data = []
        for idx, roster in enumerate(rosters):
            table_data.append(
                {
                    "选择": False,
                    "序号": idx + 1,
                    "姓名": roster.name or "",
                    "职务": roster.position or "",
                    "身份证号": roster.id_number or "",
                    "政治面貌": roster.political_status or "",
                    "是否为退役军人": "是" if roster.is_veteran else "否",
                    "工作单位及职务": f"{roster.work_unit or ''} {roster.work_position or ''}".strip(),
                    "联系电话": roster.contact_phone or "",
                    "是否为'两委'成员": "是" if roster.is_committee_member else "否",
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
                "职务",
                "身份证号",
                "政治面貌",
                "是否为退役军人",
                "工作单位及职务",
                "联系电话",
                "是否为'两委'成员",
                "ID",
            ],
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择要操作的记录",
                    default=False,
                ),
                "序号": st.column_config.TextColumn("序号"),
                "姓名": st.column_config.TextColumn("姓名"),
                "职务": st.column_config.TextColumn("职务"),
                "身份证号": st.column_config.TextColumn("身份证号"),
                "政治面貌": st.column_config.TextColumn("政治面貌"),
                "是否为退役军人": st.column_config.TextColumn(
                    "是否为退役军人", width="small"
                ),
                "工作单位及职务": st.column_config.TextColumn("工作单位及职务"),
                "联系电话": st.column_config.TextColumn("联系电话"),
                "是否为'两委'成员": st.column_config.TextColumn(
                    "是否为'两委'成员", width="small"
                ),
                "ID": None,  # 隐藏ID列
            },
            key=mk(
                self.key_prefix,
                f"table_{st.session_state.get('table_reset_counter', 0)}",
            ),
        )

        # 处理选中状态变化
        if edited_df is not None:
            # 获取选中的记录ID
            selected_ids = []
            for idx, row in edited_df.iterrows():
                if row["选择"]:
                    selected_ids.append(row["ID"])

            # 更新session state中的选中记录
            st.session_state.selected_ordinary_militia_rosters = selected_ids

        # 显示选择状态
        if st.session_state.selected_ordinary_militia_rosters:
            selected_count = len(st.session_state.selected_ordinary_militia_rosters)
            selected_names = []
            for roster_id in st.session_state.selected_ordinary_militia_rosters:
                roster = next((r for r in rosters if r.id == roster_id), None)
                if roster:
                    selected_names.append(f"{roster.name}-{roster.village}")
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}")

    def _render_simple_table(self, rosters: List[OrdinaryMilitiaRoster]):
        """简单表格渲染（无pandas）"""
        st.write("注意：当前环境未安装pandas，使用简单表格显示")

        for idx, roster in enumerate(rosters):
            with st.expander(
                f"{roster.serial_number or idx+1}. {roster.name} - {roster.position or '无职务'}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**身份证号**: {roster.id_number or '未填写'}")
                    st.write(f"**政治面貌**: {roster.political_status or '未填写'}")
                    st.write(
                        f"**是否为退役军人**: {'是' if roster.is_veteran else '否'}"
                    )
                    st.write(f"**联系电话**: {roster.contact_phone or '未填写'}")
                with col2:
                    work_info = (
                        f"{roster.work_unit or ''} {roster.work_position or ''}".strip()
                    )
                    st.write(f"**工作单位及职务**: {work_info or '未填写'}")
                    st.write(
                        f"**是否为'两委'成员**: {'是' if roster.is_committee_member else '否'}"
                    )

                # 操作按钮
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                with col_btn1:
                    if st.button(
                        f"查看_{roster.id}",
                        key=mk(self.key_prefix, f"view_{roster.id}"),
                    ):
                        self._show_view_roster_dialog(roster.id)
                with col_btn2:
                    if st.button(
                        f"编辑_{roster.id}",
                        key=mk(self.key_prefix, f"edit_{roster.id}"),
                    ):
                        self._show_edit_roster_dialog(roster.id)
                with col_btn3:
                    if st.button(
                        f"删除_{roster.id}",
                        key=mk(self.key_prefix, f"delete_{roster.id}"),
                    ):
                        self._show_single_delete_confirmation(roster.id)

    @st.dialog("新增普通民兵", width="large")
    def _show_add_roster_dialog(self):
        """显示新增花名册对话框"""
        try:
            with st.form(mk(self.key_prefix, "add_form")):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名 *",
                        placeholder="请输入姓名",
                        key=mk(self.key_prefix, "add_name"),
                    )
                    name_error_placeholder = st.empty()  # 错误占位符

                    position = st.text_input(
                        "职务",
                        placeholder="请输入职务",
                        key=mk(self.key_prefix, "add_position"),
                    )
                    id_number = st.text_input(
                        "身份证号",
                        placeholder="请输入18位身份证号",
                        key=mk(self.key_prefix, "add_id_number"),
                    )
                    id_number_error_placeholder = st.empty()  # 错误占位符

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

                with col2:
                    gender = st.selectbox(
                        "性别", ["", "男", "女"], key=mk(self.key_prefix, "add_gender")
                    )
                    birth_date = st.date_input(
                        "出生年月",
                        value=None,
                        help="请选择出生日期",
                        key=mk(self.key_prefix, "add_birth_date"),
                    )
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

                # 工作信息
                st.subheader("工作信息")
                col3, col4 = st.columns(2)

                with col3:
                    work_unit = st.text_input(
                        "工作单位",
                        placeholder="请输入工作单位",
                        key=f"{self.key_prefix}_add_work_unit",
                    )
                    work_position = st.text_input(
                        "工作职务",
                        placeholder="请输入工作职务",
                        key=f"{self.key_prefix}_add_work_position",
                    )

                with col4:
                    contact_phone = st.text_input(
                        "联系电话",
                        placeholder="请输入联系电话",
                        key=f"{self.key_prefix}_add_contact_phone",
                    )
                    address = st.text_area(
                        "家庭住址",
                        placeholder="请输入家庭住址",
                        key=f"{self.key_prefix}_add_address",
                    )

                # 特殊身份信息
                st.subheader("特殊身份")
                col5, col6 = st.columns(2)

                with col5:
                    is_veteran = st.checkbox(
                        "是否为退役军人", key=f"{self.key_prefix}_add_is_veteran"
                    )
                    if is_veteran:
                        military_branch = st.text_input(
                            "原服役部队",
                            placeholder="请输入原服役部队",
                            key=f"{self.key_prefix}_add_military_branch",
                        )
                        discharge_date = st.date_input(
                            "退役时间",
                            value=None,
                            key=f"{self.key_prefix}_add_discharge_date",
                        )
                        military_rank = st.text_input(
                            "退役时军衔",
                            placeholder="请输入退役时军衔",
                            key=f"{self.key_prefix}_add_military_rank",
                        )
                    else:
                        military_branch = ""
                        discharge_date = None
                        military_rank = ""

                with col6:
                    is_committee_member = st.checkbox(
                        "是否为'两委'成员",
                        key=f"{self.key_prefix}_add_is_committee_member",
                    )
                    if is_committee_member:
                        committee_position = st.text_input(
                            "两委职务",
                            placeholder="请输入两委职务",
                            key=f"{self.key_prefix}_add_committee_position",
                        )
                        committee_term_start = st.date_input(
                            "任职开始时间",
                            value=None,
                            key=f"{self.key_prefix}_add_committee_term_start",
                        )
                        committee_term_end = st.date_input(
                            "任职结束时间",
                            value=None,
                            key=f"{self.key_prefix}_add_committee_term_end",
                        )
                    else:
                        committee_position = ""
                        committee_term_start = None
                        committee_term_end = None

                # 管理信息
                st.subheader("管理信息")
                col7, col8 = st.columns(2)

                with col7:
                    county = st.text_input(
                        "县（区） *",
                        placeholder="请输入县（区）",
                        key=f"{self.key_prefix}_add_county",
                    )
                    county_error_placeholder = st.empty()  # 错误占位符
                    town = st.text_input(
                        "镇（街道） *",
                        placeholder="请输入镇（街道）",
                        key=f"{self.key_prefix}_add_town",
                    )
                    town_error_placeholder = st.empty()  # 错误占位符

                with col8:
                    village = st.text_input(
                        "村（社区） *",
                        placeholder="请输入村（社区）",
                        key=f"{self.key_prefix}_add_village",
                    )
                    village_error_placeholder = st.empty()  # 错误占位符
                    fill_date = st.date_input(
                        "填报时间",
                        value=datetime.now().date(),
                        key=f"{self.key_prefix}_add_fill_date",
                    )

                # 其他信息
                st.subheader("其他信息")
                col9, col10 = st.columns(2)

                with col9:
                    email = st.text_input(
                        "电子邮箱",
                        placeholder="请输入电子邮箱",
                        key=f"{self.key_prefix}_add_email",
                    )
                    emergency_contact = st.text_input(
                        "紧急联系人",
                        placeholder="请输入紧急联系人",
                        key=f"{self.key_prefix}_add_emergency_contact",
                    )

                with col10:
                    emergency_phone = st.text_input(
                        "紧急联系电话",
                        placeholder="请输入紧急联系电话",
                        key=f"{self.key_prefix}_add_emergency_phone",
                    )
                    uploaded_file = st.file_uploader(
                        "上传照片",
                        type=["jpg", "jpeg", "png"],
                        key=f"{self.key_prefix}_add_upload_photo",
                    )

                remarks = st.text_area(
                    "备注",
                    placeholder="请输入备注信息",
                    key=f"{self.key_prefix}_add_remarks",
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    if st.form_submit_button("保存", type="primary"):
                        # 清除之前的错误信息
                        name_error_placeholder.empty()
                        id_number_error_placeholder.empty()
                        county_error_placeholder.empty()
                        town_error_placeholder.empty()
                        village_error_placeholder.empty()

                        # 收集验证错误
                        validation_errors = {}

                        # 验证必填字段
                        if not name.strip():
                            validation_errors["name"] = "请输入姓名"
                        if not county.strip():
                            validation_errors["county"] = "请输入县（区）"
                        if not town.strip():
                            validation_errors["town"] = "请输入镇（街道）"
                        if not village.strip():
                            validation_errors["village"] = "请输入村（社区）"

                        # 验证身份证号格式（如果有输入）
                        if id_number.strip() and len(id_number.strip()) != 18:
                            validation_errors["id_number"] = "身份证号必须是18位"

                        if validation_errors:
                            # 显示字段级错误信息
                            for field_name, error_msg in validation_errors.items():
                                if field_name == "name":
                                    name_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "county":
                                    county_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "town":
                                    town_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "village":
                                    village_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "id_number":
                                    id_number_error_placeholder.error(f"❌ {error_msg}")
                                else:
                                    st.error(f"❌ {error_msg}")

                            # 使用toast显示总体提示
                            error_count = len(validation_errors)
                            st.toast(
                                f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 构建数据
                            roster_data = {
                                "name": name.strip(),
                                "position": position.strip() if position else None,
                                "id_number": id_number.strip() if id_number else None,
                                "political_status": (
                                    political_status if political_status else None
                                ),
                                "gender": gender if gender else None,
                                "birth_date": birth_date,
                                "ethnicity": ethnicity if ethnicity else None,
                                "education_level": (
                                    education_level if education_level else None
                                ),
                                "work_unit": work_unit.strip() if work_unit else None,
                                "work_position": (
                                    work_position.strip() if work_position else None
                                ),
                                "contact_phone": (
                                    contact_phone.strip() if contact_phone else None
                                ),
                                "address": address.strip() if address else None,
                                "is_veteran": is_veteran,
                                "military_branch": (
                                    military_branch.strip() if military_branch else None
                                ),
                                "discharge_date": discharge_date,
                                "military_rank": (
                                    military_rank.strip() if military_rank else None
                                ),
                                "is_committee_member": is_committee_member,
                                "committee_position": (
                                    committee_position.strip()
                                    if committee_position
                                    else None
                                ),
                                "committee_term_start": committee_term_start,
                                "committee_term_end": committee_term_end,
                                "county": county.strip(),
                                "town": town.strip(),
                                "village": village.strip(),
                                "fill_date": fill_date,
                                "email": email.strip() if email else None,
                                "emergency_contact": (
                                    emergency_contact.strip()
                                    if emergency_contact
                                    else None
                                ),
                                "emergency_phone": (
                                    emergency_phone.strip() if emergency_phone else None
                                ),
                                "remarks": remarks.strip() if remarks else None,
                            }

                            # 创建记录
                            new_roster = self.roster_service.create_roster(roster_data)

                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_uploaded_photo(
                                    uploaded_file, new_roster.id
                                )
                                if photo_path:
                                    self.roster_service.update_roster(
                                        new_roster.id, {"photo": photo_path}
                                    )

                            st.success(f"成功添加普通民兵: {name}")
                            st.toast(f"🎉 {name} 已成功添加到系统", icon="✅")
                            st.rerun()

                        except Exception as e:
                            st.error(f"添加时发生错误: {str(e)}")
                            st.toast(f"添加失败: {str(e)}", icon="❌")

                with col_submit2:
                    if st.form_submit_button("❌ 取消"):
                        st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看普通民兵信息", width="large")
    def _show_view_roster_dialog(self, roster_id: int):
        """显示查看花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("姓名", value=roster.name or "", disabled=True)
                st.text_input("职务", value=roster.position or "", disabled=True)
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )

            with col2:
                st.text_input("性别", value=roster.gender or "", disabled=True)
                if roster.birth_date:
                    st.date_input("出生年月", value=roster.birth_date, disabled=True)
                else:
                    st.text_input("出生年月", value="", disabled=True)
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)
                st.text_input(
                    "文化程度", value=roster.education_level or "", disabled=True
                )

            # 工作信息
            st.subheader("工作信息")
            col3, col4 = st.columns(2)

            with col3:
                st.text_input("工作单位", value=roster.work_unit or "", disabled=True)
                st.text_input(
                    "工作职务", value=roster.work_position or "", disabled=True
                )

            with col4:
                st.text_input(
                    "联系电话", value=roster.contact_phone or "", disabled=True
                )
                st.text_area("家庭住址", value=roster.address or "", disabled=True)

            # 特殊身份信息
            st.subheader("特殊身份")
            col5, col6 = st.columns(2)

            with col5:
                st.checkbox("是否为退役军人", value=roster.is_veteran, disabled=True)
                if roster.is_veteran:
                    st.text_input(
                        "原服役部队", value=roster.military_branch or "", disabled=True
                    )
                    if roster.discharge_date:
                        st.date_input(
                            "退役时间", value=roster.discharge_date, disabled=True
                        )
                    else:
                        st.text_input("退役时间", value="", disabled=True)
                    st.text_input(
                        "退役时军衔", value=roster.military_rank or "", disabled=True
                    )

            with col6:
                st.checkbox(
                    "是否为'两委'成员", value=roster.is_committee_member, disabled=True
                )
                if roster.is_committee_member:
                    st.text_input(
                        "两委职务", value=roster.committee_position or "", disabled=True
                    )
                    if roster.committee_term_start:
                        st.date_input(
                            "任职开始时间",
                            value=roster.committee_term_start,
                            disabled=True,
                        )
                    else:
                        st.text_input("任职开始时间", value="", disabled=True)
                    if roster.committee_term_end:
                        st.date_input(
                            "任职结束时间",
                            value=roster.committee_term_end,
                            disabled=True,
                        )
                    else:
                        st.text_input("任职结束时间", value="", disabled=True)

            # 管理信息
            st.subheader("管理信息")
            col7, col8 = st.columns(2)

            with col7:
                st.text_input("县（区）", value=roster.county or "", disabled=True)
                st.text_input("镇（街道）", value=roster.town or "", disabled=True)

            with col8:
                st.text_input("村（社区）", value=roster.village or "", disabled=True)
                if roster.fill_date:
                    st.date_input("填报时间", value=roster.fill_date, disabled=True)
                else:
                    st.text_input("填报时间", value="", disabled=True)

            # 其他信息
            st.subheader("其他信息")
            col9, col10 = st.columns(2)

            with col9:
                st.text_input("电子邮箱", value=roster.email or "", disabled=True)
                st.text_input(
                    "紧急联系人", value=roster.emergency_contact or "", disabled=True
                )

            with col10:
                st.text_input(
                    "紧急联系电话", value=roster.emergency_phone or "", disabled=True
                )
                # 显示照片
                if roster.photo and os.path.exists(roster.photo):
                    st.image(roster.photo, caption="照片", width=200)
                else:
                    st.text("无照片")

            st.text_area("备注", value=roster.remarks or "", disabled=True)

            if st.button("关闭", key=f"{self.key_prefix}_view_close"):
                st.rerun()

        except Exception as e:
            st.error(f"查看时发生错误: {str(e)}")

    @st.dialog("编辑普通民兵信息", width="large")
    def _show_edit_roster_dialog(self, roster_id: int):
        """显示编辑花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            with st.form(f"{self.key_prefix}_edit_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名 *", value=roster.name or "", placeholder="请输入姓名"
                    )
                    name_error_placeholder = st.empty()  # 错误占位符

                    position = st.text_input(
                        "职务", value=roster.position or "", placeholder="请输入职务"
                    )
                    id_number = st.text_input(
                        "身份证号",
                        value=roster.id_number or "",
                        placeholder="请输入18位身份证号",
                    )
                    id_number_error_placeholder = st.empty()  # 错误占位符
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
                        index=(
                            0
                            if not roster.political_status
                            else (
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
                                ].index(roster.political_status)
                                if roster.political_status
                                in [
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
                                else 0
                            )
                        ),
                    )

                with col2:
                    gender = st.selectbox(
                        "性别",
                        ["", "男", "女"],
                        index=(
                            0
                            if not roster.gender
                            else (
                                ["", "男", "女"].index(roster.gender)
                                if roster.gender in ["", "男", "女"]
                                else 0
                            )
                        ),
                    )
                    birth_date = st.date_input(
                        "出生年月", value=roster.birth_date, help="请选择出生日期"
                    )
                    ethnicity_options = [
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
                        ethnicity_options,
                        index=(
                            0
                            if not roster.ethnicity
                            else (
                                ethnicity_options.index(roster.ethnicity)
                                if roster.ethnicity in ethnicity_options
                                else 0
                            )
                        ),
                    )
                    education_options = [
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
                        education_options,
                        index=(
                            0
                            if not roster.education_level
                            else (
                                education_options.index(roster.education_level)
                                if roster.education_level in education_options
                                else 0
                            )
                        ),
                    )

                # 工作信息
                st.subheader("工作信息")
                col3, col4 = st.columns(2)

                with col3:
                    work_unit = st.text_input(
                        "工作单位",
                        value=roster.work_unit or "",
                        placeholder="请输入工作单位",
                    )
                    work_position = st.text_input(
                        "工作职务",
                        value=roster.work_position or "",
                        placeholder="请输入工作职务",
                    )

                with col4:
                    contact_phone = st.text_input(
                        "联系电话",
                        value=roster.contact_phone or "",
                        placeholder="请输入联系电话",
                    )
                    address = st.text_area(
                        "家庭住址",
                        value=roster.address or "",
                        placeholder="请输入家庭住址",
                    )

                # 特殊身份信息
                st.subheader("特殊身份")
                col5, col6 = st.columns(2)

                with col5:
                    is_veteran = st.checkbox("是否为退役军人", value=roster.is_veteran)
                    if is_veteran:
                        military_branch = st.text_input(
                            "原服役部队",
                            value=roster.military_branch or "",
                            placeholder="请输入原服役部队",
                        )
                        discharge_date = st.date_input(
                            "退役时间", value=roster.discharge_date
                        )
                        military_rank = st.text_input(
                            "退役时军衔",
                            value=roster.military_rank or "",
                            placeholder="请输入退役时军衔",
                        )
                    else:
                        military_branch = ""
                        discharge_date = None
                        military_rank = ""

                with col6:
                    is_committee_member = st.checkbox(
                        "是否为'两委'成员", value=roster.is_committee_member
                    )
                    if is_committee_member:
                        committee_position = st.text_input(
                            "两委职务",
                            value=roster.committee_position or "",
                            placeholder="请输入两委职务",
                        )
                        committee_term_start = st.date_input(
                            "任职开始时间", value=roster.committee_term_start
                        )
                        committee_term_end = st.date_input(
                            "任职结束时间", value=roster.committee_term_end
                        )
                    else:
                        committee_position = ""
                        committee_term_start = None
                        committee_term_end = None

                # 管理信息
                st.subheader("管理信息")
                col7, col8 = st.columns(2)

                with col7:
                    county = st.text_input(
                        "县（区） *",
                        value=roster.county or "",
                        placeholder="请输入县（区）",
                    )
                    county_error_placeholder = st.empty()  # 错误占位符
                    town = st.text_input(
                        "镇（街道） *",
                        value=roster.town or "",
                        placeholder="请输入镇（街道）",
                    )
                    town_error_placeholder = st.empty()  # 错误占位符

                with col8:
                    village = st.text_input(
                        "村（社区） *",
                        value=roster.village or "",
                        placeholder="请输入村（社区）",
                    )
                    village_error_placeholder = st.empty()  # 错误占位符
                    fill_date = st.date_input(
                        "填报时间", value=roster.fill_date or datetime.now().date()
                    )

                # 其他信息
                st.subheader("其他信息")
                col9, col10 = st.columns(2)

                with col9:
                    email = st.text_input(
                        "电子邮箱",
                        value=roster.email or "",
                        placeholder="请输入电子邮箱",
                    )
                    emergency_contact = st.text_input(
                        "紧急联系人",
                        value=roster.emergency_contact or "",
                        placeholder="请输入紧急联系人",
                    )

                with col10:
                    emergency_phone = st.text_input(
                        "紧急联系电话",
                        value=roster.emergency_phone or "",
                        placeholder="请输入紧急联系电话",
                    )
                    uploaded_file = st.file_uploader(
                        "上传照片", type=["jpg", "jpeg", "png"]
                    )

                    # 显示当前照片
                    if roster.photo and os.path.exists(roster.photo):
                        st.image(roster.photo, caption="当前照片", width=150)

                remarks = st.text_area(
                    "备注", value=roster.remarks or "", placeholder="请输入备注信息"
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    if st.form_submit_button("保存", type="primary"):
                        # 清除之前的错误信息
                        name_error_placeholder.empty()
                        id_number_error_placeholder.empty()
                        county_error_placeholder.empty()
                        town_error_placeholder.empty()
                        village_error_placeholder.empty()

                        # 收集验证错误
                        validation_errors = {}

                        # 验证必填字段
                        if not name.strip():
                            validation_errors["name"] = "请输入姓名"
                        if not county.strip():
                            validation_errors["county"] = "请输入县（区）"
                        if not town.strip():
                            validation_errors["town"] = "请输入镇（街道）"
                        if not village.strip():
                            validation_errors["village"] = "请输入村（社区）"

                        # 验证身份证号格式（如果有输入）
                        if id_number.strip() and len(id_number.strip()) != 18:
                            validation_errors["id_number"] = "身份证号必须是18位"

                        if validation_errors:
                            # 显示字段级错误信息
                            for field_name, error_msg in validation_errors.items():
                                if field_name == "name":
                                    name_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "county":
                                    county_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "town":
                                    town_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "village":
                                    village_error_placeholder.error(f"❌ {error_msg}")
                                elif field_name == "id_number":
                                    id_number_error_placeholder.error(f"❌ {error_msg}")
                                else:
                                    st.error(f"❌ {error_msg}")

                            # 使用toast显示总体提示
                            error_count = len(validation_errors)
                            st.toast(
                                f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 构建更新数据
                            update_data = {
                                "name": name.strip(),
                                "position": position.strip() if position else None,
                                "id_number": id_number.strip() if id_number else None,
                                "political_status": (
                                    political_status if political_status else None
                                ),
                                "gender": gender if gender else None,
                                "birth_date": birth_date,
                                "ethnicity": ethnicity if ethnicity else None,
                                "education_level": (
                                    education_level if education_level else None
                                ),
                                "work_unit": work_unit.strip() if work_unit else None,
                                "work_position": (
                                    work_position.strip() if work_position else None
                                ),
                                "contact_phone": (
                                    contact_phone.strip() if contact_phone else None
                                ),
                                "address": address.strip() if address else None,
                                "is_veteran": is_veteran,
                                "military_branch": (
                                    military_branch.strip() if military_branch else None
                                ),
                                "discharge_date": discharge_date,
                                "military_rank": (
                                    military_rank.strip() if military_rank else None
                                ),
                                "is_committee_member": is_committee_member,
                                "committee_position": (
                                    committee_position.strip()
                                    if committee_position
                                    else None
                                ),
                                "committee_term_start": committee_term_start,
                                "committee_term_end": committee_term_end,
                                "county": county.strip(),
                                "town": town.strip(),
                                "village": village.strip(),
                                "fill_date": fill_date,
                                "email": email.strip() if email else None,
                                "emergency_contact": (
                                    emergency_contact.strip()
                                    if emergency_contact
                                    else None
                                ),
                                "emergency_phone": (
                                    emergency_phone.strip() if emergency_phone else None
                                ),
                                "remarks": remarks.strip() if remarks else None,
                            }

                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_uploaded_photo(
                                    uploaded_file, roster.id
                                )
                                if photo_path:
                                    update_data["photo"] = photo_path

                            # 更新记录
                            self.roster_service.update_roster(roster.id, update_data)

                            st.success(f"成功更新普通民兵: {name}")
                            st.toast(f"🎉 {name} 更新成功", icon="✅")
                            st.rerun()

                        except Exception as e:
                            st.error(f"修改时发生错误: {str(e)}")
                            st.toast(f"修改失败: {str(e)}", icon="❌")

                with col_submit2:
                    if st.form_submit_button("❌ 取消"):
                        st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("确认删除")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        selected_count = len(st.session_state.selected_ordinary_militia_rosters)
        st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "确认删除", type="primary", key=f"{self.key_prefix}_confirm_delete"
            ):
                try:
                    deleted_count = self.roster_service.delete_multiple_rosters(
                        st.session_state.selected_ordinary_militia_rosters
                    )
                    st.success(f"成功删除 {deleted_count} 条记录")
                    st.toast(f"🗑️ 已成功删除 {deleted_count} 条记录", icon="✅")
                    st.session_state.selected_ordinary_militia_rosters = []
                    st.rerun()
                except Exception as e:
                    st.error(f"删除时发生错误: {str(e)}")
                    st.toast(f"删除失败: {str(e)}", icon="❌")

        with col2:
            if st.button("❌ 取消", key=f"{self.key_prefix}_cancel_delete"):
                st.rerun()

    @st.dialog("确认删除")
    def _show_single_delete_confirmation(self, roster_id: int):
        """显示单条记录删除确认对话框"""
        roster = self.roster_service.get_roster_by_id(roster_id)
        if roster:
            st.warning(f"确定要删除 {roster.name} 的记录吗？此操作不可撤销！")
        else:
            st.error("记录不存在")
            return

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "确认删除",
                type="primary",
                key=f"{self.key_prefix}_confirm_delete_single",
            ):
                try:
                    success = self.roster_service.delete_roster(roster_id)
                    if success:
                        st.success(f"成功删除 {roster.name} 的记录")
                        st.toast(f"🗑️ {roster.name} 删除成功", icon="✅")
                        st.rerun()
                    else:
                        st.error("删除失败")
                        st.toast("删除失败", icon="❌")
                except Exception as e:
                    st.error(f"删除时发生错误: {str(e)}")
                    st.toast(f"删除失败: {str(e)}", icon="❌")

        with col2:
            if st.button("❌ 取消", key=f"{self.key_prefix}_cancel_delete_single"):
                st.rerun()


# 创建页面实例
ordinary_militia_roster_page = OrdinaryMilitiaRosterPage()
