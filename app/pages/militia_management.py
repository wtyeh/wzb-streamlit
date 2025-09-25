"""
基干民兵花名册 - 使用分层架构
"""

import os
from datetime import date, datetime
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    pd = None
    PANDAS_AVAILABLE = False

from ..models.militia import Militia
from ..services.militia_service import militia_service
from ..utils.key_helpers import mk


class MilitiaManagementPage:
    """基干民兵花名册"""

    DATE_MIN_VALUE = datetime(1900, 1, 1).date()

    def __init__(self):
        self.service = militia_service
        self.key_prefix = "militia_management"
        # 初始化session state
        if "selected_militias" not in st.session_state:
            st.session_state.selected_militias = []

    def render(self):
        """渲染页面"""
        st.subheader("基干民兵花名册")

        try:
            # 加载数据
            militias = self.service.get_all_militias()

            # 数据表格
            if militias:
                # 应用筛选条件
                filtered_militias = self._apply_filters(militias)
                self._render_militias_table(filtered_militias, len(militias))
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _render_empty_state(self):
        """渲染无数据状态"""
        # 仍在顶部显示操作按钮区域，但没有数据时
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增",
                type="primary",
                key=mk(self.key_prefix, "add_btn_empty"),
                width="stretch",
            ):
                self._show_add_dialog()

        with col2:
            st.button(
                "👁️ 查看",
                disabled=True,
                help="无数据可查看",
                key=mk(self.key_prefix, "view_btn_empty"),
                width="stretch",
            )

        with col3:
            st.button(
                "✏️ 编辑",
                disabled=True,
                help="无数据可编辑",
                key=mk(self.key_prefix, "edit_btn_empty"),
                width="stretch",
            )

        with col4:
            st.button(
                "🗑️ 删除",
                disabled=True,
                help="无数据可删除",
                key=mk(self.key_prefix, "delete_btn_empty"),
                width="stretch",
            )

        with col5:
            if st.button(
                "🔄 重置", key=mk(self.key_prefix, "refresh_btn_empty"), width="stretch"
            ):
                st.session_state.reset_filters = True
                st.session_state.selected_militias = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总人数", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _apply_filters(self, militias: List[Militia]) -> List[Militia]:
        """应用筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                # 关键字筛选
                keyword = st.text_input(
                    "关键字搜索",
                    placeholder="输入关键字进行搜索",
                    help="支持模糊匹配姓名、联系方式、身份证号和所在单位",
                    value=(
                        ""
                        if reset_filters
                        else st.session_state.get("keyword_filter", "")
                    ),
                    key="keyword_filter",
                )
                # 部职别筛选（动态获取，允许新选项）
                all_positions = self.service.get_available_positions()
                all_positions.sort()
                if reset_filters:
                    st.session_state["position_filter"] = "全部"
                selected_position = st.selectbox(
                    "部职别",
                    ["全部"] + all_positions,
                    help="选择部职别",
                    index=(
                        (["全部"] + all_positions).index(
                            st.session_state.get("position_filter", "全部")
                        )
                        if st.session_state.get("position_filter", "全部")
                        in (["全部"] + all_positions)
                        else 0
                    ),
                    placeholder="全部",
                    accept_new_options=True,
                    key="position_filter",
                )
            with col2:
                # 政治面貌筛选（动态获取，允许新选项）
                all_political_statuses = self.service.get_available_political_statuses()
                all_political_statuses.sort()
                if reset_filters:
                    st.session_state["political_status_filter"] = "全部"
                selected_political_status = st.selectbox(
                    "政治面貌",
                    ["全部"] + all_political_statuses,
                    help="选择政治面貌",
                    index=(
                        (["全部"] + all_political_statuses).index(
                            st.session_state.get("political_status_filter", "全部")
                        )
                        if st.session_state.get("political_status_filter", "全部")
                        in (["全部"] + all_political_statuses)
                        else 0
                    ),
                    placeholder="全部",
                    accept_new_options=True,
                    key="political_status_filter",
                )

                # 文化程度筛选（动态获取，允许新选项）
                all_education_levels = self.service.get_available_education_levels()
                all_education_levels.sort()
                if reset_filters:
                    st.session_state["education_level_filter"] = "全部"
                selected_education_level = st.selectbox(
                    "文化程度",
                    ["全部"] + all_education_levels,
                    help="选择文化程度",
                    index=(
                        (["全部"] + all_education_levels).index(
                            st.session_state.get("education_level_filter", "全部")
                        )
                        if st.session_state.get("education_level_filter", "全部")
                        in (["全部"] + all_education_levels)
                        else 0
                    ),
                    placeholder="全部",
                    accept_new_options=True,
                    key="education_level_filter",
                )
            with col3:
                enlist_start = st.date_input(
                    "入伍 - 开始日期",
                    value=(
                        None
                        if reset_filters
                        else st.session_state.get("enlist_start_filter")
                    ),
                    help="选择入伍日期起始范围",
                    key="enlist_start_filter",
                    min_value=self.DATE_MIN_VALUE,
                )
                enlist_end = st.date_input(
                    "结束日期",
                    value=(
                        None
                        if reset_filters
                        else st.session_state.get("enlist_end_filter")
                    ),
                    help="选择入伍日期结束范围",
                    key="enlist_end_filter",
                    min_value=self.DATE_MIN_VALUE,
                )

            with col4:
                birth_start = st.date_input(
                    "出生 - 开始日期",
                    value=(
                        None
                        if reset_filters
                        else st.session_state.get("birth_start_filter")
                    ),
                    help="选择出生日期起始范围",
                    key="birth_start_filter",
                    min_value=self.DATE_MIN_VALUE,
                )
                birth_end = st.date_input(
                    "结束日期",
                    value=(
                        None
                        if reset_filters
                        else st.session_state.get("birth_end_filter")
                    ),
                    help="选择出生日期结束范围",
                    key="birth_end_filter",
                    min_value=self.DATE_MIN_VALUE,
                )
            if st.button("🗑️ 清空筛选", key=mk(self.key_prefix, "clear_filters")):
                # 清空所有筛选条件并刷新页面
                for k in [
                    "keyword_filter",
                    "position_filter_select",
                    "position_filter_idx",
                    "enlist_start_filter",
                    "enlist_end_filter",
                    "birth_start_filter",
                    "birth_end_filter",
                ]:
                    if k in st.session_state:
                        del st.session_state[k]
                st.session_state.reset_filters = True
                st.rerun()

        # 应用筛选逻辑
        filtered_militias = militias.copy()

        # 关键字筛选 - 支持模糊匹配姓名、联系方式、身份证号和所在单位
        if keyword and keyword.strip():
            keyword_lower = keyword.strip().lower()
            filtered_militias = [
                militia
                for militia in filtered_militias
                if (militia.name and keyword_lower in militia.name.lower())
                or (militia.contact and keyword_lower in militia.contact.lower())
                or (militia.id_number and keyword_lower in militia.id_number.lower())
                or (militia.unit and keyword_lower in militia.unit.lower())
            ]

        # 部职别筛选
        if selected_position and selected_position != "全部":
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.position == selected_position
            ]

        # 政治面貌筛选
        if selected_political_status and selected_political_status != "全部":
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.political_status == selected_political_status
            ]

        # 文化程度筛选
        if selected_education_level and selected_education_level != "全部":
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.education_level == selected_education_level
            ]

        # 出生日期区间筛选
        if birth_start:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.birth_date and militia.birth_date >= birth_start
            ]

        if birth_end:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.birth_date and militia.birth_date <= birth_end
            ]

        # 入伍时间区间筛选
        if enlist_start:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.enlist_date and militia.enlist_date >= enlist_start
            ]

        if enlist_end:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.enlist_date and militia.enlist_date <= enlist_end
            ]

        return filtered_militias

    def _render_militias_table(self, militias: List[Militia], total_count: int = None):
        """渲染民兵数据表格"""
        if not militias:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        # 准备DataFrame数据
        df_data = []
        for idx, militia in enumerate(militias):
            birth_str = (
                militia.birth_date.strftime("%Y-%m-%d") if militia.birth_date else ""
            )
            enlist_str = (
                militia.enlist_date.strftime("%Y-%m-%d") if militia.enlist_date else ""
            )

            df_data.append(
                {
                    "选择": False,  # 新增选择列
                    "序号": idx + 1,
                    "姓名": militia.name,
                    "部职别": militia.position or "",
                    "性别": militia.gender or "",
                    "政治面貌": militia.political_status or "",
                    "文化程度": militia.education_level or "",
                    "是否退伍军人": "是" if militia.is_veteran else "否",
                    "是否参加军事训练": "是" if militia.has_military_training else "否",
                    "是否专业对口": "是" if militia.is_professional_match else "否",
                    "工作单位": militia.unit or "",
                    "联系电话": militia.contact or "",
                    "ID": militia.id,  # 隐藏列，用于操作
                }
            )

        # 创建DataFrame
        df = pd.DataFrame(df_data)

        # 为data_editor创建一个唯一的key，当需要重置时会改变
        editor_key = mk(
            self.key_prefix, f"table_{st.session_state.get('table_reset_counter', 0)}"
        )

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df[
                [
                    "选择",
                    "序号",
                    "姓名",
                    "部职别",
                    "性别",
                    "政治面貌",
                    "文化程度",
                    "是否退伍军人",
                    "是否参加军事训练",
                    "是否专业对口",
                    "工作单位",
                    "联系电话",
                ]
            ],  # 不显示ID列
            use_container_width=True,
            hide_index=True,
            height=400,
            key=editor_key,
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择此行进行操作",
                    default=False,
                ),
                "序号": st.column_config.NumberColumn(
                    "序号",
                    help="序号",
                    disabled=True,
                ),
                "姓名": st.column_config.TextColumn(
                    "姓名",
                    help="民兵姓名",
                    disabled=True,
                ),
                "部职别": st.column_config.TextColumn(
                    "部职别",
                    help="部职别",
                    disabled=True,
                ),
                "性别": st.column_config.TextColumn(
                    "性别",
                    help="性别",
                    disabled=True,
                ),
                "政治面貌": st.column_config.TextColumn(
                    "政治面貌",
                    help="政治面貌",
                    disabled=True,
                ),
                "文化程度": st.column_config.TextColumn(
                    "文化程度",
                    help="文化程度",
                    disabled=True,
                ),
                "是否退伍军人": st.column_config.TextColumn(
                    "退伍军人",
                    help="是否退伍军人",
                    disabled=True,
                ),
                "是否参加军事训练": st.column_config.TextColumn(
                    "军事训练",
                    help="是否参加军事训练",
                    disabled=True,
                ),
                "是否专业对口": st.column_config.TextColumn(
                    "专业对口",
                    help="是否专业对口",
                    disabled=True,
                ),
                "工作单位": st.column_config.TextColumn(
                    "工作单位",
                    help="工作单位",
                    disabled=True,
                ),
                "联系电话": st.column_config.TextColumn(
                    "联系电话",
                    help="联系电话",
                    disabled=True,
                ),
            },
            disabled=[
                "序号",
                "姓名",
                "部职别",
                "性别",
                "政治面貌",
                "文化程度",
                "是否退伍军人",
                "是否参加军事训练",
                "是否专业对口",
                "工作单位",
                "联系电话",
            ],
        )

        # 获取选中的行
        selected_rows = edited_df[edited_df["选择"] == True]
        selected_militia_ids = []

        if not selected_rows.empty:
            # 根据序号找到对应的militia ID
            for _, row in selected_rows.iterrows():
                序号 = row["序号"]
                if 序号 <= len(militias):
                    militia = militias[序号 - 1]  # 序号从1开始，索引从0开始
                    selected_militia_ids.append(militia.id)

        # 更新session state
        st.session_state.selected_militias = selected_militia_ids

        # 在表格下方新增分隔线
        if militias:
            st.markdown("---")

        # 显示选择状态
        if st.session_state.selected_militias:
            selected_count = len(st.session_state.selected_militias)
            selected_names = []
            for militia_id in st.session_state.selected_militias:
                militia = next((m for m in militias if m.id == militia_id), None)
                if militia:
                    selected_names.append(militia.name)

        # 统一的操作按钮行
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增",
                type="primary",
                key=mk(self.key_prefix, "add_btn_table"),
                width="stretch",
            ):
                self._show_add_dialog()

        with col2:
            # 查看按钮
            can_view = len(st.session_state.selected_militias) == 1
            if can_view:
                view_militia_id = st.session_state.selected_militias[0]
                if st.button(
                    "👁️ 查看",
                    key=mk(self.key_prefix, "view_btn_table"),
                    help="查看选中的民兵详情",
                    width="stretch",
                ):
                    self._show_view_dialog(view_militia_id)
            else:
                help_text = "请选择一个民兵进行查看"
                st.button(
                    "👁️ 查看",
                    disabled=True,
                    key=mk(self.key_prefix, "view_btn_table_disabled"),
                    help=help_text,
                    width="stretch",
                )

        with col3:
            # 编辑按钮
            can_edit = len(st.session_state.selected_militias) == 1
            if can_edit:
                edit_militia_id = st.session_state.selected_militias[0]
                if st.button(
                    "✏️ 编辑",
                    key=mk(self.key_prefix, "edit_btn_table"),
                    help="编辑选中的民兵信息",
                    width="stretch",
                ):
                    self._show_edit_dialog(edit_militia_id)
            else:
                help_text = "请选择一个民兵进行编辑"
                st.button(
                    "✏️ 编辑",
                    disabled=True,
                    key=mk(self.key_prefix, "edit_btn_table_disabled"),
                    help=help_text,
                    width="stretch",
                )

        with col4:
            has_selection = bool(st.session_state.selected_militias)
            if st.button(
                "🗑️ 删除",
                disabled=not has_selection,
                key=mk(self.key_prefix, "delete_btn_table"),
                width="stretch",
            ):
                if has_selection:
                    self._show_delete_dialog()

        with col5:
            if st.button(
                "🔄 重置", key=mk(self.key_prefix, "refresh_btn_table"), width="stretch"
            ):
                st.session_state.reset_filters = True
                st.session_state.selected_militias = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                if total_count and total_count != len(militias):
                    st.metric("筛选", len(militias), delta=f"共{total_count}")
                else:
                    st.metric("总共", len(militias))
            with col6_2:
                st.metric("已选中", len(st.session_state.selected_militias))

    @st.dialog("新增记录", width="large")
    def _show_add_dialog(self):
        """显示新增对话框"""

        # 初始化session state for form data
        if "add_form_data" not in st.session_state:
            st.session_state.add_form_data = {}

        with st.form("add_militia_form", clear_on_submit=False):
            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input(
                    "姓名*",
                    value=st.session_state.add_form_data.get("name", ""),
                    placeholder="请输入姓名",
                )
                name_error_placeholder = st.empty()

                birth_date = st.date_input(
                    "出生年月",
                    value=st.session_state.add_form_data.get("birth_date", None),
                    min_value=self.DATE_MIN_VALUE,
                )
                gender_options = ["", "男", "女"]
                gender_index = 0
                if st.session_state.add_form_data.get("gender") in gender_options:
                    gender_index = gender_options.index(
                        st.session_state.add_form_data.get("gender")
                    )
                gender = st.selectbox(
                    "性别",
                    gender_options,
                    index=gender_index,
                )
                contact = st.text_input(
                    "联系方式",
                    value=st.session_state.add_form_data.get("contact", ""),
                    placeholder="请输入联系方式",
                )
                contact_error_placeholder = st.empty()

            with col2:
                # 动态获取所有已有政治面貌，并允许用户输入新选项
                all_political_statuses = self.service.get_available_political_statuses()
                selected_political_status = st.selectbox(
                    "政治面貌",
                    all_political_statuses,
                    index=None,
                    placeholder="请选择或输入...",
                    accept_new_options=True,
                    key="add_political_status_select",
                )
                # 如果用户输入了新选项，则用新值
                if selected_political_status:
                    political_status = selected_political_status
                else:
                    political_status = None

                # 动态获取所有已有文化程度，并允许用户输入新选项
                all_education_levels = self.service.get_available_education_levels()
                education_level = st.selectbox(
                    "文化程度",
                    all_education_levels,
                    index=None,
                    placeholder="请选择或输入...",
                    accept_new_options=True,
                    key="add_education_level_select",
                )
                id_number = st.text_input(
                    "身份证号",
                    value=st.session_state.add_form_data.get("id_number", ""),
                    placeholder="请输入身份证号",
                )
                id_number_error_placeholder = st.empty()
                address = st.text_area(
                    "家庭住址",
                    value=st.session_state.add_form_data.get("address", ""),
                    placeholder="请输入家庭住址",
                    height=100,
                )

            # 军事信息
            st.subheader("🎖️ 军事信息")
            col4, col5 = st.columns(2)

            with col4:
                # 动态获取所有已有部职别，并允许用户输入新选项
                all_positions = self.service.get_available_positions()
                position = st.selectbox(
                    "部职别",
                    all_positions,
                    index=None,
                    placeholder="请选择或输入...",
                    accept_new_options=True,
                    key="add_position_select",
                )
                unit = st.text_input(
                    "所在单位",
                    value=st.session_state.add_form_data.get("unit", ""),
                    placeholder="请输入所在单位",
                )
                # 是否退伍军人
                veteran_options = ["", "是", "否"]
                veteran_index = 0
                if st.session_state.add_form_data.get("is_veteran") is not None:
                    veteran_index = veteran_options.index(
                        "是"
                        if st.session_state.add_form_data.get("is_veteran")
                        else "否"
                    )
                is_veteran_str = st.selectbox(
                    "是否退伍军人",
                    veteran_options,
                    index=veteran_index,
                )
                is_veteran = (
                    True
                    if is_veteran_str == "是"
                    else False if is_veteran_str == "否" else None
                )

                # 是否参加军事训练
                military_training_options = ["", "是", "否"]
                military_training_index = 0
                if (
                    st.session_state.add_form_data.get("has_military_training")
                    is not None
                ):
                    military_training_index = military_training_options.index(
                        "是"
                        if st.session_state.add_form_data.get("has_military_training")
                        else "否"
                    )
                has_military_training_str = st.selectbox(
                    "是否参加军事训练",
                    military_training_options,
                    index=military_training_index,
                )
                has_military_training = (
                    True
                    if has_military_training_str == "是"
                    else False if has_military_training_str == "否" else None
                )

            with col5:
                enlist_date = st.date_input(
                    "入伍时间",
                    value=st.session_state.add_form_data.get("enlist_date", None),
                    min_value=self.DATE_MIN_VALUE,
                )
                service_years = st.number_input(
                    "服役年限",
                    value=st.session_state.add_form_data.get("service_years", 0),
                    min_value=0,
                    max_value=50,
                    step=1,
                )
                service_years_error_placeholder = st.empty()
                professional_match_options = ["", "是", "否"]
                professional_match_index = 0
                if (
                    st.session_state.add_form_data.get("is_professional_match")
                    is not None
                ):
                    professional_match_index = professional_match_options.index(
                        "是"
                        if st.session_state.add_form_data.get("is_professional_match")
                        else "否"
                    )
                is_professional_match_str = st.selectbox(
                    "是否专业对口",
                    professional_match_options,
                    index=professional_match_index,
                )
                is_professional_match = (
                    True
                    if is_professional_match_str == "是"
                    else False if is_professional_match_str == "否" else None
                )

            # 详细信息
            st.subheader("📝 详细信息")
            specialty = st.text_area(
                "专业特长",
                value=st.session_state.add_form_data.get("specialty", ""),
                placeholder="请输入专业特长",
            )
            training_record = st.text_area(
                "训练记录",
                value=st.session_state.add_form_data.get("training_record", ""),
                placeholder="请输入训练记录",
            )

            # 照片上传
            st.subheader("照片上传")
            uploaded_file = st.file_uploader(
                "选择照片",
                type=["jpg", "jpeg", "png"],
                help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
            )

            # 提交按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button(
                    "✅ 保存", type="primary", use_container_width=True
                ):
                    try:
                        militia_data = {
                            "name": name,
                            "birth_date": birth_date,
                            "id_number": id_number if id_number.strip() else None,
                            "gender": gender if gender else None,
                            "political_status": (
                                political_status if political_status else None
                            ),
                            "education_level": (
                                education_level if education_level else None
                            ),
                            "is_veteran": is_veteran,
                            "has_military_training": has_military_training,
                            "is_professional_match": is_professional_match,
                            "position": position if position else None,
                            "unit": unit if unit.strip() else None,
                            "contact": contact if contact.strip() else None,
                            "address": address if address.strip() else None,
                            "enlist_date": enlist_date,
                            "service_years": (
                                service_years if service_years > 0 else None
                            ),
                            "specialty": specialty if specialty.strip() else None,
                            "training_record": (
                                training_record if training_record.strip() else None
                            ),
                        }

                        validation_errors = self.service.validate_militia_data(
                            militia_data
                        )

                        # 清空所有错误占位符
                        name_error_placeholder.empty()
                        id_number_error_placeholder.empty()
                        contact_error_placeholder.empty()
                        service_years_error_placeholder.empty()

                        # 按字段显示错误（仅有错误时显示）
                        if validation_errors:
                            if "name" in validation_errors:
                                name_error_placeholder.error(
                                    f"❌ {validation_errors['name']}"
                                )
                            if "id_number" in validation_errors:
                                id_number_error_placeholder.error(
                                    f"❌ {validation_errors['id_number']}"
                                )
                            if "contact" in validation_errors:
                                contact_error_placeholder.error(
                                    f"❌ {validation_errors['contact']}"
                                )
                            if "service_years" in validation_errors:
                                service_years_error_placeholder.error(
                                    f"❌ {validation_errors['service_years']}"
                                )

                            error_count = sum(
                                1 for v in validation_errors.values() if v
                            )
                            st.toast(
                                f"发现 {error_count} 个验证错误，请检查表单",
                                icon="⚠️",
                            )

                            st.session_state.add_form_data = {
                                "name": name,
                                "birth_date": birth_date,
                                "id_number": id_number,
                                "gender": gender,
                                "political_status": political_status,
                                "education_level": education_level,
                                "is_veteran": is_veteran,
                                "has_military_training": has_military_training,
                                "is_professional_match": is_professional_match,
                                "position": position,
                                "unit": unit,
                                "contact": contact,
                                "address": address,
                                "enlist_date": enlist_date,
                                "service_years": service_years,
                                "specialty": specialty,
                                "training_record": training_record,
                            }
                            validation_passed = False
                        else:
                            validation_passed = True
                            if uploaded_file:
                                photo_path = self.service.save_uploaded_photo(
                                    uploaded_file
                                )
                                militia_data["photo"] = photo_path
                                st.image(photo_path, caption="照片预览", width=200)
                                st.success("照片上传成功")
                            new_militia = self.service.create_militia(militia_data)
                            st.success(f"✅ 基干民兵 {new_militia.name} 新增成功！")
                            st.toast(
                                f"🎉 {new_militia.name} 已成功新增到系统", icon="✅"
                            )
                            st.session_state.add_form_data = {}
                            st.rerun()
                    except Exception as e:
                        validation_passed = False
                        st.error(f"❌ 新增失败: {str(e)}")
                        st.toast(f"新增失败: {str(e)}", icon="❌")

            with col2:
                if st.form_submit_button("❌ 取消", use_container_width=True):
                    # 清除表单数据
                    st.session_state.add_form_data = {}
                    st.rerun()

    @st.dialog("查看记录", width="large")
    def _show_view_dialog(self, militia_id: int):
        """显示查看对话框"""
        try:
            militia = self.service.get_militia_by_id(militia_id)
            if not militia:
                st.error("未找到该民兵信息")
                return

            # 基本信息（两列）
            st.markdown("### 📋 基本信息")
            col1, col2 = st.columns(2)
            with col1:
                st.text_input("姓名", value=militia.name, disabled=True)
                birth_str = (
                    militia.birth_date.strftime("%Y年%m月%d日")
                    if militia.birth_date
                    else ""
                )
                st.text_input("出生年月", value=birth_str, disabled=True)
                st.text_input("性别", value=militia.gender or "", disabled=True)
                st.text_input("联系方式", value=militia.contact or "", disabled=True)
            with col2:
                st.text_input(
                    "政治面貌", value=militia.political_status or "", disabled=True
                )
                st.text_input(
                    "文化程度", value=militia.education_level or "", disabled=True
                )
                st.text_input("身份证号", value=militia.id_number or "", disabled=True)
                st.text_area(
                    "家庭住址", value=militia.address or "", disabled=True, height=100
                )

            st.markdown("---")

            # 军事信息（两列）
            st.markdown("### 🎖️ 军事信息")
            col4, col5 = st.columns(2)
            with col4:
                st.text_input("部职别", value=militia.position or "", disabled=True)
                st.text_input("所在单位", value=militia.unit or "", disabled=True)
                st.selectbox(
                    "是否退伍军人",
                    ["", "是", "否"],
                    index=(
                        1
                        if militia.is_veteran
                        else 2 if militia.is_veteran is not None else 0
                    ),
                    disabled=True,
                )
                st.selectbox(
                    "是否参加军事训练",
                    ["", "是", "否"],
                    index=(
                        1
                        if militia.has_military_training
                        else 2 if militia.has_military_training is not None else 0
                    ),
                    disabled=True,
                )
            with col5:
                enlist_str = (
                    militia.enlist_date.strftime("%Y年%m月%d日")
                    if militia.enlist_date
                    else ""
                )
                st.text_input("入伍时间", value=enlist_str, disabled=True)
                st.text_input(
                    "服役年限", value=f"{militia.service_years or 0}年", disabled=True
                )
                st.selectbox(
                    "是否专业对口",
                    ["", "是", "否"],
                    index=(
                        1
                        if militia.is_professional_match
                        else 2 if militia.is_professional_match is not None else 0
                    ),
                    disabled=True,
                )

            st.markdown("---")

            # 详细信息（两列）
            st.markdown("### 📝 详细信息")
            st.text_area(
                "专业特长", value=militia.specialty or "", disabled=True, height=120
            )
            st.text_area(
                "训练记录",
                value=militia.training_record or "",
                disabled=True,
                height=120,
            )

            # 照片显示
            if militia.photo:
                st.markdown("---")
                st.markdown("### 📷 照片信息")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    try:
                        st.image(
                            militia.photo, caption=f"{militia.name}的照片", width=300
                        )
                    except Exception:
                        st.warning("照片文件不存在或已被移动")

            # 操作按钮
            st.markdown("---")
            if st.button("❌ 取消", use_container_width=True):
                st.rerun()

        except Exception as e:
            st.error(f"加载民兵信息时发生错误: {str(e)}")

    @st.dialog("编辑记录", width="large")
    def _show_edit_dialog(self, militia_id: int):
        """显示编辑对话框"""
        try:
            militia = self.service.get_militia_by_id(militia_id)
            if not militia:
                st.error("未找到该民兵信息")
                return

            # 每次打开编辑对话框都重置表单数据，确保显示最新的数据库数据
            edit_form_key = f"edit_form_data_{militia_id}"
            # 检查是否是新打开的对话框
            dialog_open_key = f"edit_dialog_open_{militia_id}"
            if dialog_open_key not in st.session_state:
                # 第一次打开对话框，清除任何之前的表单数据
                st.session_state[edit_form_key] = {}
                st.session_state[dialog_open_key] = True

            # 初始化session state
            if edit_form_key not in st.session_state:
                st.session_state[edit_form_key] = {}

            with st.form("edit_militia_form"):
                # 基本信息（两列）
                st.subheader("📋 基本信息")
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input(
                        "姓名*",
                        value=st.session_state[edit_form_key].get("name", militia.name),
                    )
                    name_error_placeholder = st.empty()
                    birth_date = st.date_input(
                        "出生年月",
                        value=militia.birth_date,
                        min_value=self.DATE_MIN_VALUE,
                    )
                    gender_options = ["", "男", "女"]
                    gender_index = (
                        gender_options.index(militia.gender)
                        if militia.gender in gender_options
                        else 0
                    )
                    gender = st.selectbox("性别", gender_options, index=gender_index)
                    contact = st.text_input(
                        "联系方式",
                        value=st.session_state[edit_form_key].get(
                            "contact", militia.contact or ""
                        ),
                    )
                    contact_error_placeholder = st.empty()
                with col2:
                    # 动态获取所有已有政治面貌，并允许用户输入新选项
                    all_political_statuses = (
                        self.service.get_available_political_statuses()
                    )
                    current_status = st.session_state[edit_form_key].get(
                        "political_status", militia.political_status or ""
                    )
                    if current_status and current_status not in all_political_statuses:
                        all_political_statuses.append(current_status)
                    selected_political_status = st.selectbox(
                        "政治面貌",
                        all_political_statuses,
                        index=(
                            all_political_statuses.index(current_status)
                            if current_status in all_political_statuses
                            else None
                        ),
                        placeholder="请选择或输入...",
                        accept_new_options=True,
                        key=f"edit_political_status_select_{militia_id}",
                    )
                    # 如果用户输入了新选项，则用新值
                    if selected_political_status:
                        political_status = selected_political_status
                    else:
                        political_status = None

                    # 动态获取所有已有文化程度，并允许用户输入新选项
                    all_education_levels = self.service.get_available_education_levels()
                    current_education = st.session_state[edit_form_key].get(
                        "education_level", militia.education_level or ""
                    )
                    if (
                        current_education
                        and current_education not in all_education_levels
                    ):
                        all_education_levels.append(current_education)
                    education_level = st.selectbox(
                        "文化程度",
                        all_education_levels,
                        index=(
                            all_education_levels.index(current_education)
                            if current_education in all_education_levels
                            else None
                        ),
                        placeholder="请选择或输入...",
                        accept_new_options=True,
                        key=f"edit_education_level_select_{militia_id}",
                    )

                    id_number = st.text_input(
                        "身份证号",
                        value=st.session_state[edit_form_key].get(
                            "id_number", militia.id_number or ""
                        ),
                    )
                    id_number_error_placeholder = st.empty()
                    address = st.text_area(
                        "家庭住址", value=militia.address or "", height=100
                    )

                # 军事信息（两列）
                st.subheader("🎖️ 军事信息")
                col4, col5 = st.columns(2)
                with col4:
                    # 动态获取所有已有部职别，并允许用户输入新选项
                    all_positions = self.service.get_available_positions()
                    current_position = st.session_state[edit_form_key].get(
                        "position", militia.position or ""
                    )
                    if current_position and current_position not in all_positions:
                        all_positions.append(current_position)
                    position = st.selectbox(
                        "部职别",
                        all_positions,
                        index=(
                            all_positions.index(current_position)
                            if current_position in all_positions
                            else None
                        ),
                        placeholder="请选择或输入...",
                        accept_new_options=True,
                        key=f"edit_position_select_{militia_id}",
                    )
                    unit = st.text_input("所在单位", value=militia.unit or "")
                    # 是否退伍军人
                    veteran_options = ["", "是", "否"]
                    veteran_index = (
                        1
                        if militia.is_veteran
                        else 2 if militia.is_veteran is not None else 0
                    )
                    is_veteran_str = st.selectbox(
                        "是否退伍军人",
                        veteran_options,
                        index=veteran_index,
                    )
                    is_veteran = (
                        True
                        if is_veteran_str == "是"
                        else False if is_veteran_str == "否" else None
                    )

                    # 是否专业对口
                    professional_match_options = ["", "是", "否"]
                    professional_match_index = (
                        1
                        if militia.is_professional_match
                        else 2 if militia.is_professional_match is not None else 0
                    )
                    is_professional_match_str = st.selectbox(
                        "是否专业对口",
                        professional_match_options,
                        index=professional_match_index,
                    )
                    is_professional_match = (
                        True
                        if is_professional_match_str == "是"
                        else False if is_professional_match_str == "否" else None
                    )
                with col5:
                    enlist_date = st.date_input(
                        "入伍时间",
                        value=militia.enlist_date,
                        min_value=self.DATE_MIN_VALUE,
                    )
                    service_years = st.number_input(
                        "服役年限",
                        min_value=0,
                        max_value=50,
                        step=1,
                        value=st.session_state[edit_form_key].get(
                            "service_years", militia.service_years or 0
                        ),
                    )
                    service_years_error_placeholder = st.empty()
                    # 是否参加军事训练
                    military_training_options = ["", "是", "否"]
                    military_training_index = (
                        1
                        if militia.has_military_training
                        else 2 if militia.has_military_training is not None else 0
                    )
                    has_military_training_str = st.selectbox(
                        "是否参加军事训练",
                        military_training_options,
                        index=military_training_index,
                    )
                    has_military_training = (
                        True
                        if has_military_training_str == "是"
                        else False if has_military_training_str == "否" else None
                    )

                # 详细信息（两列）
                st.subheader("📝 详细信息")
                col1, col2 = st.columns(2)
                specialty = st.text_area("专业特长", value=militia.specialty or "")
                training_record = st.text_area(
                    "训练记录", value=militia.training_record or ""
                )

                # 照片管理
                st.subheader("照片管理")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    if militia.photo and os.path.exists(militia.photo):
                        st.image(militia.photo, caption="当前照片", width=300)
                    else:
                        st.info("暂无照片")
                uploaded_file = st.file_uploader(
                    "更换照片",
                    type=["jpg", "jpeg", "png"],
                    help="选择新照片替换当前照片，支持JPG、JPEG、PNG格式",
                )
                new_photo_path = militia.photo
                if uploaded_file:
                    try:
                        col1, col2, col3 = st.columns([1, 2, 1])
                        with col2:
                            new_photo_path = self.service.save_uploaded_photo(
                                uploaded_file, militia.id
                            )
                            st.image(new_photo_path, caption="新照片预览", width=300)
                            st.success("新照片已准备保存")
                    except Exception as e:
                        st.error(f"照片上传失败: {str(e)}")

                # 操作按钮
                col1, col2 = st.columns(2)

                with col1:
                    if st.form_submit_button(
                        "✅ 保存", type="primary", use_container_width=True
                    ):
                        try:
                            # 清除之前的错误
                            st.session_state.edit_form_errors = []

                            # 准备更新数据
                            militia_data = {
                                "name": name,
                                "photo": new_photo_path,
                                "birth_date": birth_date,
                                "id_number": (
                                    id_number
                                    if isinstance(id_number, str) and id_number.strip()
                                    else None
                                ),
                                "gender": gender if gender else None,
                                "political_status": (
                                    political_status if political_status else None
                                ),
                                "education_level": (
                                    education_level if education_level else None
                                ),
                                "is_veteran": is_veteran,
                                "has_military_training": has_military_training,
                                "is_professional_match": is_professional_match,
                                "position": position if position else None,
                                "unit": (
                                    unit
                                    if isinstance(unit, str) and unit.strip()
                                    else None
                                ),
                                "contact": (
                                    contact
                                    if isinstance(contact, str) and contact.strip()
                                    else None
                                ),
                                "address": (
                                    address
                                    if isinstance(address, str) and address.strip()
                                    else None
                                ),
                                "enlist_date": enlist_date,
                                "service_years": (
                                    service_years
                                    if isinstance(service_years, int)
                                    and service_years > 0
                                    else None
                                ),
                                "specialty": (
                                    specialty
                                    if isinstance(specialty, str) and specialty.strip()
                                    else None
                                ),
                                "training_record": (
                                    training_record
                                    if isinstance(training_record, str)
                                    and training_record.strip()
                                    else None
                                ),
                            }

                            # 验证数据
                            validation_errors = self.service.validate_militia_data(
                                militia_data
                            )

                            # 清除之前的错误信息
                            name_error_placeholder.empty()
                            id_number_error_placeholder.empty()
                            contact_error_placeholder.empty()
                            service_years_error_placeholder.empty()

                            if validation_errors:
                                # 显示字段级错误信息
                                if "name" in validation_errors:
                                    name_error_placeholder.error(
                                        f"❌ {validation_errors['name']}"
                                    )
                                if "id_number" in validation_errors:
                                    id_number_error_placeholder.error(
                                        f"❌ {validation_errors['id_number']}"
                                    )
                                if "contact" in validation_errors:
                                    contact_error_placeholder.error(
                                        f"❌ {validation_errors['contact']}"
                                    )
                                if "service_years" in validation_errors:
                                    service_years_error_placeholder.error(
                                        f"❌ {validation_errors['service_years']}"
                                    )

                                # 使用toast显示总体提示
                                error_count = len(validation_errors)
                                st.toast(
                                    f"发现 {error_count} 个验证错误，请检查表单：{validation_errors}",
                                    icon="⚠️",
                                )

                                # 保存当前表单数据到session state
                                st.session_state[edit_form_key] = {
                                    "name": name,
                                    "id_number": id_number,
                                    "contact": contact,
                                    "service_years": service_years,
                                }

                                # 不要return，确保按钮能够渲染
                                validation_passed = False

                            else:
                                # 验证通过，清除表单数据并更新数据
                                validation_passed = True
                                st.session_state[edit_form_key] = {}
                                dialog_open_key = f"edit_dialog_open_{militia_id}"
                                if dialog_open_key in st.session_state:
                                    del st.session_state[
                                        dialog_open_key
                                    ]  # 清除对话框打开标记
                                updated_militia = self.service.update_militia(
                                    militia.id, militia_data
                                )
                                st.success(f"✅ {updated_militia.name} 信息更新成功！")
                                st.toast(
                                    f"🎉 {updated_militia.name} 信息已成功更新",
                                    icon="✅",
                                )
                                st.rerun()

                        except Exception as e:
                            validation_passed = False
                            st.error(f"❌ 更新失败: {str(e)}")

                with col2:
                    if st.form_submit_button("❌ 取消", use_container_width=True):
                        # 清除表单数据和对话框打开标记
                        st.session_state[edit_form_key] = {}
                        dialog_open_key = f"edit_dialog_open_{militia_id}"
                        if dialog_open_key in st.session_state:
                            del st.session_state[dialog_open_key]  # 清除对话框打开标记
                        st.rerun()

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_militias

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.warning(f"确定要删除选中的 {len(selected_ids)} 条记录吗？此操作不可恢复！")
        st.markdown("")

        try:
            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ 确认删除", type="primary", use_container_width=True):
                    try:
                        deleted_count = self.service.delete_militias_batch(selected_ids)
                        if deleted_count > 0:
                            st.success(f"✅ 已删除 {deleted_count} 条记录")
                            st.session_state.selected_militias = []
                            # 重置表格计数器，强制重新渲染data_editor
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()
                        else:
                            st.error("❌ 删除失败，请重试")
                    except Exception as e:
                        st.error(f"❌ 批量删除失败: {str(e)}")

            with col2:
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")
