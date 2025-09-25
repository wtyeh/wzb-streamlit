"""
重要事项登记页面 - 严格参考militia_equipment_register.py样式
"""

import csv
import io
import os
import re
from datetime import date, datetime
from typing import List

import streamlit as st

from ..utils.key_helpers import mk

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.important_matter_record import ImportantMatterRecord
from ..services.important_matter_record_service import important_matter_record_service
from ..utils.chinese_quill_editor import ChineseQuillEditor


class ImportantMatterRecordPage:
    """重要事项登记页面类"""

    def __init__(self):
        self.record_service = important_matter_record_service
        # 页面级组件 key 前缀，防止不同标签页冲突
        self.key_prefix = "important_matter_record"
        # 初始化session state
        if "selected_important_matter_records" not in st.session_state:
            st.session_state.selected_important_matter_records = []

    def _clean_html_for_display(self, html_content: str, max_length: int = 30) -> str:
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
        """渲染重要事项登记页面"""
        # 根据筛选条件生成动态标题
        filters = self._get_current_filters()
        page_title = self.record_service.get_title_by_filter(
            year=filters.get("year"),
            month=filters.get("month"),
            week=filters.get("week"),
        )

        st.subheader(f"{page_title}")

        self._render_records_list()

    def _get_current_filters(self) -> dict:
        """获取当前筛选条件"""
        filters = {}

        # 从session state获取筛选条件
        if (
            hasattr(st.session_state, "filter_year_important")
            and st.session_state.filter_year_important
        ):
            filters["year"] = st.session_state.filter_year_important
        if (
            hasattr(st.session_state, "filter_month_important")
            and st.session_state.filter_month_important
        ):
            filters["month"] = st.session_state.filter_month_important
        if (
            hasattr(st.session_state, "filter_week_important")
            and st.session_state.filter_week_important
        ):
            filters["week"] = st.session_state.filter_week_important

        # 文本筛选条件
        if (
            hasattr(st.session_state, "filter_superior_inspection")
            and st.session_state.filter_superior_inspection
            and st.session_state.filter_superior_inspection.strip()
        ):
            filters["superior_inspection"] = (
                st.session_state.filter_superior_inspection.strip()
            )
        if (
            hasattr(st.session_state, "filter_important_meeting")
            and st.session_state.filter_important_meeting
            and st.session_state.filter_important_meeting.strip()
        ):
            filters["important_meeting"] = (
                st.session_state.filter_important_meeting.strip()
            )
        if (
            hasattr(st.session_state, "filter_major_activity")
            and st.session_state.filter_major_activity
            and st.session_state.filter_major_activity.strip()
        ):
            filters["major_activity"] = st.session_state.filter_major_activity.strip()
        if (
            hasattr(st.session_state, "filter_training_task")
            and st.session_state.filter_training_task
            and st.session_state.filter_training_task.strip()
        ):
            filters["training_task"] = st.session_state.filter_training_task.strip()

        return filters

    def _render_records_list(self):
        """渲染记录列表页面"""
        try:
            # 获取所有记录
            records = self.record_service.get_all_records()

            if not records:
                st.info('暂无重要事项登记数据，请点击"新增"按钮添加数据')
                if st.button(
                    "➕ 新增记录",
                    type="primary",
                    key=mk(self.key_prefix, "add_btn_empty"),
                ):
                    self._show_add_record_dialog()
                return

            # 清空选择状态（如果表格重置）
            if st.session_state.get("important_table_reset_counter", 0) > 0:
                st.session_state.selected_important_matter_records = []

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
            reset_counter = st.session_state.get("important_table_reset_counter", 0)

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
            selected_count = len(st.session_state.selected_important_matter_records)

            with col2:
                if st.button(
                    "👁️ 查看",
                    disabled=selected_count != 1,
                    key=mk(self.key_prefix, "view_btn_table"),
                ):
                    if selected_count == 1:
                        self._show_view_record_dialog(
                            st.session_state.selected_important_matter_records[0].id
                        )

            with col3:
                if st.button(
                    "✏️ 编辑",
                    disabled=selected_count != 1,
                    key=mk(self.key_prefix, "edit_btn_table"),
                ):
                    if selected_count == 1:
                        self._show_edit_record_dialog(
                            st.session_state.selected_important_matter_records[0].id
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
                                st.session_state.selected_important_matter_records[0]
                            )
                        else:
                            self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table")):
                    st.session_state.selected_important_matter_records = []
                    st.session_state.important_table_reset_counter = (
                        st.session_state.get("important_table_reset_counter", 0) + 1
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
            col1, col2, col3 = st.columns(3)

            with col1:
                # 年份筛选
                current_year = datetime.now().year
                year_options = [None] + list(range(current_year, current_year - 30, -1))
                year_filter = st.selectbox(
                    "年份",
                    options=year_options,
                    format_func=lambda x: "请选择年份" if x is None else str(x),
                    key=mk(self.key_prefix, "filter_year"),
                )

            with col2:
                # 月份筛选
                month_options = [None] + list(range(1, 13))
                month_filter = st.selectbox(
                    "月份",
                    options=month_options,
                    format_func=lambda x: "请选择月份" if x is None else f"{x}月",
                    key=mk(self.key_prefix, "filter_month"),
                )

            with col3:
                # 周数筛选
                week_options = [None] + list(range(1, 6))
                week_filter = st.selectbox(
                    "第几周",
                    options=week_options,
                    format_func=lambda x: "请选择周数" if x is None else f"第{x}周",
                    key=mk(self.key_prefix, "filter_week"),
                )

            # 第二行筛选 - 内容关键词筛选
            col4, col5, col6 = st.columns(3)

            with col4:
                superior_inspection_filter = st.text_input(
                    "上级检查", key=mk(self.key_prefix, "filter_superior_inspection")
                )

            with col5:
                important_meeting_filter = st.text_input(
                    "重要会议", key=mk(self.key_prefix, "filter_important_meeting")
                )

            with col6:
                major_activity_filter = st.text_input(
                    "大项活动", key=mk(self.key_prefix, "filter_major_activity")
                )

            # 第三行筛选
            col7, col8, col9 = st.columns(3)

            with col7:
                training_task_filter = st.text_input(
                    "演训任务", key=mk(self.key_prefix, "filter_training_task")
                )

            # 清空按钮
            if st.button("清空筛选", key=mk(self.key_prefix, "clear_filters")):
                # 清除所有筛选相关的session state，并设置为None确保页面显示也清空
                filter_keys = [
                    mk(self.key_prefix, "filter_year"),
                    mk(self.key_prefix, "filter_month"),
                    mk(self.key_prefix, "filter_week"),
                    mk(self.key_prefix, "filter_superior_inspection"),
                    mk(self.key_prefix, "filter_important_meeting"),
                    mk(self.key_prefix, "filter_major_activity"),
                    mk(self.key_prefix, "filter_training_task"),
                ]
                for key in filter_keys:
                    # 删除旧值
                    if key in st.session_state:
                        del st.session_state[key]
                    # 显式设置为None或空字符串，确保页面显示清空
                    if (
                        key.endswith("_filter_year")
                        or key.endswith("_filter_month")
                        or key.endswith("_filter_week")
                    ):
                        st.session_state[key] = None
                    else:
                        st.session_state[key] = ""

                # 增加计数器确保清空
                st.session_state.important_filter_reset_counter = (
                    st.session_state.get("important_filter_reset_counter", 0) + 1
                )
                st.rerun()

            # 返回当前的筛选条件
            return self._get_current_filters()

    def _render_pandas_table(
        self, records: List[ImportantMatterRecord], reset_counter: int
    ):
        """使用pandas渲染表格"""
        try:
            # 准备表格数据
            table_data = []
            for i, record in enumerate(records):
                row = {
                    "序号": record.serial_number or i + 1,
                    "年份": record.year or "",
                    "月份": f"{record.month}月" if record.month else "",
                    "第几周": f"第{record.week}周" if record.week else "",
                    "上级检查": self._clean_html_for_display(
                        record.superior_inspection
                    ),
                    "重要会议": self._clean_html_for_display(record.important_meeting),
                    "大项活动": self._clean_html_for_display(record.major_activity),
                    "演训任务": self._clean_html_for_display(record.training_task),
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
                key=mk(self.key_prefix, f"table_{reset_counter}"),
                column_config={
                    "序号": st.column_config.NumberColumn("序号", width="small"),
                    "年份": st.column_config.NumberColumn("年份", width="small"),
                    "月份": st.column_config.TextColumn("月份", width="small"),
                    "第几周": st.column_config.TextColumn("第几周", width="small"),
                    "上级检查": st.column_config.TextColumn("上级检查", width="medium"),
                    "重要会议": st.column_config.TextColumn("重要会议", width="medium"),
                    "大项活动": st.column_config.TextColumn("大项活动", width="medium"),
                    "演训任务": st.column_config.TextColumn("演训任务", width="medium"),
                    "ID": None,  # 隐藏ID列
                },
            )

            # 处理选择
            if event.selection.rows:
                selected_indices = event.selection.rows
                st.session_state.selected_important_matter_records = [
                    records[i] for i in selected_indices
                ]
            else:
                st.session_state.selected_important_matter_records = []

        except Exception as e:
            st.error(f"pandas表格显示错误: {str(e)}")

    @st.dialog("新增重要事项记录", width="large")
    def _show_add_record_dialog(self) -> None:
        """显示新增记录对话框"""
        try:
            # 基本信息
            st.subheader("基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                current_year = datetime.now().year
                year_options = list(range(current_year - 2, current_year + 3))
                year = st.selectbox(
                    "年份 *", options=year_options, index=2
                )  # 默认当前年份
                year_error_placeholder = st.empty()

            with col2:
                month_options = list(range(1, 13))
                month = st.selectbox(
                    "月份 *", options=month_options, index=datetime.now().month - 1
                )
                month_error_placeholder = st.empty()

            with col3:
                week_options = list(range(1, 6))
                week = st.selectbox("第几周 *", options=week_options, index=0)
                week_error_placeholder = st.empty()

            # 重要事项内容（使用富文本编辑器）
            st.subheader("重要事项内容")

            st.markdown("**上级检查**")
            superior_inspection = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_superior_inspection"),
                placeholder="请输入上级检查相关内容...",
                value=None,
            )

            st.markdown("**大项活动**")
            major_activity = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_major_activity"),
                placeholder="请输入大项活动相关内容...",
                value=None,
            )

            st.markdown("**重要会议**")
            important_meeting = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_important_meeting"),
                placeholder="请输入重要会议相关内容...",
                value=None,
            )

            st.markdown("**演训任务**")
            training_task = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_training_task"),
                placeholder="请输入演训任务相关内容...",
                value=None,
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "保存", type="primary", key=mk(self.key_prefix, "save_add")
                ):
                    # 清除之前的错误消息
                    year_error_placeholder.empty()
                    month_error_placeholder.empty()
                    week_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not year:
                        validation_errors["year"] = "请选择年份"

                    if not month:
                        validation_errors["month"] = "请选择月份"

                    if not week:
                        validation_errors["week"] = "请选择周数"

                    if validation_errors:
                        # 创建错误占位符字典
                        error_placeholders = {
                            "year": year_error_placeholder,
                            "month": month_error_placeholder,
                            "week": week_error_placeholder,
                        }

                        # 显示验证错误
                        self._display_validation_errors(
                            validation_errors, error_placeholders
                        )
                        return

                    try:
                        # 创建记录
                        record_data = {
                            "year": year,
                            "month": month,
                            "week": week,
                            "superior_inspection": superior_inspection,
                            "important_meeting": important_meeting,
                            "major_activity": major_activity,
                            "training_task": training_task,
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

                        st.toast("✅ 重要事项记录创建成功！", icon="✅")
                        st.session_state.important_table_reset_counter = (
                            st.session_state.get("important_table_reset_counter", 0) + 1
                        )
                        st.rerun()

                    except Exception as e:
                        st.toast(f"❌ 创建失败：{str(e)}", icon="❌")

            with col_submit2:
                if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_add")):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看重要事项记录", width="large")
    def _show_view_record_dialog(self, record_id: int) -> None:
        """显示查看记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input(
                    "年份", value=str(record.year) if record.year else "", disabled=True
                )

            with col2:
                st.text_input(
                    "月份",
                    value=f"{record.month}月" if record.month else "",
                    disabled=True,
                )

            with col3:
                st.text_input(
                    "第几周",
                    value=f"第{record.week}周" if record.week else "",
                    disabled=True,
                )

            # 重要事项内容
            st.subheader("重要事项内容")

            st.markdown("**上级检查**")
            if record.superior_inspection:
                st.html(record.superior_inspection)
            else:
                st.write("无")

            st.markdown("**大项活动**")
            if record.major_activity:
                st.html(record.major_activity)
            else:
                st.write("无")

            st.markdown("**重要会议**")
            if record.important_meeting:
                st.html(record.important_meeting)
            else:
                st.write("无")

            st.markdown("**演训任务**")
            if record.training_task:
                st.html(record.training_task)
            else:
                st.write("无")

            # 系统信息
            st.subheader("系统信息")
            col6, col7 = st.columns(2)
            with col6:
                st.text_input(
                    "创建时间",
                    value=(
                        record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if record.created_at
                        else ""
                    ),
                    disabled=True,
                )
            with col7:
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

    @st.dialog("编辑重要事项记录", width="large")
    def _show_edit_record_dialog(self, record_id: int) -> None:
        """显示编辑记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                current_year = datetime.now().year
                year_options = list(range(current_year - 5, current_year + 5))
                year_index = (
                    year_options.index(record.year)
                    if record.year in year_options
                    else 0
                )
                year = st.selectbox("年份 *", options=year_options, index=year_index)
                year_error_placeholder = st.empty()

            with col2:
                month_options = list(range(1, 13))
                month_index = month_options.index(record.month) if record.month else 0
                month = st.selectbox("月份 *", options=month_options, index=month_index)
                month_error_placeholder = st.empty()

            with col3:
                week_options = list(range(1, 6))
                week_index = week_options.index(record.week) if record.week else 0
                week = st.selectbox("第几周 *", options=week_options, index=week_index)
                week_error_placeholder = st.empty()

            # 重要事项内容（使用富文本编辑器）
            st.subheader("重要事项内容")

            st.markdown("**上级检查**")
            superior_inspection = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_superior_inspection"),
                placeholder="请输入上级检查相关内容...",
                value=record.superior_inspection or "",
            )

            st.markdown("**大项活动**")
            major_activity = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_major_activity"),
                placeholder="请输入大项活动相关内容...",
                value=record.major_activity or "",
            )

            st.markdown("**重要会议**")
            important_meeting = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_important_meeting"),
                placeholder="请输入重要会议相关内容...",
                value=record.important_meeting or "",
            )

            st.markdown("**演训任务**")
            training_task = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_training_task"),
                placeholder="请输入演训任务相关内容...",
                value=record.training_task or "",
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "✅ 保存修改", type="primary", key=mk(self.key_prefix, "save_edit")
                ):
                    # 清除之前的错误消息
                    year_error_placeholder.empty()
                    month_error_placeholder.empty()
                    week_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not year:
                        validation_errors["year"] = "请选择年份"

                    if not month:
                        validation_errors["month"] = "请选择月份"

                    if not week:
                        validation_errors["week"] = "请选择周数"

                    if validation_errors:
                        # 创建错误占位符字典
                        error_placeholders = {
                            "year": year_error_placeholder,
                            "month": month_error_placeholder,
                            "week": week_error_placeholder,
                        }

                        # 显示验证错误
                        self._display_validation_errors(
                            validation_errors, error_placeholders
                        )
                        return

                    try:
                        # 准备更新数据
                        update_data = {
                            "year": year,
                            "month": month,
                            "week": week,
                            "superior_inspection": superior_inspection,
                            "important_meeting": important_meeting,
                            "major_activity": major_activity,
                            "training_task": training_task,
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

                        st.toast("✅ 重要事项记录更新成功！", icon="✅")
                        st.session_state.important_table_reset_counter = (
                            st.session_state.get("important_table_reset_counter", 0) + 1
                        )
                        st.rerun()

                    except Exception as e:
                        st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

            with col_submit2:
                if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_edit")):
                    st.rerun()

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    @st.dialog("确认删除", width="medium")
    def _show_single_delete_confirmation(self, record: ImportantMatterRecord) -> None:
        """显示单个记录删除确认对话框"""
        st.write(
            f"确定要删除 **{record.year}年{record.month}月第{record.week}周** 的重要事项记录吗？"
        )
        st.write("此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    if self.record_service.delete_record(record.id):
                        st.toast(
                            f"✅ 已删除重要事项记录: {record.year}年{record.month}月第{record.week}周",
                            icon="✅",
                        )
                        # 清空选择状态
                        st.session_state.selected_important_matter_records = []
                        st.session_state.important_table_reset_counter = (
                            st.session_state.get("important_table_reset_counter", 0) + 1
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
        selected_records = st.session_state.selected_important_matter_records
        record_count = len(selected_records)

        st.write(f"确定要删除选中的 **{record_count}** 条重要事项记录吗？")
        st.write("此操作不可撤销。")

        # 显示将要删除的记录
        with st.expander("查看将要删除的记录"):
            for record in selected_records:
                st.write(f"- {record.year}年{record.month}月第{record.week}周")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    success_count = 0
                    for record in selected_records:
                        if self.record_service.delete_record(record.id):
                            success_count += 1

                    st.toast(f"✅ 已删除 {success_count} 条重要事项记录", icon="✅")
                    # 清空选择状态
                    st.session_state.selected_important_matter_records = []
                    st.session_state.important_table_reset_counter = (
                        st.session_state.get("important_table_reset_counter", 0) + 1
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
important_matter_record_page = ImportantMatterRecordPage()


def show_important_matter_record():
    """显示重要事项登记页面的入口函数"""
    important_matter_record_page.render()
    important_matter_record_page.render()
