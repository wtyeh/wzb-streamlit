"""
重要事项登记页面 - 严格参考militia_equipment_register.py样式
"""

import re
from datetime import date, datetime
from typing import List

import streamlit as st
import pandas as pd

from ..utils.key_helpers import mk
from ..utils.config import get_config_loader

from ..models.important_matter_record import ImportantMatterRecord
from ..services.important_matter_record_service import important_matter_record_service
from ..utils.chinese_quill_editor import ChineseQuillEditor


class ImportantMatterRecordPage:
    """重要事项登记页面类"""

    def __init__(self):
        self.record_service = important_matter_record_service
        # centralized config loader for selectbox options
        self.config = get_config_loader()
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

        # 年/月/周使用页面级key前缀
        year_key = mk(self.key_prefix, "filter_year")
        month_key = mk(self.key_prefix, "filter_month")
        week_key = mk(self.key_prefix, "filter_week")

        year_val = st.session_state.get(year_key, None)
        month_val = st.session_state.get(month_key, None)
        week_val = st.session_state.get(week_key, None)

        # 如果值为 "全部" 或 None，则不作为筛选条件
        if year_val is not None and year_val != "全部":
            try:
                filters["year"] = int(year_val)
            except Exception:
                filters["year"] = year_val

        if month_val is not None and month_val != "全部":
            try:
                filters["month"] = int(month_val)
            except Exception:
                filters["month"] = month_val

        if week_val is not None and week_val != "全部":
            try:
                filters["week"] = int(week_val)
            except Exception:
                filters["week"] = week_val

        # 文本筛选条件使用相同前缀的key
        superior_key = mk(self.key_prefix, "filter_superior_inspection")
        important_meeting_key = mk(self.key_prefix, "filter_important_meeting")
        major_activity_key = mk(self.key_prefix, "filter_major_activity")
        training_task_key = mk(self.key_prefix, "filter_training_task")

        superior_val = st.session_state.get(superior_key, "")
        important_meeting_val = st.session_state.get(important_meeting_key, "")
        major_activity_val = st.session_state.get(major_activity_key, "")
        training_task_val = st.session_state.get(training_task_key, "")

        if superior_val and isinstance(superior_val, str) and superior_val.strip():
            filters["superior_inspection"] = superior_val.strip()
        if important_meeting_val and isinstance(important_meeting_val, str) and important_meeting_val.strip():
            filters["important_meeting"] = important_meeting_val.strip()
        if major_activity_val and isinstance(major_activity_val, str) and major_activity_val.strip():
            filters["major_activity"] = major_activity_val.strip()
        if training_task_val and isinstance(training_task_val, str) and training_task_val.strip():
            filters["training_task"] = training_task_val.strip()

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
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table"), width="stretch"
                ):
                    self._show_add_record_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(st.session_state.selected_important_matter_records)

            with col2:
                if st.button(
                    "👁️ 查看",
                    disabled=selected_count != 1,
                    key=mk(self.key_prefix, "view_btn_table"),
                    width="stretch"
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
                    width="stretch"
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
                    width="stretch"
                ):
                    if selected_count > 0:
                        self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table"), width="stretch"):
                    st.session_state.selected_important_matter_records = []
                    st.session_state.important_table_reset_counter = (
                        st.session_state.get("important_table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                total_count = len(records)
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    if total_count and total_count != len(filtered_records):
                        st.metric("筛选", len(filtered_records), delta=f"共{total_count}")
                    else:
                        st.metric("总共", len(filtered_records))
                with col6_2:
                    st.metric("已选中", selected_count)

        except Exception as e:
            st.error(f"表格渲染错误: {str(e)}")

    def _render_filters(self):
        """渲染筛选器"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("important_reset_filters", False)
        if reset_filters:
            st.session_state.important_reset_filters = False

        # 预先构建选项并确保 session_state 中存在有效的初始值，避免 Streamlit 显示 "Choose an option"
        current_year = datetime.now().year
        year_options = ["全部"] + list(range(current_year, current_year - 30, -1))
        month_options = ["全部"] + list(range(1, 13))
        week_options = ["全部"] + list(range(1, 6))

        year_key = mk(self.key_prefix, "filter_year")
        month_key = mk(self.key_prefix, "filter_month")
        week_key = mk(self.key_prefix, "filter_week")

        # 如果需要重置，或 session_state 中没有值或值无效，则初始化为 "全部"
        if reset_filters or year_key not in st.session_state or st.session_state.get(year_key) not in year_options:
            st.session_state[year_key] = "全部"
        if reset_filters or month_key not in st.session_state or st.session_state.get(month_key) not in month_options:
            st.session_state[month_key] = "全部"
        if reset_filters or week_key not in st.session_state or st.session_state.get(week_key) not in week_options:
            st.session_state[week_key] = "全部"

        with st.expander("🔍 筛选条件", expanded=False):
            col1, col2, col3 = st.columns(3)

            with col1:
                year_filter = st.selectbox(
                    "年份",
                    options=year_options,
                    key=year_key,
                    format_func=lambda x: str(x),
                )

            with col2:
                month_filter = st.selectbox(
                    "月份",
                    options=month_options,
                    key=month_key,
                    format_func=lambda x: f"{x}月" if isinstance(x, int) else str(x),
                )

            with col3:
                week_filter = st.selectbox(
                    "第几周",
                    options=week_options,
                    key=week_key,
                    format_func=lambda x: f"第{x}周" if isinstance(x, int) else str(x),
                )

            col4, col5, col6 = st.columns(3)
            with col4:
                superior_inspection_filter = st.text_input(
                    "上级检查",
                    value=("" if reset_filters else st.session_state.get(mk(self.key_prefix, "filter_superior_inspection"), "")),
                    key=mk(self.key_prefix, "filter_superior_inspection")
                )
            with col5:
                important_meeting_filter = st.text_input(
                    "重要会议",
                    value=("" if reset_filters else st.session_state.get(mk(self.key_prefix, "filter_important_meeting"), "")),
                    key=mk(self.key_prefix, "filter_important_meeting")
                )
            with col6:
                major_activity_filter = st.text_input(
                    "大项活动",
                    value=("" if reset_filters else st.session_state.get(mk(self.key_prefix, "filter_major_activity"), "")),
                    key=mk(self.key_prefix, "filter_major_activity")
                )

            col7, col8, col9 = st.columns(3)
            with col7:
                training_task_filter = st.text_input(
                    "演训任务",
                    value=("" if reset_filters else st.session_state.get(mk(self.key_prefix, "filter_training_task"), "")),
                    key=mk(self.key_prefix, "filter_training_task")
                )

            # 清空筛选按钮
            filter_keys = [
                mk(self.key_prefix, "filter_year"),
                mk(self.key_prefix, "filter_month"),
                mk(self.key_prefix, "filter_week"),
                mk(self.key_prefix, "filter_superior_inspection"),
                mk(self.key_prefix, "filter_important_meeting"),
                mk(self.key_prefix, "filter_major_activity"),
                mk(self.key_prefix, "filter_training_task"),
            ]
            if st.button("🗑️ 清空筛选", key=mk(self.key_prefix, "clear_filters")):
                for k in filter_keys:
                    if k in st.session_state:
                        del st.session_state[k]
                st.session_state.important_reset_filters = True
                st.rerun()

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
                width="stretch",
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

    @st.dialog("新增记录", width="large")
    def _show_add_record_dialog(self) -> None:
        """显示新增记录对话框"""
        try:
            # 基本信息
            st.header("基本信息")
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
            st.header("重要事项内容")

            st.subheader("**上级检查**")
            superior_inspection = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_superior_inspection"),
                placeholder="请输入上级检查相关内容...",
                value=None,
            )

            st.subheader("**大项活动**")
            major_activity = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_major_activity"),
                placeholder="请输入大项活动相关内容...",
                value=None,
            )

            st.subheader("**重要会议**")
            important_meeting = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_important_meeting"),
                placeholder="请输入重要会议相关内容...",
                value=None,
            )

            st.subheader("**演训任务**")
            training_task = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "add_training_task"),
                placeholder="请输入演训任务相关内容...",
                value=None,
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "✅ 保存", type="primary", key=mk(self.key_prefix, "save_add"), width="stretch"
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
                if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_add"), width="stretch"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看记录", width="large")
    def _show_view_record_dialog(self, record_id: int) -> None:
        """显示查看记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.header("基本信息")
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
            st.header("重要事项内容")

            st.subheader("**上级检查**")
            if record.superior_inspection:
                st.html(record.superior_inspection)
            else:
                st.write("无")

            st.subheader("**大项活动**")
            if record.major_activity:
                st.html(record.major_activity)
            else:
                st.write("无")

            st.subheader("**重要会议**")
            if record.important_meeting:
                st.html(record.important_meeting)
            else:
                st.write("无")

            st.subheader("**演训任务**")
            if record.training_task:
                st.html(record.training_task)
            else:
                st.write("无")

            # 系统信息
            st.header("系统信息")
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
            if st.button("❌ 取消", width="stretch"):
                st.rerun()

        except Exception as e:
            st.error(f"显示记录详情时发生错误: {str(e)}")

    @st.dialog("编辑记录", width="large")
    def _show_edit_record_dialog(self, record_id: int) -> None:
        """显示编辑记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.header("基本信息")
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
            st.header("重要事项内容")

            st.subheader("**上级检查**")
            superior_inspection = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_superior_inspection"),
                placeholder="请输入上级检查相关内容...",
                value=record.superior_inspection or "",
            )

            st.subheader("**大项活动**")
            major_activity = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_major_activity"),
                placeholder="请输入大项活动相关内容...",
                value=record.major_activity or "",
            )

            st.subheader("**重要会议**")
            important_meeting = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_important_meeting"),
                placeholder="请输入重要会议相关内容...",
                value=record.important_meeting or "",
            )

            st.subheader("**演训任务**")
            training_task = ChineseQuillEditor.render_editor(
                key=mk(self.key_prefix, "edit_training_task"),
                placeholder="请输入演训任务相关内容...",
                value=record.training_task or "",
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "✅ 保存", type="primary", key=mk(self.key_prefix, "save_edit"), width="stretch"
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
                if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_edit"), width="stretch"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    @st.dialog("删除确认", width="medium")
    def _show_delete_confirmation(self) -> None:
        """显示删除确认对话框"""
        selected_records = st.session_state.selected_important_matter_records
        record_count = len(selected_records)

        st.warning(f"确定要删除选中的 **{record_count}** 条记录吗？此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 确认", type="primary", width="stretch"):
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
            if st.button("❌ 取消", width="stretch"):
                st.rerun()

    def _display_validation_errors(self, validation_errors, error_placeholders):
        """显示验证错误信息"""
        for field_name, error_msg in validation_errors.items():
            if field_name in error_placeholders:
                error_placeholders[field_name].error(f"❌ {error_msg}")

        # 使用toast显示总体提示
        error_count = len(validation_errors)
        st.toast(f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️")


# 创建页面实例
important_matter_record_page = ImportantMatterRecordPage()


def show_important_matter_record():
    """显示重要事项登记页面的入口函数"""
    important_matter_record_page.render()
