"""
民兵政治教育记录本页面 - 严格参考民兵干部花名册页面样式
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

from ..models.militia_political_education_record import MilitiaPoliticalEducationRecord
from ..services.militia_political_education_record_service import (
    militia_political_education_record_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor


class MilitiaPoliticalEducationRecordPage:
    """民兵政治教育记录本页面类"""

    def __init__(self):
        self.record_service = militia_political_education_record_service
        # 初始化session state
        if "selected_militia_political_education_records" not in st.session_state:
            st.session_state.selected_militia_political_education_records = []
        # 页面级 key 前缀
        self.key_prefix = "militia_political_education_record"

    def render(self):
        """渲染页面"""
        st.subheader("民兵政治教育记录本")

        try:
            # 筛选器
            self._render_filters()

            # 加载数据
            lesson_name_keyword = st.session_state.get(
                f"{self.key_prefix}_lesson_name_filter"
            )
            instructor_keyword = st.session_state.get(
                f"{self.key_prefix}_instructor_filter"
            )
            lesson_date_start = st.session_state.get(
                f"{self.key_prefix}_lesson_date_start"
            )
            lesson_date_end = st.session_state.get(f"{self.key_prefix}_lesson_date_end")

            records = self.record_service.get_records_by_filters(
                lesson_name_keyword,
                instructor_keyword,
                lesson_date_start,
                lesson_date_end,
            )

            # 数据表格
            if records:
                self._render_records_table(records)
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _render_filters(self):
        """渲染筛选器"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4 = st.columns([2, 2, 3, 1])

            with col1:
                lesson_name_keyword = st.text_input(
                    "授课名称",
                    value=(
                        ""
                        if reset_filters
                        else st.session_state.get(
                            "political_education_lesson_name_filter", ""
                        )
                    ),
                    placeholder="输入关键字搜索",
                    key=f"{self.key_prefix}_lesson_name_filter",
                )

            with col2:
                instructor_keyword = st.text_input(
                    "授课人",
                    value=(
                        ""
                        if reset_filters
                        else st.session_state.get(
                            "political_education_instructor_filter", ""
                        )
                    ),
                    placeholder="输入关键字搜索",
                    key=f"{self.key_prefix}_instructor_filter",
                )

            with col3:
                date_col1, date_col2 = st.columns(2)
                with date_col1:
                    lesson_date_start = st.date_input(
                        "授课时间 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get(
                                "political_education_lesson_date_start"
                            )
                        ),
                        help="选择授课时间起始日期",
                        key=f"{self.key_prefix}_lesson_date_start",
                    )
                with date_col2:
                    lesson_date_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get(
                                "political_education_lesson_date_end"
                            )
                        ),
                        help="选择授课时间结束日期",
                        key=f"{self.key_prefix}_lesson_date_end",
                    )

            with col4:
                st.text("")  # 占位

    def _render_empty_state(self):
        """渲染无数据状态"""
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增", type="primary", key=f"{self.key_prefix}_add_btn_empty"
            ):
                self._show_add_record_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        with col5:
            if st.button("🔄 重置", key=f"{self.key_prefix}_reset_btn_empty"):
                # 清空已选择的行
                st.session_state.selected_militia_political_education_records = []
                # 设置重置筛选条件标志
                st.session_state.reset_filters = True
                # 设置刚刚重置的标志，避免弹出toast
                st.session_state.just_reset = True
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总数量", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_records_table(self, records: List[MilitiaPoliticalEducationRecord]):
        """渲染记录表格"""
        if not records:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            self._render_pandas_table(records)
        else:
            self._render_simple_table(records)

        st.markdown("---")

        # 构建操作按钮区域 - 6列统一风格
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])
        with col1:
            if st.button(
                "➕ 新增", type="primary", key=f"{self.key_prefix}_add_btn_table"
            ):
                self._show_add_record_dialog()

        # 检查是否有选中项
        selected_count = len(
            st.session_state.selected_militia_political_education_records
        )

        with col2:
            if st.button(
                "👁️ 查看",
                disabled=selected_count != 1,
                key=f"{self.key_prefix}_view_btn",
            ):
                if selected_count == 1:
                    self._show_view_record_dialog(
                        st.session_state.selected_militia_political_education_records[0]
                    )

        with col3:
            if st.button(
                "✏️ 编辑",
                disabled=selected_count != 1,
                key=f"{self.key_prefix}_edit_btn",
            ):
                if selected_count == 1:
                    self._show_edit_record_dialog(
                        st.session_state.selected_militia_political_education_records[0]
                    )

        with col4:
            if st.button(
                "🗑️ 删除",
                disabled=selected_count == 0,
                key=f"{self.key_prefix}_delete_btn",
            ):
                if selected_count > 0:
                    self._show_delete_confirmation()

        with col5:
            if st.button("🔄 重置", key=f"{self.key_prefix}_reset_btn_table"):
                # 清空已选择的行
                st.session_state.selected_militia_political_education_records = []
                # 设置重置筛选条件标志
                st.session_state.reset_filters = True
                # 设置刚刚重置的标志，避免弹出toast
                st.session_state.just_reset = True
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                st.metric("总数量", len(records))
            with col6_2:
                st.metric("已选中", selected_count)

    def _render_pandas_table(self, records: List[MilitiaPoliticalEducationRecord]):
        """使用pandas渲染表格"""
        # 构建表格数据
        table_data = []
        for idx, record in enumerate(records):
            table_data.append(
                {
                    "选择": False,
                    "序号": idx + 1,
                    "授课名称": record.lesson_name or "",
                    "授课人": record.instructor or "",
                    "授课时间": (
                        record.lesson_date.strftime("%Y-%m-%d")
                        if record.lesson_date
                        else ""
                    ),
                    "授课地点": record.lesson_location or "",
                    "参加单位": record.participating_unit or "",
                    "参加人数": record.participant_count or 0,
                    "ID": record.id,  # 隐藏列，用于选择操作
                }
            )

        df = pd.DataFrame(table_data)

        # 为data_editor创建一个唯一的key，当需要重置时会改变
        editor_key = (
            f"{self.key_prefix}_table_{st.session_state.get('table_reset_counter', 0)}"
        )

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df,
            key=editor_key,
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            disabled=[
                "序号",
                "授课名称",
                "授课人",
                "授课时间",
                "授课地点",
                "参加单位",
                "参加人数",
                "ID",
            ],
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择要操作的记录",
                    default=False,
                ),
                "序号": st.column_config.NumberColumn("序号", width="small"),
                "授课名称": st.column_config.TextColumn("授课名称"),
                "授课人": st.column_config.TextColumn("授课人"),
                "授课时间": st.column_config.TextColumn("授课时间"),
                "授课地点": st.column_config.TextColumn("授课地点"),
                "参加单位": st.column_config.TextColumn("参加单位"),
                "参加人数": st.column_config.NumberColumn("参加人数", width="small"),
                "ID": None,  # 隐藏ID列
            },
        )

        # 处理选中状态变化
        if edited_df is not None:
            # 获取选中的记录ID
            selected_ids = []
            for idx, row in edited_df.iterrows():
                if row["选择"]:
                    selected_ids.append(row["ID"])

            # 更新session state中的选中记录
            st.session_state.selected_militia_political_education_records = selected_ids

        # 显示选择状态（避免在重置时弹出toast）
        if (
            st.session_state.selected_militia_political_education_records
            and not st.session_state.get("just_reset", False)
        ):
            selected_count = len(
                st.session_state.selected_militia_political_education_records
            )
            selected_names = []
            for (
                record_id
            ) in st.session_state.selected_militia_political_education_records:
                record = next((r for r in records if r.id == record_id), None)
                if record:
                    selected_names.append(record.lesson_name)
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}")

        # 清除重置标志
        if st.session_state.get("just_reset", False):
            st.session_state.just_reset = False

    def _render_simple_table(self, records: List[MilitiaPoliticalEducationRecord]):
        """简单表格渲染（无pandas）"""
        st.write("注意：当前环境未安装pandas，使用简单表格显示")

        for idx, record in enumerate(records, 1):
            with st.expander(
                f"{idx}. {record.lesson_name} - {record.instructor} ({record.lesson_date})"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**授课名称**: {record.lesson_name}")
                    st.write(f"**授课人**: {record.instructor}")
                    st.write(f"**授课时间**: {record.lesson_date}")
                    st.write(f"**授课地点**: {record.lesson_location}")
                with col2:
                    st.write(f"**参加单位**: {record.participating_unit}")
                    st.write(f"**参加人数**: {record.participant_count}")
                    if record.main_content:
                        st.write(f"**主要内容**: {record.main_content[:100]}...")

                # 操作按钮
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                with col_btn1:
                    if st.button(f"查看_{record.id}", key=f"view_{record.id}"):
                        self._show_view_record_dialog(record.id)
                with col_btn2:
                    if st.button(f"编辑_{record.id}", key=f"edit_{record.id}"):
                        self._show_edit_record_dialog(record.id)
                with col_btn3:
                    if st.button(f"删除_{record.id}", key=f"delete_{record.id}"):
                        self._show_single_delete_confirmation(record.id)

    @st.dialog("新增民兵政治教育记录", width="large")
    def _show_add_record_dialog(self):
        """显示新增记录对话框"""
        try:
            # 基本信息（不在表单中，避免与rich text editor冲突）
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                lesson_name = st.text_input(
                    "授课名称 *",
                    placeholder="请输入授课名称",
                    key=f"{self.key_prefix}_add_lesson_name",
                )
                lesson_name_error_placeholder = st.empty()

                instructor = st.text_input(
                    "授课人 *",
                    placeholder="请输入授课人",
                    key=f"{self.key_prefix}_add_instructor",
                )
                instructor_error_placeholder = st.empty()

                lesson_date = st.date_input(
                    "授课时间 *",
                    value=datetime.now().date(),
                    help="请选择授课时间",
                    key=f"{self.key_prefix}_add_lesson_date",
                )
                lesson_date_error_placeholder = st.empty()

            with col2:
                lesson_location = st.text_input(
                    "授课地点 *",
                    placeholder="请输入授课地点",
                    key=f"{self.key_prefix}_add_lesson_location",
                )
                lesson_location_error_placeholder = st.empty()

                participating_unit = st.text_input(
                    "参加单位 *",
                    placeholder="请输入参加单位",
                    key=f"{self.key_prefix}_add_participating_unit",
                )
                participating_unit_error_placeholder = st.empty()

                participant_count = st.number_input(
                    "参加人数 *",
                    min_value=1,
                    value=1,
                    step=1,
                    help="请输入参加人数",
                    key=f"{self.key_prefix}_add_participant_count",
                )

            # 备注
            remarks = st.text_area(
                "备注",
                placeholder="请输入备注信息",
                key=f"{self.key_prefix}_add_remarks",
            )

            # 主要内容编辑器
            st.subheader("主要内容")
            main_content = ChineseQuillEditor.render_editor(
                key=f"{self.key_prefix}_add_main_content_quill", value=""
            )

            # 操作按钮区域（最后显示）
            st.markdown("---")  # 分隔线
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "保存",
                    type="primary",
                    use_container_width=True,
                    key=f"{self.key_prefix}_add_save",
                ):
                    # 清除之前的错误信息
                    lesson_name_error_placeholder.empty()
                    instructor_error_placeholder.empty()
                    lesson_date_error_placeholder.empty()
                    lesson_location_error_placeholder.empty()
                    participating_unit_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not lesson_name or not lesson_name.strip():
                        validation_errors["lesson_name"] = "请输入授课名称"
                    if not instructor or not instructor.strip():
                        validation_errors["instructor"] = "请输入授课人"
                    if not lesson_date:
                        validation_errors["lesson_date"] = "请选择授课时间"
                    if not lesson_location or not lesson_location.strip():
                        validation_errors["lesson_location"] = "请输入授课地点"
                    if not participating_unit or not participating_unit.strip():
                        validation_errors["participating_unit"] = "请输入参加单位"

                    if validation_errors:
                        # 显示字段级错误信息
                        for field_name, error_msg in validation_errors.items():
                            if field_name == "lesson_name":
                                lesson_name_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "instructor":
                                instructor_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "lesson_date":
                                lesson_date_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "lesson_location":
                                lesson_location_error_placeholder.error(
                                    f"❌ {error_msg}"
                                )
                            elif field_name == "participating_unit":
                                participating_unit_error_placeholder.error(
                                    f"❌ {error_msg}"
                                )

                        # 使用toast显示总体提示
                        error_count = len(validation_errors)
                        st.toast(
                            f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                        )
                        return

                    try:
                        # 构建数据
                        record_data = {
                            "lesson_name": lesson_name.strip(),
                            "instructor": instructor.strip(),
                            "lesson_date": lesson_date,
                            "lesson_location": lesson_location.strip(),
                            "participating_unit": participating_unit.strip(),
                            "participant_count": participant_count,
                            "main_content": main_content if main_content else None,
                            "remarks": remarks.strip() if remarks else None,
                        }

                        # 创建记录
                        if self.record_service.create_record(record_data):
                            st.success(f"成功添加政治教育记录: {lesson_name}")
                            st.toast(f"🎉 {lesson_name} 已成功添加到系统", icon="✅")
                            st.rerun()
                        else:
                            st.error("添加失败，请检查数据后重试")
                            st.toast("添加失败，请检查数据后重试", icon="❌")

                    except Exception as e:
                        st.error(f"添加时发生错误: {str(e)}")
                        st.toast(f"添加失败: {str(e)}", icon="❌")

            with col_submit2:
                if st.button(
                    "取消",
                    use_container_width=True,
                    key=f"{self.key_prefix}_add_cancel",
                ):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看民兵政治教育记录", width="large")
    def _show_view_record_dialog(self, record_id: int):
        """显示查看记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("授课名称", value=record.lesson_name or "", disabled=True)
                st.text_input("授课人", value=record.instructor or "", disabled=True)
                if record.lesson_date:
                    st.date_input("授课时间", value=record.lesson_date, disabled=True)
                else:
                    st.text_input("授课时间", value="", disabled=True)

            with col2:
                st.text_input(
                    "授课地点", value=record.lesson_location or "", disabled=True
                )
                st.text_input(
                    "参加单位", value=record.participating_unit or "", disabled=True
                )
                st.number_input(
                    "参加人数", value=record.participant_count or 0, disabled=True
                )

            # 主要内容
            st.subheader("主要内容")
            if record.main_content:
                st.markdown(record.main_content, unsafe_allow_html=True)
            else:
                st.info("无主要内容")

            # 备注
            st.subheader("备注")
            st.text_area("备注", value=record.remarks or "", disabled=True)

            if st.button("关闭", key=f"{self.key_prefix}_view_close"):
                st.rerun()

        except Exception as e:
            st.error(f"查看时发生错误: {str(e)}")

    @st.dialog("编辑民兵政治教育记录", width="large")
    def _show_edit_record_dialog(self, record_id: int):
        """显示编辑记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息（不在表单中，避免与rich text editor冲突）
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                lesson_name = st.text_input(
                    "授课名称 *",
                    value=record.lesson_name or "",
                    placeholder="请输入授课名称",
                    key=f"{self.key_prefix}_edit_lesson_name_{record_id}",
                )
                lesson_name_error_placeholder = st.empty()

                instructor = st.text_input(
                    "授课人 *",
                    value=record.instructor or "",
                    placeholder="请输入授课人",
                    key=f"{self.key_prefix}_edit_instructor_{record_id}",
                )
                instructor_error_placeholder = st.empty()

                lesson_date = st.date_input(
                    "授课时间 *",
                    value=record.lesson_date or datetime.now().date(),
                    help="请选择授课时间",
                    key=f"{self.key_prefix}_edit_lesson_date_{record_id}",
                )
                lesson_date_error_placeholder = st.empty()

            with col2:
                lesson_location = st.text_input(
                    "授课地点 *",
                    value=record.lesson_location or "",
                    placeholder="请输入授课地点",
                    key=f"{self.key_prefix}_edit_lesson_location_{record_id}",
                )
                lesson_location_error_placeholder = st.empty()

                participating_unit = st.text_input(
                    "参加单位 *",
                    value=record.participating_unit or "",
                    placeholder="请输入参加单位",
                    key=f"{self.key_prefix}_edit_participating_unit_{record_id}",
                )
                participating_unit_error_placeholder = st.empty()

                participant_count = st.number_input(
                    "参加人数 *",
                    min_value=1,
                    value=record.participant_count or 1,
                    step=1,
                    help="请输入参加人数",
                    key=f"{self.key_prefix}_edit_participant_count_{record_id}",
                )

            # 备注
            remarks = st.text_area(
                "备注",
                value=record.remarks or "",
                placeholder="请输入备注信息",
                key=f"{self.key_prefix}_edit_remarks_{record_id}",
            )

            # 主要内容编辑器
            st.subheader("主要内容")
            main_content = ChineseQuillEditor.render_editor(
                key=f"{self.key_prefix}_edit_main_content_quill_{record_id}",
                placeholder="请输入主要内容...",
                value=record.main_content or "",
                apply_styles=True,
            )

            # 操作按钮区域（最后显示）
            st.markdown("---")  # 分隔线
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "保存",
                    type="primary",
                    use_container_width=True,
                    key=f"{self.key_prefix}_save_edit_{record_id}",
                ):
                    # 清除之前的错误信息
                    lesson_name_error_placeholder.empty()
                    instructor_error_placeholder.empty()
                    lesson_date_error_placeholder.empty()
                    lesson_location_error_placeholder.empty()
                    participating_unit_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not lesson_name or not lesson_name.strip():
                        validation_errors["lesson_name"] = "请输入授课名称"
                    if not instructor or not instructor.strip():
                        validation_errors["instructor"] = "请输入授课人"
                    if not lesson_date:
                        validation_errors["lesson_date"] = "请选择授课时间"
                    if not lesson_location or not lesson_location.strip():
                        validation_errors["lesson_location"] = "请输入授课地点"
                    if not participating_unit or not participating_unit.strip():
                        validation_errors["participating_unit"] = "请输入参加单位"

                    if validation_errors:
                        # 显示字段级错误信息
                        for field_name, error_msg in validation_errors.items():
                            if field_name == "lesson_name":
                                lesson_name_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "instructor":
                                instructor_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "lesson_date":
                                lesson_date_error_placeholder.error(f"❌ {error_msg}")
                            elif field_name == "lesson_location":
                                lesson_location_error_placeholder.error(
                                    f"❌ {error_msg}"
                                )
                            elif field_name == "participating_unit":
                                participating_unit_error_placeholder.error(
                                    f"❌ {error_msg}"
                                )

                        # 使用toast显示总体提示
                        error_count = len(validation_errors)
                        st.toast(
                            f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                        )
                        return

                    try:
                        # 构建更新数据
                        update_data = {
                            "lesson_name": lesson_name.strip(),
                            "instructor": instructor.strip(),
                            "lesson_date": lesson_date,
                            "lesson_location": lesson_location.strip(),
                            "participating_unit": participating_unit.strip(),
                            "participant_count": participant_count,
                            "main_content": main_content if main_content else None,
                            "remarks": remarks.strip() if remarks else None,
                        }

                        # 更新记录
                        if self.record_service.update_record(record_id, update_data):
                            st.success(f"成功更新政治教育记录: {lesson_name}")
                            st.toast(f"🎉 {lesson_name} 更新成功", icon="✅")
                            st.rerun()
                        else:
                            st.error("修改失败，请检查数据后重试")
                            st.toast("修改失败，请检查数据后重试", icon="❌")

                    except Exception as e:
                        st.error(f"修改时发生错误: {str(e)}")
                        st.toast(f"修改失败: {str(e)}", icon="❌")

            with col_submit2:
                if st.button(
                    "取消",
                    use_container_width=True,
                    key=f"{self.key_prefix}_cancel_edit_{record_id}",
                ):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("确认删除")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        selected_count = len(
            st.session_state.selected_militia_political_education_records
        )
        st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "确认删除",
                type="primary",
                key=f"{self.key_prefix}_confirm_delete_multi",
            ):
                try:
                    deleted_count = self.record_service.delete_multiple_records(
                        st.session_state.selected_militia_political_education_records
                    )
                    st.success(f"成功删除 {deleted_count} 条记录")
                    st.toast(f"🗑️ 已成功删除 {deleted_count} 条记录", icon="✅")
                    st.session_state.selected_militia_political_education_records = []
                    st.rerun()
                except Exception as e:
                    st.error(f"删除时发生错误: {str(e)}")
                    st.toast(f"删除失败: {str(e)}", icon="❌")

        with col2:
            if st.button("取消", key=f"{self.key_prefix}_cancel_delete_multi"):
                st.rerun()

    @st.dialog("确认删除")
    def _show_single_delete_confirmation(self, record_id: int):
        """显示单条记录删除确认对话框"""
        record = self.record_service.get_record_by_id(record_id)
        if record:
            st.warning(f"确定要删除 {record.lesson_name} 的记录吗？此操作不可撤销！")
        else:
            st.error("记录不存在")
            return

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "确认删除",
                type="primary",
                key=f"{self.key_prefix}_confirm_delete_single_{record_id}",
            ):
                try:
                    success = self.record_service.delete_record(record_id)
                    if success:
                        st.success(f"成功删除 {record.lesson_name} 的记录")
                        st.toast(f"🗑️ {record.lesson_name} 删除成功", icon="✅")
                        st.rerun()
                    else:
                        st.error("删除失败")
                        st.toast("删除失败", icon="❌")
                except Exception as e:
                    st.error(f"删除时发生错误: {str(e)}")
                    st.toast(f"删除失败: {str(e)}", icon="❌")

        with col2:
            if st.button(
                "取消", key=f"{self.key_prefix}_cancel_delete_single_{record_id}"
            ):
                st.rerun()


# 创建页面实例
militia_political_education_record_page = MilitiaPoliticalEducationRecordPage()
# 创建页面实例
militia_political_education_record_page = MilitiaPoliticalEducationRecordPage()
