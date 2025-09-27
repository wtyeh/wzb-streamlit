"""
专武干部管理页面 - 使用分层架构
"""

import os
from datetime import date, datetime
from typing import List

import pandas as pd
import streamlit as st

from ..models.officer import Officer
from ..services.officer_service import officer_service
from ..utils.key_helpers import mk
from ..validators.officer_validator import validate_officer_data_with_pydantic

# 移除 config_utils 的 get_position_options，改用数据库获取


class OfficerManagementPage:
    """专武干部管理页面"""

    BIRTH_DATE_MIN_VALUE = datetime(1900, 1, 1).date()
    WORK_START_DATE_MIN_VALUE = datetime(1930, 1, 1).date()

    def __init__(self):
        self.service = officer_service
        self.key_prefix = "officer_mgmt"
        # 初始化session state
        if "selected_officers" not in st.session_state:
            st.session_state.selected_officers = []

    def render(self):
        """渲染页面"""
        st.subheader("专武干部管理")

        try:
            # 加载数据
            officers = self.service.get_all_officers()

            # 数据表格
            if officers:
                # 应用筛选条件
                filtered_officers = self._apply_filters(officers)
                self._render_officers_table(filtered_officers, len(officers))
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
                st.session_state.selected_officers = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总人数", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _apply_filters(self, officers: List[Officer]) -> List[Officer]:
        """应用筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        # 初始化筛选结果
        filtered_officers = officers.copy()
        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2 = st.columns([1, 1])

            with col1:
                # 关键字筛选
                keyword = st.text_input(
                    "关键字搜索",
                    placeholder="输入姓名或联系方式进行搜索",
                    help="支持模糊匹配姓名和联系方式",
                    value=(
                        ""
                        if reset_filters
                        else st.session_state.get("keyword_filter", "")
                    ),
                    key="keyword_filter",
                )

                all_positions = self.service.get_available_positions()
                all_positions.sort()
                # 判断是否需要重置职务筛选
                if reset_filters:
                    st.session_state["position_filter"] = "全部"
                selected_position = st.selectbox(
                    "职务",
                    all_positions,
                    help="选择职务",
                    index=(
                        all_positions.index(
                            st.session_state.get("position_filter", "全部")
                        )
                        if st.session_state.get("position_filter", "全部")
                        in all_positions
                        else None
                    ),
                    placeholder="全部",
                    accept_new_options=True,
                    key="position_filter",
                )
                if selected_position and selected_position != "全部":
                    filtered_officers = [
                        o for o in filtered_officers if o.position == selected_position
                    ]

            with col2:
                # 出生年月区间筛选
                birth_col1, birth_col2 = st.columns(2)
                with birth_col1:
                    birth_start = st.date_input(
                        "出生 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("birth_start_filter")
                        ),
                        help="选择出生日期起始范围",
                        key="birth_start_filter",
                        min_value=self.BIRTH_DATE_MIN_VALUE,
                        max_value=date.today(),
                    )
                with birth_col2:
                    birth_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("birth_end_filter")
                        ),
                        help="选择出生日期结束范围",
                        key="birth_end_filter",
                        min_value=self.BIRTH_DATE_MIN_VALUE,
                        max_value=date.today(),
                    )

                # 任职时间区间筛选
                work_col1, work_col2 = st.columns(2)
                with work_col1:
                    work_start = st.date_input(
                        "任职 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("work_start_filter")
                        ),
                        help="选择任职日期起始范围",
                        key="work_start_filter",
                        min_value=self.WORK_START_DATE_MIN_VALUE,
                        max_value=date.today(),
                    )
                with work_col2:
                    work_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("work_end_filter")
                        ),
                        help="选择任职日期结束范围",
                        key="work_end_filter",
                        min_value=self.WORK_START_DATE_MIN_VALUE,
                        max_value=date.today(),
                    )

            # 清空筛选按钮
            if st.button("🗑️ 清空筛选", key=mk(self.key_prefix, "clear_filters")):
                filter_keys = [
                    "keyword_filter",
                    "birth_start_filter",
                    "birth_end_filter",
                    "work_start_filter",
                    "work_end_filter",
                    "position_filter",
                ]
                for k in filter_keys:
                    if k in st.session_state:
                        del st.session_state[k]
                st.session_state.reset_filters = True
                st.rerun()

        # 关键字筛选
        if keyword and keyword.strip():
            keyword_lower = keyword.strip().lower()
            filtered_officers = [
                officer
                for officer in filtered_officers
                if (officer.name and keyword_lower in officer.name.lower())
                or (officer.contact and keyword_lower in officer.contact.lower())
            ]

        # 出生年月筛选
        if birth_start:
            filtered_officers = [
                officer
                for officer in filtered_officers
                if officer.birth_date and officer.birth_date >= birth_start
            ]

        if birth_end:
            filtered_officers = [
                officer
                for officer in filtered_officers
                if officer.birth_date and officer.birth_date <= birth_end
            ]

        # 任职时间筛选
        if work_start:
            filtered_officers = [
                officer
                for officer in filtered_officers
                if officer.start_date and officer.start_date >= work_start
            ]

        if work_end:
            filtered_officers = [
                officer
                for officer in filtered_officers
                if officer.start_date and officer.start_date <= work_end
            ]

        # 显示筛选结果统计
        total_count = len(officers)
        filtered_count = len(filtered_officers)

        return filtered_officers

    def _render_officers_table(self, officers: List[Officer], total_count: int = None):
        """渲染干部数据表格"""
        if not officers:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        # 准备DataFrame数据
        df_data = []
        for idx, officer in enumerate(officers):
            birth_str = (
                officer.birth_date.strftime("%Y-%m-%d") if officer.birth_date else ""
            )
            start_str = (
                officer.start_date.strftime("%Y-%m-%d") if officer.start_date else ""
            )

            df_data.append(
                {
                    "选择": False,  # 新增选择列
                    "序号": idx + 1,
                    "姓名": officer.name,
                    "职务": officer.position or "",
                    "出生年月": birth_str,
                    "联系方式": officer.contact or "",
                    "任职时间": start_str,
                    "ID": officer.id,  # 隐藏列，用于操作
                }
            )

        df = pd.DataFrame(df_data)

        # 为data_editor创建一个唯一的key，当需要重置时会改变
        editor_key = mk(
            self.key_prefix,
            f"table_{st.session_state.get('table_reset_counter', 0)}",
        )

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df[
                [
                    "选择",
                    "序号",
                    "姓名",
                    "职务",
                    "出生年月",
                    "联系方式",
                    "任职时间",
                ]
            ],
            key=editor_key,
            use_container_width=True,
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择", help="选择要编辑或删除的记录", default=False
                ),
                "序号": st.column_config.NumberColumn("序号", disabled=True),
                "姓名": st.column_config.TextColumn("姓名", max_chars=50),
                "职务": st.column_config.TextColumn("职务", max_chars=50),
                "出生年月": st.column_config.TextColumn("出生年月", disabled=True),
                "联系方式": st.column_config.TextColumn("联系方式", max_chars=20),
                "任职时间": st.column_config.TextColumn("任职时间", disabled=True),
            },
            hide_index=True,
        )

        # 处理表格操作
        if edited_df is not None:
            # 获取选中的行
            selected_rows = edited_df[edited_df["选择"] == True]
            selected_officer_ids = []

            if not selected_rows.empty:
                # 根据序号找到对应的officer ID
                for _, row in selected_rows.iterrows():
                    序号 = row["序号"]
                    if 序号 <= len(officers):
                        officer = officers[序号 - 1]  # 序号从1开始，索引从0开始
                        selected_officer_ids.append(officer.id)

            # 更新session state
            st.session_state.selected_officers = selected_officer_ids

        # 在表格下方新增每行的查看按钮
        if officers:
            st.markdown("---")

        # 显示选择状态（已选中数量在操作区右下角展示）
        selected_count = len(st.session_state.selected_officers)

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
            can_view = selected_count == 1
            if can_view:
                view_officer_id = st.session_state.selected_officers[0]
                if st.button(
                    "👁️ 查看",
                    key=mk(self.key_prefix, "view_btn_table"),
                    help="查看选中的干部详情",
                    width="stretch",
                ):
                    self._show_view_dialog(view_officer_id)
            else:
                help_text = "请选择一个干部进行查看"
                st.button(
                    "👁️ 查看",
                    disabled=True,
                    key=mk(self.key_prefix, "view_btn_table_disabled"),
                    help=help_text,
                    width="stretch",
                )

        with col3:
            # 编辑按钮
            can_edit = selected_count == 1
            if can_edit:
                edit_officer_id = st.session_state.selected_officers[0]
                if st.button(
                    "✏️ 编辑",
                    key=mk(self.key_prefix, "edit_btn_table"),
                    help="编辑选中的干部信息",
                    width="stretch",
                ):
                    self._show_edit_dialog(edit_officer_id)
            else:
                help_text = "请选择一个干部进行编辑"
                st.button(
                    "✏️ 编辑",
                    disabled=True,
                    key=mk(self.key_prefix, "edit_btn_table_disabled"),
                    help=help_text,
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
                    self._show_delete_dialog()

        with col5:
            if st.button(
                "🔄 重置", key=mk(self.key_prefix, "refresh_btn_table"), width="stretch"
            ):
                st.session_state.reset_filters = True
                st.session_state.selected_officers = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                if total_count and total_count != len(officers):
                    st.metric("筛选", len(officers), delta=f"共{total_count}")
                else:
                    st.metric("总共", len(officers))
            with col6_2:
                st.metric("已选中", selected_count)

    @st.dialog("新增记录", width="large")
    def _show_add_dialog(self):
        """显示新增对话框"""
        # 初始化session state for form data
        if "add_officer_form_data" not in st.session_state:
            st.session_state.add_officer_form_data = {}

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "姓名*",
                value=st.session_state.add_officer_form_data.get("name", ""),
                placeholder="请输入姓名",
            )
            name_error_placeholder = st.empty()

            birth_date = st.date_input(
                "出生年月",
                value=st.session_state.add_officer_form_data.get(
                    "birth_date", self.BIRTH_DATE_MIN_VALUE
                ),
                min_value=self.BIRTH_DATE_MIN_VALUE,
                max_value=date.today(),
                help="请选择出生年月",
            )
            birth_date_error_placeholder = st.empty()

        with col2:
            contact = st.text_input(
                "联系方式",
                value=st.session_state.add_officer_form_data.get("contact", ""),
                placeholder="请输入联系方式",
            )
            contact_error_placeholder = st.empty()

            start_date = st.date_input(
                "任职时间",
                value=st.session_state.add_officer_form_data.get(
                    "start_date", self.WORK_START_DATE_MIN_VALUE
                ),
                min_value=self.WORK_START_DATE_MIN_VALUE,
                max_value=date.today(),
                help="请选择任职时间",
            )

        start_date_error_placeholder = st.empty()
        # 获取所有已存在职务
        all_positions = self.service.get_available_positions()
        all_positions.sort()
        position = st.selectbox(
            "职务",
            all_positions,
            index=None,
            placeholder="请选择或输入...",
            accept_new_options=True,
        )

        service_experience = st.text_area(
            "服役经历",
            value=st.session_state.add_officer_form_data.get("service_experience", ""),
            placeholder="请输入服役经历",
        )
        training = st.text_area(
            "培训情况",
            value=st.session_state.add_officer_form_data.get("training", ""),
            placeholder="请输入培训情况",
        )
        qualification = st.text_area(
            "资格认证情况",
            value=st.session_state.add_officer_form_data.get("qualification", ""),
            placeholder="请输入资格认证情况",
        )

        st.subheader("照片上传")
        uploaded_file = st.file_uploader(
            "选择照片",
            type=["jpg", "jpeg", "png"],
            help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
        )

        col_submit1, col_submit2 = st.columns([1, 1])
        with col_submit1:
            if st.button("✅ 保存", type="primary", width="stretch"):
                # 清除之前的错误信息
                name_error_placeholder.empty()
                contact_error_placeholder.empty()
                birth_date_error_placeholder.empty()
                start_date_error_placeholder.empty()

                officer_data = {
                    "name": name,
                    "birth_date": birth_date,
                    "position": position if position else None,
                    "contact": contact if contact.strip() else None,
                    "start_date": start_date,
                    "service_experience": (
                        service_experience if service_experience.strip() else None
                    ),
                    "training": training if training.strip() else None,
                    "qualification": (qualification if qualification.strip() else None),
                }

                validated_data, validation_errors = validate_officer_data_with_pydantic(
                    officer_data
                )

                if validation_errors:
                    for field_name, error_msg in validation_errors.items():
                        if field_name == "name":
                            name_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "contact":
                            contact_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "birth_date":
                            birth_date_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "start_date":
                            start_date_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "position":
                            st.error(f"❌ 职务：{error_msg}")
                        else:
                            st.error(f"❌ {error_msg}")

                    error_count = len(validation_errors)
                    st.toast(f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️")
                    st.session_state.add_officer_form_data = {
                        "name": name,
                        "birth_date": birth_date,
                        "position": position,
                        "contact": contact,
                        "start_date": start_date,
                        "service_experience": service_experience,
                        "training": training,
                        "qualification": qualification,
                    }
                    return

                try:
                    if uploaded_file:
                        photo_path = self.service.save_uploaded_photo(uploaded_file)
                        officer_data["photo"] = photo_path
                        st.image(photo_path, caption="照片预览", width=200)
                        st.success("照片上传成功")

                    new_officer = self.service.create_officer(officer_data)
                    st.success(f"✅ 专武干部 {new_officer.name} 新增成功！")
                    st.toast(f"🎉 {new_officer.name} 已成功新增到系统", icon="✅")
                    st.session_state.add_officer_form_data = {}
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ 新增失败: {str(e)}")
                    st.toast(f"新增失败: {str(e)}", icon="❌")

        with col_submit2:
            if st.button("❌ 取消", width="stretch"):
                st.session_state.add_officer_form_data = {}
                st.rerun()

    @st.dialog("查看记录", width="large")
    def _show_view_dialog(self, officer_id: int):
        """显示查看对话框"""
        try:
            officer = self.service.get_officer_by_id(officer_id)
            if not officer:
                st.error("未找到该干部信息")
                return

            col1, col2 = st.columns(2)

            with col1:
                st.text_input("姓名", value=officer.name, disabled=True)
                birth_str = (
                    officer.birth_date.strftime("%Y年%m月%d日")
                    if officer.birth_date
                    else ""
                )
                st.text_input("出生年月", value=birth_str, disabled=True)

            with col2:
                st.text_input("联系方式", value=officer.contact or "", disabled=True)

                start_str = (
                    officer.start_date.strftime("%Y年%m月%d日")
                    if officer.start_date
                    else ""
                )
                st.text_input("任职时间", value=start_str, disabled=True)

            st.text_input("职务", value=officer.position or "", disabled=True)

            st.text_area(
                "服役经历",
                value=officer.service_experience or "",
                disabled=True,
                height=120,
            )
            st.text_area(
                "培训情况", value=officer.training or "", disabled=True, height=120
            )

            st.text_area(
                "资格认证情况",
                value=officer.qualification or "",
                disabled=True,
                height=120,
            )

            # 照片显示
            if officer.photo:
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    try:
                        st.image(
                            officer.photo, caption=f"{officer.name}的照片", width=300
                        )
                    except Exception:
                        st.warning("照片文件不存在或已被移动")

            col1, col2 = st.columns(2)

            with col1:
                created_str = (
                    officer.created_at.strftime("%Y年%m月%d日 %H:%M:%S")
                    if officer.created_at
                    else ""
                )
                st.text_input("创建时间", value=created_str, disabled=True)

            with col2:
                updated_str = (
                    officer.updated_at.strftime("%Y年%m月%d日 %H:%M:%S")
                    if officer.updated_at
                    else ""
                )
                st.text_input("更新时间", value=updated_str, disabled=True)

            # 操作按钮
            st.markdown("---")
            if st.button("❌ 取消", width="stretch"):
                st.rerun()

        except Exception as e:
            st.error(f"加载干部信息时发生错误: {str(e)}")

    @st.dialog("编辑记录", width="large")
    def _show_edit_dialog(self, officer_id: int):
        """显示编辑对话框"""
        try:
            officer = self.service.get_officer_by_id(officer_id)
            if not officer:
                st.error("未找到该干部信息")
                return

            # 每次打开编辑对话框都重置表单数据，确保显示最新的数据库数据
            edit_form_key = f"edit_officer_form_data_{officer_id}"
            # 检查是否是新打开的对话框
            dialog_open_key = f"edit_officer_dialog_open_{officer_id}"
            if dialog_open_key not in st.session_state:
                # 第一次打开对话框，清除任何之前的表单数据
                st.session_state[edit_form_key] = {}
                st.session_state[dialog_open_key] = True

            # 初始化session state
            if edit_form_key not in st.session_state:
                st.session_state[edit_form_key] = {}

            with st.form("edit_officer_form"):
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名*",
                        value=st.session_state[edit_form_key].get("name", officer.name),
                    )
                    name_error_placeholder = st.empty()  # 错误占位符

                    birth_date = st.date_input(
                        "出生年月",
                        value=(
                            officer.birth_date
                            if officer.birth_date
                            else self.BIRTH_DATE_MIN_VALUE
                        ),
                        min_value=self.BIRTH_DATE_MIN_VALUE,
                        max_value=date.today(),
                        help="请选择出生年月",
                    )
                    birth_date_error_placeholder = st.empty()  # 错误占位符
                # 获取所有已存在职务
                all_positions = self.service.get_available_positions()
                all_positions.sort()
                # 获取当前编辑对象的职务，优先 session_state，其次 officer.position
                current_position = st.session_state[edit_form_key].get(
                    "position", officer.position or ""
                )
                position = st.selectbox(
                    "职务",
                    all_positions,
                    index=(
                        all_positions.index(current_position)
                        if current_position in all_positions
                        else None
                    ),
                    placeholder="请选择或输入...",
                    accept_new_options=True,
                )

                with col2:
                    contact = st.text_input(
                        "联系方式",
                        value=st.session_state[edit_form_key].get(
                            "contact", officer.contact or ""
                        ),
                    )
                    contact_error_placeholder = st.empty()  # 错误占位符

                    start_date = st.date_input(
                        "任职时间",
                        value=(
                            officer.start_date
                            if officer.start_date
                            else self.WORK_START_DATE_MIN_VALUE
                        ),
                        min_value=self.WORK_START_DATE_MIN_VALUE,
                        max_value=date.today(),
                        help="请选择任职时间",
                    )
                    start_date_error_placeholder = st.empty()  # 错误占位符

                # 详细信息
                service_experience = st.text_area(
                    "服役经历", value=officer.service_experience or ""
                )
                training = st.text_area("培训情况", value=officer.training or "")
                qualification = st.text_area(
                    "资格认证情况", value=officer.qualification or ""
                )

                # 照片管理
                st.subheader("照片管理")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    abs_photo_path = (
                        os.path.join(
                            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                            officer.photo,
                        )
                        if officer.photo
                        else None
                    )
                    if (
                        officer.photo
                        and abs_photo_path
                        and os.path.exists(abs_photo_path)
                    ):
                        st.image(abs_photo_path, caption="当前照片", width=300)
                    else:
                        st.info("暂无照片")

                uploaded_file = st.file_uploader(
                    "更换照片",
                    type=["jpg", "jpeg", "png"],
                    help="选择新照片替换当前照片，支持JPG、JPEG、PNG格式",
                )
                new_photo_path = officer.photo

                if uploaded_file:
                    try:
                        new_photo_path = self.service.save_uploaded_photo(
                            uploaded_file, officer.id
                        )
                        st.image(new_photo_path, caption="新照片预览", width=200)
                        st.success("新照片已准备保存")
                    except Exception as e:
                        st.error(f"照片上传失败: {str(e)}")

                # 操作按钮
                col1, col2 = st.columns(2)

                with col1:
                    if st.form_submit_button(
                        "✅ 保存", type="primary", width="stretch"
                    ):
                        # 更新会话状态
                        st.session_state[edit_form_key]["name"] = name
                        st.session_state[edit_form_key]["contact"] = contact

                        # 清除之前的错误
                        name_error_placeholder.empty()
                        contact_error_placeholder.empty()
                        birth_date_error_placeholder.empty()
                        start_date_error_placeholder.empty()

                        # 准备更新数据
                        officer_data = {
                            "name": name,
                            "photo": new_photo_path,
                            "birth_date": birth_date,
                            "position": position if position else None,
                            "contact": contact,
                            "start_date": start_date,
                            "service_experience": (
                                service_experience
                                if service_experience.strip()
                                else None
                            ),
                            "training": training if training.strip() else None,
                            "qualification": (
                                qualification if qualification.strip() else None
                            ),
                        }

                        # 使用 Pydantic 验证数据
                        validated_data, validation_errors = (
                            validate_officer_data_with_pydantic(officer_data)
                        )

                        if validation_errors:
                            # 显示字段级错误信息
                            for field_name, error_msg in validation_errors.items():
                                if field_name == "name":
                                    name_error_placeholder.error(error_msg)
                                elif field_name == "contact":
                                    contact_error_placeholder.error(error_msg)
                                elif field_name == "birth_date":
                                    birth_date_error_placeholder.error(error_msg)
                                elif field_name == "start_date":
                                    start_date_error_placeholder.error(error_msg)
                                elif field_name == "position":
                                    # 职务错误显示在职务选择框附近
                                    st.error(f"❌ 职务：{error_msg}")
                                else:
                                    # 其他字段错误
                                    st.error(f"❌ {error_msg}")

                            # 使用toast显示总体提示
                            error_count = len(validation_errors)
                            st.toast(
                                f"表单验证失败：发现 {error_count} 个错误", icon="❌"
                            )
                            validation_passed = False
                        else:
                            validation_passed = True
                            try:
                                # 更新数据
                                updated_officer = self.service.update_officer(
                                    officer.id, officer_data
                                )
                                st.toast(
                                    f"干部 {updated_officer.name} 信息更新成功！",
                                    icon="✅",
                                )
                                st.session_state[dialog_open_key] = False
                                st.rerun()

                            except Exception as e:
                                name_error_placeholder.error(f"更新失败：{str(e)}")
                                validation_passed = False

                with col2:
                    if st.form_submit_button("❌ 取消", width="stretch"):
                        st.session_state[dialog_open_key] = False
                        st.rerun()

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_officers

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.warning(f"确定要删除选中的 {len(selected_ids)} 条记录吗？此操作不可恢复！")

        try:
            # 显示将要删除的记录
            officers_to_delete = []
            for officer_id in selected_ids:
                officer = self.service.get_officer_by_id(officer_id)
                if officer:
                    officers_to_delete.append(officer)

            st.markdown("")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ 确认", type="primary", width="stretch"):
                    try:
                        deleted_count = self.service.delete_officers_batch(selected_ids)
                        if deleted_count > 0:
                            st.success(f"✅ 已删除 {deleted_count} 条记录")
                            st.session_state.selected_officers = []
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
                if st.button("❌ 取消", width="stretch"):
                    st.rerun()

        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")
