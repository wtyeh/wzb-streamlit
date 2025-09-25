"""
武装会议记录本页面 - 严格参考militia_equipment_register.py样式
"""

import csv
import io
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

from ..models.armed_meeting_record import ArmedMeetingRecord
from ..services.armed_meeting_record_service import armed_meeting_record_service
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class ArmedMeetingRecordPage:
    """武装会议记录本页面类"""

    def __init__(self):
        self.record_service = armed_meeting_record_service
        # 页面级组件 key 前缀，避免与其它页面冲突
        self.key_prefix = "armed_meeting_record"
        # 初始化session state
        if "selected_meeting_records" not in st.session_state:
            st.session_state.selected_meeting_records = []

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
        """渲染武装会议记录本页面"""
        st.subheader("武装会议记录本")

        self._render_records_list()

    def _render_records_list(self):
        """渲染记录列表页面"""
        try:
            # 获取所有记录
            records = self.record_service.get_all_records()

            if not records:
                st.info('暂无武装会议记录数据，请点击"新增"按钮添加数据')
                if st.button(
                    "➕ 新增记录",
                    type="primary",
                    key=mk(self.key_prefix, "add_btn_empty"),
                ):
                    self._show_add_record_dialog()
                return

            # 清空选择状态（如果表格重置）
            if st.session_state.get("table_reset_counter", 0) > 0:
                st.session_state.selected_meeting_records = []

            # 筛选功能
            filters = self._render_filters()
            if filters:
                filtered_records = self.record_service.search_records(**filters)
            else:
                filtered_records = records

            if not filtered_records:
                st.warning("没有找到符合条件的记录")
                return

            # 获取表格重置计数器
            reset_counter = st.session_state.get("table_reset_counter", 0)

            # 先渲染表格，确保选择状态更新
            self._render_pandas_table(filtered_records, reset_counter)

            st.markdown("---")

            # 操作按钮区域（在表格渲染之后，确保选择状态已更新）
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
                ):
                    self._show_add_record_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(st.session_state.selected_meeting_records)

            with col2:
                if st.button(
                    "👁️ 查看",
                    disabled=selected_count != 1,
                    key=mk(self.key_prefix, "view_btn_table"),
                ):
                    if selected_count == 1:
                        self._show_view_record_dialog(
                            st.session_state.selected_meeting_records[0].id
                        )

            with col3:
                if st.button(
                    "✏️ 编辑",
                    disabled=selected_count != 1,
                    key=mk(self.key_prefix, "edit_btn_table"),
                ):
                    if selected_count == 1:
                        self._show_edit_record_dialog(
                            st.session_state.selected_meeting_records[0].id
                        )

            with col4:
                if st.button(
                    "🗑️ 删除",
                    disabled=selected_count == 0,
                    key=mk(self.key_prefix, "delete_btn_table"),
                ):
                    if selected_count > 0:
                        if selected_count == 1:
                            self._show_single_delete_confirmation(
                                st.session_state.selected_meeting_records[0]
                            )
                        else:
                            self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table")):
                    st.session_state.selected_meeting_records = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    st.metric("总数量", len(filtered_records))
                with col6_2:
                    st.metric("已选中", selected_count)

        except Exception as e:
            st.error(f"表格渲染错误: {str(e)}")

    def _render_filters(self):
        """渲染筛选器"""
        with st.expander("🔍 筛选条件", expanded=False):
            filters = {}
            col1, col2, col3 = st.columns(3)

            with col1:
                meeting_name_filter = st.text_input(
                    "会议名称", key="meeting_name_filter"
                )
                if meeting_name_filter:
                    filters["meeting_name"] = meeting_name_filter

            with col2:
                location_filter = st.text_input("地点", key="location_filter")
                if location_filter:
                    filters["location"] = location_filter

            with col3:
                host_filter = st.text_input("主持人", key="host_filter")
                if host_filter:
                    filters["host"] = host_filter

            # 第二行筛选
            col4, col5, col6 = st.columns(3)

            with col4:
                recorder_filter = st.text_input("记录人", key="recorder_filter")
                if recorder_filter:
                    filters["recorder"] = recorder_filter

            with col5:
                participants_filter = st.text_input(
                    "参加人员", key="participants_filter"
                )
                if participants_filter:
                    filters["participants"] = participants_filter

            # 时间范围筛选
            st.subheader("时间范围筛选")
            col7, col8 = st.columns(2)

            with col7:
                start_date = st.date_input(
                    "开始日期", value=None, key="meeting_start_date_filter"
                )
                if start_date:
                    filters["start_date"] = datetime.combine(
                        start_date, datetime.min.time()
                    )

            with col8:
                end_date = st.date_input(
                    "结束日期", value=None, key="meeting_end_date_filter"
                )
                if end_date:
                    filters["end_date"] = datetime.combine(
                        end_date, datetime.max.time()
                    )

            # 清空按钮
            if st.button("清空筛选", key="clear_meeting_filters"):
                # 清除所有筛选相关的session state
                filter_keys = [
                    "meeting_name_filter",
                    "location_filter",
                    "host_filter",
                    "recorder_filter",
                    "participants_filter",
                    "meeting_start_date_filter",
                    "meeting_end_date_filter",
                ]
                for key in filter_keys:
                    if key in st.session_state:
                        del st.session_state[key]

                # 增加计数器确保清空
                st.session_state.filter_reset_counter = (
                    st.session_state.get("filter_reset_counter", 0) + 1
                )
                st.rerun()

            return filters

    def _render_pandas_table(
        self, records: List[ArmedMeetingRecord], reset_counter: int
    ):
        """使用pandas渲染表格"""
        try:
            # 准备表格数据
            table_data = []
            for i, record in enumerate(records):
                row = {
                    "序号": record.serial_number or i + 1,
                    "会议名称": record.meeting_name or "",
                    "会议时间": (
                        record.meeting_datetime.strftime("%Y-%m-%d %H:%M")
                        if record.meeting_datetime
                        else ""
                    ),
                    "地点": record.location or "",
                    "参加人员": record.participants or "",
                    "主持人": record.host or "",
                    "记录人": record.recorder or "",
                    "主要内容": self._clean_html_for_display(record.main_content, 50),
                    "ID": record.id,
                }
                table_data.append(row)

            df = pd.DataFrame(table_data)

            # 使用dataframe显示表格，支持选择
            event = st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="multi-row",
                key=mk(self.key_prefix, "table_{reset_counter}"),
                column_config={
                    "序号": st.column_config.NumberColumn("序号", width="small"),
                    "ID": None,  # 隐藏ID列
                },
            )

            # 处理选择
            if event.selection.rows:
                selected_indices = event.selection.rows
                st.session_state.selected_meeting_records = [
                    records[i] for i in selected_indices
                ]
            else:
                st.session_state.selected_meeting_records = []

        except Exception as e:
            st.error(f"pandas表格显示错误: {str(e)}")

    @st.dialog("新增武装会议记录", width="large")
    def _show_add_record_dialog(self) -> None:
        """显示新增会议记录对话框"""
        try:
            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                meeting_name = st.text_input("会议名称 *", placeholder="请输入会议名称")
                name_error_placeholder = st.empty()

                meeting_date = st.date_input(
                    "会议日期", value=date.today(), key="add_meeting_date"
                )
                meeting_time = st.time_input(
                    "会议时间", value=None, key="add_meeting_time"
                )
                datetime_error_placeholder = st.empty()

                meeting_datetime = None
                if meeting_date and meeting_time:
                    meeting_datetime = datetime.combine(meeting_date, meeting_time)

                participants = st.text_area(
                    "参加人员 *", placeholder="请输入参加人员信息"
                )
                participants_error_placeholder = st.empty()
                location_error_placeholder = st.empty()

            with col2:
                host = st.text_input("主持人 *", placeholder="请输入主持人姓名")
                host_error_placeholder = st.empty()

                recorder = st.text_input("记录人 *", placeholder="请输入记录人姓名")
                recorder_error_placeholder = st.empty()

                location = st.text_input("地点 *", placeholder="请输入会议地点")

            # 主要内容（使用富文本编辑器）
            st.subheader("主要内容")
            main_content = ChineseQuillEditor.render_editor(
                key="add_record_main_content",
                placeholder="请输入会议主要内容...",
                value=None,
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "保存", type="primary", key=mk(self.key_prefix, "save_add_record")
                ):
                    # 清除之前的错误消息
                    name_error_placeholder.empty()
                    datetime_error_placeholder.empty()
                    location_error_placeholder.empty()
                    participants_error_placeholder.empty()
                    host_error_placeholder.empty()
                    recorder_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not meeting_name or not meeting_name.strip():
                        validation_errors["meeting_name"] = "请输入会议名称"

                    if not meeting_datetime:
                        validation_errors["meeting_datetime"] = "请选择会议日期和时间"

                    if not location or not location.strip():
                        validation_errors["location"] = "请输入会议地点"

                    if not participants or not participants.strip():
                        validation_errors["participants"] = "请输入参加人员信息"

                    if not host or not host.strip():
                        validation_errors["host"] = "请输入主持人姓名"

                    if not recorder or not recorder.strip():
                        validation_errors["recorder"] = "请输入记录人姓名"

                    if validation_errors:
                        # 创建错误占位符字典
                        error_placeholders = {
                            "meeting_name": name_error_placeholder,
                            "meeting_datetime": datetime_error_placeholder,
                            "location": location_error_placeholder,
                            "participants": participants_error_placeholder,
                            "host": host_error_placeholder,
                            "recorder": recorder_error_placeholder,
                        }

                        # 显示验证错误
                        self._display_validation_errors(
                            validation_errors, error_placeholders
                        )
                        return

                    try:
                        # 创建记录
                        record_data = {
                            "meeting_name": meeting_name.strip(),
                            "meeting_datetime": meeting_datetime,
                            "location": location.strip(),
                            "participants": participants.strip(),
                            "host": host.strip(),
                            "recorder": recorder.strip(),
                            "main_content": main_content,
                        }

                        # 验证数据
                        is_valid, error_message = (
                            self.record_service.validate_record_data(record_data)
                        )
                        if not is_valid:
                            st.error(f"❌ {error_message}")
                            st.toast(f"⚠️ 验证错误: {error_message}", icon="⚠️")
                            return

                        # 创建记录
                        new_record = self.record_service.create_record(record_data)

                        st.toast("✅ 武装会议记录创建成功！", icon="✅")
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()

                    except Exception as e:
                        st.toast(f"❌ 创建失败：{str(e)}", icon="❌")

            with col_submit2:
                if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_add_record")):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看武装会议记录", width="large")
    def _show_view_record_dialog(self, record_id: int) -> None:
        """显示查看会议记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input(
                    "会议名称", value=record.meeting_name or "", disabled=True
                )
                st.text_input(
                    "会议时间",
                    value=(
                        record.meeting_datetime.strftime("%Y-%m-%d %H:%M")
                        if record.meeting_datetime
                        else ""
                    ),
                    disabled=True,
                )
                st.text_input("地点", value=record.location or "", disabled=True)

            with col2:
                st.text_input("主持人", value=record.host or "", disabled=True)
                st.text_input("记录人", value=record.recorder or "", disabled=True)
                st.text_area(
                    "参加人员",
                    value=record.participants or "",
                    disabled=True,
                    height=100,
                )

            # 主要内容
            st.subheader("主要内容")
            if record.main_content:
                st.html(record.main_content)
            else:
                st.write("无")

            # 系统信息
            st.subheader("系统信息")
            col3, col4 = st.columns(2)
            with col3:
                st.text_input(
                    "创建时间",
                    value=(
                        record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if record.created_at
                        else ""
                    ),
                    disabled=True,
                )
            with col4:
                st.text_input(
                    "更新时间",
                    value=(
                        record.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                        if record.updated_at
                        else ""
                    ),
                    disabled=True,
                )

        except Exception as e:
            st.error(f"显示记录详情时发生错误: {str(e)}")

    @st.dialog("编辑武装会议记录", width="large")
    def _show_edit_record_dialog(self, record_id: int) -> None:
        """显示编辑会议记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                meeting_name = st.text_input(
                    "会议名称 *",
                    value=record.meeting_name or "",
                    placeholder="请输入会议名称",
                )
                name_error_placeholder = st.empty()

                meeting_date = st.date_input(
                    "会议日期",
                    value=(
                        record.meeting_datetime.date()
                        if record.meeting_datetime
                        else date.today()
                    ),
                    key=mk(self.key_prefix, "edit_meeting_date"),
                )
                meeting_time = st.time_input(
                    "会议时间",
                    value=(
                        record.meeting_datetime.time()
                        if record.meeting_datetime
                        else None
                    ),
                    key=mk(self.key_prefix, "edit_meeting_time"),
                )
                datetime_error_placeholder = st.empty()

                meeting_datetime = None
                if meeting_date and meeting_time:
                    meeting_datetime = datetime.combine(meeting_date, meeting_time)

                participants = st.text_area(
                    "参加人员 *",
                    value=record.participants or "",
                    placeholder="请输入参加人员信息",
                )
                participants_error_placeholder = st.empty()

            with col2:
                host = st.text_input(
                    "主持人 *", value=record.host or "", placeholder="请输入主持人姓名"
                )
                host_error_placeholder = st.empty()

                recorder = st.text_input(
                    "记录人 *",
                    value=record.recorder or "",
                    placeholder="请输入记录人姓名",
                )
                recorder_error_placeholder = st.empty()

                location = st.text_input(
                    "地点 *", value=record.location or "", placeholder="请输入会议地点"
                )
                location_error_placeholder = st.empty()

            # 主要内容（使用富文本编辑器）
            st.subheader("主要内容")
            main_content = ChineseQuillEditor.render_editor(
                key="edit_record_main_content",
                placeholder="请输入会议主要内容...",
                value=record.main_content or "",
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "✅ 保存修改", type="primary", key="save_edit_meeting_record"
                ):
                    # 清除之前的错误消息
                    name_error_placeholder.empty()
                    datetime_error_placeholder.empty()
                    location_error_placeholder.empty()
                    participants_error_placeholder.empty()
                    host_error_placeholder.empty()
                    recorder_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not meeting_name or not meeting_name.strip():
                        validation_errors["meeting_name"] = "请输入会议名称"

                    if not meeting_datetime:
                        validation_errors["meeting_datetime"] = "请选择会议日期和时间"

                    if not location or not location.strip():
                        validation_errors["location"] = "请输入会议地点"

                    if not participants or not participants.strip():
                        validation_errors["participants"] = "请输入参加人员信息"

                    if not host or not host.strip():
                        validation_errors["host"] = "请输入主持人姓名"

                    if not recorder or not recorder.strip():
                        validation_errors["recorder"] = "请输入记录人姓名"

                    if validation_errors:
                        # 创建错误占位符字典
                        error_placeholders = {
                            "meeting_name": name_error_placeholder,
                            "meeting_datetime": datetime_error_placeholder,
                            "location": location_error_placeholder,
                            "participants": participants_error_placeholder,
                            "host": host_error_placeholder,
                            "recorder": recorder_error_placeholder,
                        }

                        # 显示验证错误
                        self._display_validation_errors(
                            validation_errors, error_placeholders
                        )
                        return

                    try:
                        # 准备更新数据
                        update_data = {
                            "meeting_name": meeting_name.strip(),
                            "meeting_datetime": meeting_datetime,
                            "location": location.strip(),
                            "participants": participants.strip(),
                            "host": host.strip(),
                            "recorder": recorder.strip(),
                            "main_content": main_content,
                        }

                        # 验证数据
                        is_valid, error_message = (
                            self.record_service.validate_record_data(update_data)
                        )
                        if not is_valid:
                            st.error(f"验证错误: {error_message}")
                            st.toast(f"⚠️ 验证错误: {error_message}", icon="⚠️")
                            return

                        # 更新记录
                        self.record_service.update_record(record.id, update_data)

                        st.toast("✅ 武装会议记录更新成功！", icon="✅")
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()

                    except Exception as e:
                        st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

            with col_submit2:
                if st.button("❌ 取消", key="cancel_edit_meeting_record"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    @st.dialog("确认删除", width="medium")
    def _show_single_delete_confirmation(self, record: ArmedMeetingRecord) -> None:
        """显示单个记录删除确认对话框"""
        st.write(f"确定要删除武装会议记录 **{record.meeting_name}** 吗？")
        st.write("此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    if self.record_service.delete_record(record.id):
                        st.toast(
                            f"✅ 已删除武装会议记录: {record.meeting_name}", icon="✅"
                        )
                        # 清空选择状态
                        st.session_state.selected_meeting_records = []
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()
                    else:
                        st.toast("❌ 删除失败", icon="❌")
                except Exception as e:
                    st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.rerun()

    @st.dialog("批量删除确认", width="medium")
    def _show_delete_confirmation(self) -> None:
        """显示批量删除确认对话框"""
        selected_records = st.session_state.selected_meeting_records
        record_count = len(selected_records)

        st.write(f"确定要删除选中的 **{record_count}** 条武装会议记录吗？")
        st.write("此操作不可撤销。")

        # 显示将要删除的记录
        with st.expander("查看将要删除的记录"):
            for record in selected_records:
                st.write(f"- {record.meeting_name}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    success_count = 0
                    for record in selected_records:
                        if self.record_service.delete_record(record.id):
                            success_count += 1

                    st.toast(f"✅ 已删除 {success_count} 条武装会议记录", icon="✅")
                    # 清空选择状态
                    st.session_state.selected_meeting_records = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

                except Exception as e:
                    st.toast(f"❌ 批量删除失败：{str(e)}", icon="❌")

        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.rerun()

    def _display_validation_errors(self, validation_errors, error_placeholders):
        """显示验证错误信息"""
        for field_name, error_msg in validation_errors.items():
            if field_name in error_placeholders:
                error_placeholders[field_name].error(f"❌ {error_msg}")

        # 使用toast显示总体提示
        error_count = len(validation_errors)
        st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")


# 创建页面实例
armed_meeting_record_page = ArmedMeetingRecordPage()


def show_armed_meeting_record():
    """显示武装会议记录本页面的入口函数"""
    armed_meeting_record_page.render()
