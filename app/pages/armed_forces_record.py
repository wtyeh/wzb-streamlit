"""
武装要事记录本页面 - 严格参考militia_equipment_register.py样式
"""

import base64
import csv
import io
import json
import mimetypes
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

from ..models.armed_forces_record import ArmedForcesRecord
from ..services.armed_forces_record_service import armed_forces_record_service
from ..utils.chinese_quill_editor import ChineseQuillEditor


class ArmedForcesRecordPage:
    """武装要事记录本页面类"""

    def __init__(self):
        self.record_service = armed_forces_record_service
        # 初始化session state
        if "selected_armed_forces_records" not in st.session_state:
            st.session_state.selected_armed_forces_records = []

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
        """渲染武装要事记录本页面"""
        st.header("🔒 武装要事记录本")

        self._render_records_list()

    def _render_records_list(self):
        """渲染记录列表页面"""
        try:
            # 获取所有记录
            registers = self.record_service.get_all_records()

            if not registers:
                st.info('暂无武装要事记录数据，请点击"新增"按钮添加数据')
                if st.button("➕ 新增记录", type="primary"):
                    self._show_add_record_dialog()
                return

            # 清空选择状态（如果表格重置）
            if st.session_state.get("table_reset_counter", 0) > 0:
                st.session_state.selected_armed_forces_records = []

            # 筛选功能
            filters = self._render_filters()
            if filters:
                filtered_records = self.record_service.search_records(**filters)
            else:
                filtered_records = registers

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
                if st.button("➕ 新增", type="primary"):
                    self._show_add_record_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(st.session_state.selected_armed_forces_records)

            with col2:
                if st.button("�️ 查看", disabled=selected_count != 1):
                    if selected_count == 1:
                        self._show_view_record_dialog(
                            st.session_state.selected_armed_forces_records[0].id
                        )

            with col3:
                if st.button("✏️ 编辑", disabled=selected_count != 1):
                    if selected_count == 1:
                        self._show_edit_record_dialog(
                            st.session_state.selected_armed_forces_records[0].id
                        )

            with col4:
                if st.button("🗑️ 删除", disabled=selected_count == 0):
                    if selected_count > 0:
                        if selected_count == 1:
                            self._show_single_delete_confirmation(
                                st.session_state.selected_armed_forces_records[0]
                            )
                        else:
                            self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置"):
                    st.session_state.selected_armed_forces_records = []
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
                name_filter = st.text_input("名称", key="armed_forces_name_filter")
                if name_filter:
                    filters["name"] = name_filter

            with col2:
                location_filter = st.text_input(
                    "地点", key="armed_forces_location_filter"
                )
                if location_filter:
                    filters["location"] = location_filter

            with col3:
                personnel_filter = st.text_input(
                    "人员", key="armed_forces_personnel_filter"
                )
                if personnel_filter:
                    filters["personnel"] = personnel_filter

            # 时间范围筛选
            st.subheader("时间范围筛选")
            col4, col5 = st.columns(2)

            with col4:
                start_date = st.date_input(
                    "开始日期", value=None, key="armed_forces_start_date_filter"
                )
                if start_date:
                    filters["start_date"] = datetime.combine(
                        start_date, datetime.min.time()
                    )

            with col5:
                end_date = st.date_input(
                    "结束日期", value=None, key="armed_forces_end_date_filter"
                )
                if end_date:
                    filters["end_date"] = datetime.combine(
                        end_date, datetime.max.time()
                    )

            # 设备筛选
            equipment_filter = st.text_input(
                "动用装备", key="armed_forces_equipment_filter"
            )
            if equipment_filter:
                filters["equipment_used"] = equipment_filter

            # 清空按钮
            if st.button("清空筛选", key="clear_armed_forces_filters"):
                # 清除所有筛选相关的session state
                filter_keys = [
                    "armed_forces_name_filter",
                    "armed_forces_location_filter",
                    "armed_forces_personnel_filter",
                    "armed_forces_start_date_filter",
                    "armed_forces_end_date_filter",
                    "armed_forces_equipment_filter",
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
        self, records: List[ArmedForcesRecord], reset_counter: int
    ):
        """使用pandas渲染表格"""
        try:
            # 准备表格数据
            table_data = []
            for i, record in enumerate(records):
                row = {
                    "序号": i + 1,
                    "名称": record.name or "",
                    "发生时间": (
                        record.occurrence_time.strftime("%Y-%m-%d %H:%M")
                        if record.occurrence_time
                        else ""
                    ),
                    "星期几": record.day_of_week or "",
                    "天气": record.weather or "",
                    "记录人": record.recorder or "",
                    "地点": record.location or "",
                    "人员": record.personnel or "",
                    "动用装备": record.equipment_used or "",
                    "简要经过": self._clean_html_for_display(record.brief_process, 50),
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
                key=f"armed_forces_records_table_{reset_counter}",
                column_config={
                    "序号": st.column_config.NumberColumn("序号", width="small"),
                    "ID": None,  # 隐藏ID列
                },
            )

            # 处理选择
            if event.selection.rows:
                selected_indices = event.selection.rows
                st.session_state.selected_armed_forces_records = [
                    records[i] for i in selected_indices
                ]
            else:
                st.session_state.selected_armed_forces_records = []

        except Exception as e:
            st.error(f"pandas表格显示错误: {str(e)}")

    def _show_selected_records_actions(self):
        """显示选中记录的操作按钮"""
        selected_count = len(st.session_state.selected_armed_forces_records)
        st.info(f"已选中 {selected_count} 条记录")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📝 批量编辑", use_container_width=True):
                st.info("批量编辑功能开发中...")

        with col2:
            if st.button("🗑️ 批量删除", use_container_width=True):
                self._batch_delete_records()

        with col3:
            if st.button("📤 导出选中", use_container_width=True):
                self._export_selected_records()

        # 显示选中记录的详细操作
        for record in st.session_state.selected_armed_forces_records:
            with st.expander(f"📋 {record.name} - 操作"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    if st.button(f"📝 编辑", key=f"edit_selected_{record.id}"):
                        self._show_edit_record_dialog_hyperlink(record.id)

                with col2:
                    if st.button(f"📋 详情", key=f"detail_selected_{record.id}"):
                        self._show_record_detail_dialog(record)

                with col3:
                    if st.button(f"🗑️ 删除", key=f"delete_selected_{record.id}"):
                        self._delete_record(record.id)

    @st.dialog("新增武装要事记录", width="large")
    def _show_add_record_dialog(self) -> None:
        """显示新增武装要事记录对话框"""
        try:
            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input("名称 *", placeholder="请输入要事名称")
                name_error_placeholder = st.empty()

                # 发生时间
                occurrence_date = st.date_input(
                    "发生日期", value=None, key="add_occurrence_date"
                )

                # 自动计算星期几（只需要日期即可）
                day_of_week = ""
                if occurrence_date:
                    weekdays = [
                        "星期一",
                        "星期二",
                        "星期三",
                        "星期四",
                        "星期五",
                        "星期六",
                        "星期日",
                    ]
                    day_of_week = weekdays[occurrence_date.weekday()]

                # 星期几显示框（自动计算，禁用输入）
                st.text_input(
                    "星期几",
                    value=day_of_week,
                    disabled=True,
                    key="add_day_of_week",
                    help="根据选择的日期自动计算",
                )
                occurrence_time_input = st.time_input(
                    "发生时间", value=None, key="add_occurrence_time"
                )
                occurrence_time_error_placeholder = st.empty()

                # 组合日期和时间
                occurrence_time = None
                if occurrence_date and occurrence_time_input:
                    occurrence_time = datetime.combine(
                        occurrence_date, occurrence_time_input
                    )

                personnel = st.text_area("人员 *", placeholder="请输入参与人员信息")
                personnel_error_placeholder = st.empty()

                with col2:
                    location = st.text_input("地点 *", placeholder="请输入发生地点")
                    location_error_placeholder = st.empty()

                    # 记录人
                    recorder = st.text_input("记录人", placeholder="请输入记录人姓名")

                    # 天气
                    weather_options = [
                        "晴",
                        "多云",
                        "阴",
                        "小雨",
                        "中雨",
                        "大雨",
                        "暴雨",
                        "雷阵雨",
                        "小雪",
                        "中雪",
                        "大雪",
                        "雾",
                        "霾",
                        "沙尘",
                    ]
                    weather = st.selectbox(
                        "天气",
                        options=[""] + weather_options,
                        help="选择当天的天气状况",
                    )

                    equipment_used = st.text_area(
                        "动用装备", placeholder="请输入动用的装备器材"
                    )

            # 简要经过（使用富文本编辑器）
            st.subheader("简要经过")
            brief_process = ChineseQuillEditor.render_editor(
                key="add_record_brief_process",
                placeholder="请输入简要经过...",
                value=None,
            )

            # 佐证资料上传
            st.subheader("佐证资料")
            uploaded_files = st.file_uploader(
                "选择相关图片、文档等佐证资料",
                accept_multiple_files=True,
                type=["png", "jpg", "jpeg", "gif", "pdf", "doc", "docx", "txt"],
                key="add_attachments",
            )

            # 显示已选择的文件
            if uploaded_files:
                st.write("**已选择的附件：**")
                for i, uploaded_file in enumerate(uploaded_files):
                    # 计算文件大小
                    file_size_mb = (
                        uploaded_file.size / (1024 * 1024)
                        if uploaded_file.size > 0
                        else 0
                    )

                    # 显示文件信息和预览下载链接
                    if file_size_mb > 0:
                        st.markdown(
                            f"📎 **{uploaded_file.name}** ({uploaded_file.type}, {file_size_mb:.2f}MB)"
                        )
                    else:
                        st.markdown(
                            f"📎 **{uploaded_file.name}** ({uploaded_file.type})"
                        )

                    # 创建预览下载链接
                    try:
                        import base64
                        import mimetypes

                        # 读取文件数据
                        file_data = uploaded_file.read()
                        uploaded_file.seek(0)  # 重置文件指针

                        # 获取MIME类型
                        mime_type = (
                            uploaded_file.type
                            or mimetypes.guess_type(uploaded_file.name)[0]
                            or "application/octet-stream"
                        )

                        # 编码文件数据
                        file_b64 = base64.b64encode(file_data).decode()
                        data_url = f"data:{mime_type};base64,{file_b64}"

                        # 显示下载链接
                        st.markdown(
                            f'<a href="{data_url}" download="{uploaded_file.name}" style="color: #1f77b4; text-decoration: none; font-size: 14px;">🔗 点击预览下载</a>',
                            unsafe_allow_html=True,
                        )
                    except Exception as e:
                        st.write(f"⚠️ 无法生成预览链接")

                    if i < len(uploaded_files) - 1:
                        st.divider()
            else:
                st.info("📎 暂未选择附件")

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button("保存", type="primary", key="save_add_record"):
                    # 清除之前的错误消息
                    name_error_placeholder.empty()

                    # 收集验证错误
                    validation_errors = {}

                    # 验证必填字段
                    if not name or not name.strip():
                        validation_errors["name"] = "请输入要事名称"

                    if not occurrence_time:
                        validation_errors["occurrence_time"] = "请选择发生时间"

                    if not location or not location.strip():
                        validation_errors["location"] = "请输入发生地点"

                    if not personnel or not personnel.strip():
                        validation_errors["personnel"] = "请输入参与人员信息"

                    if validation_errors:
                        # 创建错误占位符字典
                        error_placeholders = {
                            "name": name_error_placeholder,
                            "occurrence_time": occurrence_time_error_placeholder,
                            "location": location_error_placeholder,
                            "personnel": personnel_error_placeholder,
                        }

                        # 使用新的方法显示验证错误
                        self._display_validation_errors(
                            validation_errors, error_placeholders
                        )
                        return

                    try:
                        # 创建记录（先创建记录以获取ID）
                        record_data = {
                            "name": name.strip(),
                            "occurrence_time": occurrence_time,
                            "day_of_week": day_of_week,
                            "weather": weather if weather else None,
                            "recorder": recorder.strip() if recorder else None,
                            "location": location.strip(),
                            "personnel": personnel.strip(),
                            "equipment_used": (
                                equipment_used.strip() if equipment_used else None
                            ),
                            "brief_process": brief_process,
                            "attachments": "[]",  # 先创建空附件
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

                        # 处理附件文件保存
                        attachments_data = []
                        if uploaded_files:
                            for uploaded_file in uploaded_files:
                                # 保存文件到磁盘
                                file_path = self.record_service.save_attachment_file(
                                    new_record.id,
                                    uploaded_file,
                                    uploaded_file.name,
                                )

                                attachment_info = {
                                    "filename": uploaded_file.name,
                                    "size": uploaded_file.size,
                                    "type": uploaded_file.type,
                                    "upload_time": datetime.now().isoformat(),
                                    "file_path": file_path,
                                }
                                attachments_data.append(attachment_info)

                            # 更新记录的附件信息
                            if attachments_data:
                                self.record_service.update_record(
                                    new_record.id, {"attachments": attachments_data}
                                )

                        st.toast("✅ 武装要事记录创建成功！", icon="✅")
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()

                    except Exception as e:
                        st.toast(f"❌ 创建失败：{str(e)}", icon="❌")

            with col_submit2:
                if st.button("取消", key="cancel_add_record"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看武装要事记录", width="large")
    def _show_view_record_dialog(self, record_id: int) -> None:
        """显示查看武装要事记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("名称", value=record.name or "", disabled=True)
                st.text_input(
                    "发生时间",
                    value=(
                        record.occurrence_time.strftime("%Y-%m-%d %H:%M")
                        if record.occurrence_time
                        else ""
                    ),
                    disabled=True,
                )
                st.text_input("星期几", value=record.day_of_week or "", disabled=True)
                st.text_area(
                    "人员", value=record.personnel or "", disabled=True, height=100
                )

            with col2:
                st.text_input("地点", value=record.location or "", disabled=True)
                st.text_input("天气", value=record.weather or "", disabled=True)
                st.text_input("记录人", value=record.recorder or "", disabled=True)
                st.text_area(
                    "动用装备",
                    value=record.equipment_used or "",
                    disabled=True,
                    height=100,
                )

            # 简要经过
            st.subheader("简要经过")
            if record.brief_process:
                st.html(record.brief_process)
            else:
                st.write("无")

            # 佐证资料
            attachments = self.record_service.parse_attachments(record)
            if attachments:
                st.subheader("佐证资料")
                for i, attachment in enumerate(attachments):
                    col_file, col_download = st.columns([3, 1])
                    with col_file:
                        st.write(
                            f"📎 {attachment.get('filename', f'附件{i+1}')} ({attachment.get('type', 'unknown')})"
                        )
                    with col_download:
                        self._render_download_button(record.id, attachment, f"view_{i}")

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

    @st.dialog("编辑武装要事记录", width="large")
    def _show_edit_record_dialog(self, record_id: int) -> None:
        """显示编辑武装要事记录对话框（使用超链接下载）"""
        # 直接调用实现方法
        self._show_edit_record_dialog_hyperlink_impl(record_id)

    def _show_edit_record_dialog_hyperlink_impl(self, record_id: int) -> None:
        """显示编辑武装要事记录对话框（使用直接超链接下载）"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 初始化session state来跟踪要删除的附件
            if f"attachments_to_delete_{record_id}" not in st.session_state:
                st.session_state[f"attachments_to_delete_{record_id}"] = set()

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input(
                    "名称 *", value=record.name or "", placeholder="请输入要事名称"
                )
                name_error_placeholder = st.empty()

                # 发生时间
                occurrence_date = st.date_input(
                    "发生日期",
                    value=(
                        record.occurrence_time.date()
                        if record.occurrence_time
                        else None
                    ),
                    key="edit_occurrence_date",
                )

                # 自动计算星期几（只需要日期即可）
                day_of_week = ""
                if occurrence_date:
                    weekdays = [
                        "星期一",
                        "星期二",
                        "星期三",
                        "星期四",
                        "星期五",
                        "星期六",
                        "星期日",
                    ]
                    day_of_week = weekdays[occurrence_date.weekday()]
                else:
                    # 如果没有选择日期，使用原有的星期几值
                    day_of_week = record.day_of_week or ""

                # 星期几显示框（自动计算，禁用输入）
                st.text_input(
                    "星期几",
                    value=day_of_week,
                    disabled=True,
                    key=f"edit_day_of_week_{record_id}",
                    help="根据选择的日期自动计算",
                )
                occurrence_time_input = st.time_input(
                    "发生时间",
                    value=(
                        record.occurrence_time.time()
                        if record.occurrence_time
                        else None
                    ),
                    key="edit_occurrence_time",
                )
                occurrence_time_error_placeholder = st.empty()

                # 组合日期和时间
                occurrence_time = None
                if occurrence_date and occurrence_time_input:
                    occurrence_time = datetime.combine(
                        occurrence_date, occurrence_time_input
                    )

                personnel = st.text_area(
                    "人员 *",
                    value=record.personnel or "",
                    placeholder="请输入参与人员信息",
                )
                personnel_error_placeholder = st.empty()

                with col2:
                    location = st.text_input(
                        "地点 *",
                        value=record.location or "",
                        placeholder="请输入发生地点",
                    )
                    location_error_placeholder = st.empty()

                    # 记录人
                    recorder = st.text_input(
                        "记录人",
                        value=record.recorder or "",
                        placeholder="请输入记录人姓名",
                    )

                    # 天气
                    weather_options = [
                        "晴",
                        "多云",
                        "阴",
                        "小雨",
                        "中雨",
                        "大雨",
                        "暴雨",
                        "雷阵雨",
                        "小雪",
                        "中雪",
                        "大雪",
                        "雾",
                        "霾",
                        "沙尘",
                    ]
                    current_weather = record.weather or ""
                    weather_index = 0
                    if current_weather in weather_options:
                        weather_index = weather_options.index(current_weather) + 1
                    weather = st.selectbox(
                        "天气",
                        options=[""] + weather_options,
                        index=weather_index,
                        help="选择当天的天气状况",
                    )

                    equipment_used = st.text_area(
                        "动用装备",
                        value=record.equipment_used or "",
                        placeholder="请输入动用的装备器材",
                    )

            # 简要经过（使用富文本编辑器）
            st.subheader("简要经过")
            brief_process = ChineseQuillEditor.render_editor(
                key="edit_record_brief_process",
                placeholder="请输入简要经过...",
                value=record.brief_process or "",
            )

            # 佐证资料
            st.subheader("佐证资料")

            # 显示现有附件
            existing_attachments = self.record_service.parse_attachments(record)

            if existing_attachments:
                st.write("**当前附件：**")

                # 初始化删除状态字典
                attachments_to_delete_indices = []

                # 列出所有附件供用户查看和下载
                for i, attachment in enumerate(existing_attachments):
                    filename = attachment.get("filename", f"附件{i+1}")
                    file_size = attachment.get("size", 0)
                    file_type = attachment.get("type", "unknown")
                    file_path = attachment.get("file_path")

                    # 创建两列布局：附件信息 + 删除复选框
                    col_attachment, col_delete = st.columns([4, 1])

                    with col_attachment:
                        # 显示文件信息和下载链接
                        if file_path and os.path.exists(file_path):
                            try:
                                with open(file_path, "rb") as file:
                                    file_data = file.read()

                                import base64
                                import mimetypes

                                # 获取MIME类型
                                mime_type = (
                                    file_type
                                    or mimetypes.guess_type(filename)[0]
                                    or "application/octet-stream"
                                )

                                # 编码文件数据
                                file_b64 = base64.b64encode(file_data).decode()
                                data_url = f"data:{mime_type};base64,{file_b64}"

                                # 显示下载链接
                                if file_size > 0:
                                    size_mb = file_size / (1024 * 1024)
                                    st.markdown(
                                        f'📎 <a href="{data_url}" download="{filename}" style="color: #1f77b4; text-decoration: none;">{filename} ({file_type}, {size_mb:.2f}MB)</a>',
                                        unsafe_allow_html=True,
                                    )
                                else:
                                    st.markdown(
                                        f'📎 <a href="{data_url}" download="{filename}" style="color: #1f77b4; text-decoration: none;">{filename} ({file_type})</a>',
                                        unsafe_allow_html=True,
                                    )
                            except Exception as e:
                                st.write(f"❌ {filename} (加载失败)")
                        else:
                            st.write(f"❌ {filename} (文件缺失)")

                    with col_delete:
                        # 为每个附件添加删除复选框
                        is_marked_for_deletion = st.checkbox(
                            "🗑️ 删除",
                            key=f"delete_attachment_{record_id}_{i}",
                            help=f"勾选后点击保存将删除 {filename}",
                        )

                        if is_marked_for_deletion:
                            attachments_to_delete_indices.append(i)

                # 显示删除提示
                if attachments_to_delete_indices:
                    st.warning(
                        f"⚠️ 已标记删除 {len(attachments_to_delete_indices)} 个附件，点击保存后将永久删除"
                    )
            else:
                st.info("📎 暂无附件")
                attachments_to_delete_indices = []

            # 上传新附件
            st.write("**上传新附件：**")
            uploaded_files = st.file_uploader(
                "选择相关图片、文档等佐证资料",
                accept_multiple_files=True,
                type=["png", "jpg", "jpeg", "gif", "pdf", "doc", "docx", "txt"],
                key="edit_attachments",
                help="支持上传图片、PDF、Word文档、文本文件等",
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                submit_edit = st.button(
                    "💾 保存修改",
                    type="primary",
                    use_container_width=True,
                    key="save_edit_record",
                )
            with col_submit2:
                cancel_edit = st.button(
                    "❌ 取消", use_container_width=True, key="cancel_edit_record"
                )

            if cancel_edit:
                # 清理所有相关的session state
                keys_to_remove = [
                    key
                    for key in st.session_state.keys()
                    if key.startswith(f"delete_attachment_{record_id}_")
                    or key.startswith(f"attachments_to_delete_{record_id}")
                ]
                for key in keys_to_remove:
                    del st.session_state[key]
                st.rerun()

            if submit_edit:
                # 清除之前的错误消息
                name_error_placeholder.empty()

                # 收集验证错误
                validation_errors = {}

                # 验证必填字段
                if not name or not name.strip():
                    validation_errors["name"] = "请输入要事名称"

                if not occurrence_time:
                    validation_errors["occurrence_time"] = "请选择发生时间"

                if not location or not location.strip():
                    validation_errors["location"] = "请输入发生地点"

                if not personnel or not personnel.strip():
                    validation_errors["personnel"] = "请输入参与人员信息"

                if validation_errors:
                    # 创建错误占位符字典
                    error_placeholders = {
                        "name": name_error_placeholder,
                        "occurrence_time": occurrence_time_error_placeholder,
                        "location": location_error_placeholder,
                        "personnel": personnel_error_placeholder,
                    }

                    # 使用新的方法显示验证错误
                    self._display_validation_errors(
                        validation_errors, error_placeholders
                    )
                    return

                try:
                    # 处理附件
                    existing_attachments = self.record_service.parse_attachments(record)

                    # 1. 先处理删除 - 从现有附件列表中移除标记删除的附件
                    remaining_attachments = []
                    deleted_file_paths = []

                    for i, attachment in enumerate(existing_attachments):
                        if i in attachments_to_delete_indices:
                            # 记录要删除的文件路径
                            file_path = attachment.get("file_path")
                            if file_path:
                                deleted_file_paths.append(file_path)
                        else:
                            # 保留未删除的附件
                            remaining_attachments.append(attachment)

                    # 2. 处理新增附件
                    if uploaded_files:
                        for uploaded_file in uploaded_files:
                            # 保存新文件到磁盘
                            file_path = self.record_service.save_attachment_file(
                                record.id, uploaded_file, uploaded_file.name
                            )

                            attachment_info = {
                                "filename": uploaded_file.name,
                                "size": uploaded_file.size,
                                "type": uploaded_file.type,
                                "upload_time": datetime.now().isoformat(),
                                "file_path": file_path,
                            }
                            remaining_attachments.append(attachment_info)

                    # 准备更新数据
                    update_data = {
                        "name": name.strip(),
                        "occurrence_time": occurrence_time,
                        "day_of_week": day_of_week,
                        "weather": weather if weather else None,
                        "recorder": recorder.strip() if recorder else None,
                        "location": location.strip(),
                        "personnel": personnel.strip(),
                        "equipment_used": (
                            equipment_used.strip() if equipment_used else None
                        ),
                        "brief_process": brief_process,
                        "attachments": remaining_attachments,
                    }

                    # 验证数据
                    is_valid, error_message = self.record_service.validate_record_data(
                        update_data
                    )
                    if not is_valid:
                        st.error(f"验证错误: {error_message}")
                        st.toast(f"⚠️ 验证错误: {error_message}", icon="⚠️")
                        return

                    # 更新记录
                    self.record_service.update_record(record.id, update_data)

                    # 3. 最后删除磁盘文件（在数据库更新成功后）
                    for file_path in deleted_file_paths:
                        self.record_service.delete_attachment_file(file_path)

                    # 清理所有相关的session state
                    keys_to_remove = [
                        key
                        for key in st.session_state.keys()
                        if key.startswith(f"delete_attachment_{record_id}_")
                        or key.startswith(f"attachments_to_delete_{record_id}")
                    ]
                    for key in keys_to_remove:
                        del st.session_state[key]

                    st.toast("✅ 武装要事记录更新成功！", icon="✅")
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

                except Exception as e:
                    st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    @st.dialog("确认删除", width="medium")
    def _show_single_delete_confirmation(self, record: ArmedForcesRecord) -> None:
        """显示单个记录删除确认对话框"""
        st.write(f"确定要删除武装要事记录 **{record.name}** 吗？")
        st.write("此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    if self.record_service.delete_record(record.id):
                        st.toast(f"✅ 已删除武装要事记录: {record.name}", icon="✅")
                        # 清空选择状态
                        st.session_state.selected_armed_forces_records = []
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()
                    else:
                        st.toast("❌ 删除失败", icon="❌")
                except Exception as e:
                    st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

        with col2:
            if st.button("取消", use_container_width=True):
                st.rerun()

    @st.dialog("批量删除确认", width="medium")
    def _show_delete_confirmation(self) -> None:
        """显示批量删除确认对话框"""
        selected_records = st.session_state.selected_armed_forces_records
        record_count = len(selected_records)

        st.write(f"确定要删除选中的 **{record_count}** 条武装要事记录吗？")
        st.write("此操作不可撤销。")

        # 显示将要删除的记录
        with st.expander("查看将要删除的记录"):
            for record in selected_records:
                st.write(f"- {record.name}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    success_count = 0
                    for record in selected_records:
                        if self.record_service.delete_record(record.id):
                            success_count += 1

                    st.toast(f"✅ 已删除 {success_count} 条武装要事记录", icon="✅")
                    # 清空选择状态
                    st.session_state.selected_armed_forces_records = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

                except Exception as e:
                    st.toast(f"❌ 批量删除失败：{str(e)}", icon="❌")

        with col2:
            if st.button("取消", use_container_width=True):
                st.rerun()

    def _show_record_detail_dialog(self, record: ArmedForcesRecord):
        """显示记录详情对话框"""
        with st.expander(f"📋 武装要事记录详情 - {record.name}", expanded=True):
            col1, col2 = st.columns(2)

            with col1:
                st.write("**基本信息**")
                st.write(f"序号: {record.serial_number}")
                st.write(f"名称: {record.name}")
                st.write(
                    f"发生时间: {record.occurrence_time.strftime('%Y-%m-%d %H:%M:%S') if record.occurrence_time else ''}"
                )
                st.write(f"地点: {record.location}")

            with col2:
                st.write("**参与信息**")
                st.write(f"人员: {record.personnel}")
                st.write(f"动用装备: {record.equipment_used or '无'}")

            st.write("**简要经过**")
            if record.brief_process:
                st.html(record.brief_process)
            else:
                st.write("无")

            # 佐证资料
            attachments = self.record_service.parse_attachments(record)
            if attachments:
                st.write("**佐证资料**")
                for i, attachment in enumerate(attachments):
                    st.write(
                        f"📎 {attachment.get('filename', f'附件{i+1}')} ({attachment.get('type', 'unknown')})"
                    )

            st.write("**系统信息**")
            st.write(
                f"创建时间: {record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else ''}"
            )
            st.write(
                f"更新时间: {record.updated_at.strftime('%Y-%m-%d %H:%M:%S') if record.updated_at else ''}"
            )

    def _delete_record(self, record_id: int):
        """删除记录"""
        record = self.record_service.get_record_by_id(record_id)
        if not record:
            st.error("记录不存在")
            return

        # 确认对话框
        if st.button(
            f"确认删除记录: {record.name}？", key=f"confirm_delete_{record_id}"
        ):
            try:
                if self.record_service.delete_record(record_id):
                    st.success(f"✅ 成功删除武装要事记录: {record.name}")
                    # 清空选中状态
                    st.session_state.selected_armed_forces_records = []
                    st.rerun()
                else:
                    st.error("删除记录失败")
            except Exception as e:
                st.error(f"删除记录时发生错误: {str(e)}")

    def _batch_delete_records(self):
        """批量删除记录"""
        if not st.session_state.selected_armed_forces_records:
            st.warning("请先选择要删除的记录")
            return

        selected_records = st.session_state.selected_armed_forces_records
        record_names = [record.name for record in selected_records]

        # 确认对话框
        if st.button(f"确认批量删除 {len(selected_records)} 条记录？"):
            try:
                success_count = 0
                for record in selected_records:
                    if self.record_service.delete_record(record.id):
                        success_count += 1

                st.success(f"✅ 成功删除 {success_count} 条武装要事记录")
                # 清空选中状态
                st.session_state.selected_armed_forces_records = []
                st.rerun()

            except Exception as e:
                st.error(f"批量删除记录时发生错误: {str(e)}")

    def _export_records(self):
        """导出记录数据"""
        try:
            records = self.record_service.get_all_records()
            if not records:
                st.warning("暂无数据可导出")
                return

            # 准备CSV数据
            csv_data = []
            for record in records:
                csv_data.append(
                    {
                        "序号": record.serial_number,
                        "名称": record.name,
                        "发生时间": (
                            record.occurrence_time.strftime("%Y-%m-%d %H:%M:%S")
                            if record.occurrence_time
                            else ""
                        ),
                        "地点": record.location,
                        "人员": record.personnel,
                        "动用装备": record.equipment_used or "",
                        "简要经过": self._clean_html_for_display(
                            record.brief_process, max_length=200
                        ),
                        "创建时间": (
                            record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                            if record.created_at
                            else ""
                        ),
                    }
                )

            # 创建CSV内容
            output = io.StringIO()
            if csv_data:
                writer = csv.DictWriter(output, fieldnames=csv_data[0].keys())
                writer.writeheader()
                writer.writerows(csv_data)

                # 下载按钮
                st.download_button(
                    label="📥 下载 CSV 文件",
                    data=output.getvalue().encode("utf-8-sig"),
                    file_name=f"武装要事记录本_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                )

        except Exception as e:
            st.error(f"导出数据时发生错误: {str(e)}")

    def _export_selected_records(self):
        """导出选中的记录"""
        try:
            selected_records = st.session_state.selected_armed_forces_records
            if not selected_records:
                st.warning("请先选择要导出的记录")
                return

            # 准备CSV数据
            csv_data = []
            for record in selected_records:
                csv_data.append(
                    {
                        "序号": record.serial_number,
                        "名称": record.name,
                        "发生时间": (
                            record.occurrence_time.strftime("%Y-%m-%d %H:%M:%S")
                            if record.occurrence_time
                            else ""
                        ),
                        "地点": record.location,
                        "人员": record.personnel,
                        "动用装备": record.equipment_used or "",
                        "简要经过": self._clean_html_for_display(
                            record.brief_process, max_length=200
                        ),
                        "创建时间": (
                            record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                            if record.created_at
                            else ""
                        ),
                    }
                )

            # 创建CSV内容
            output = io.StringIO()
            if csv_data:
                writer = csv.DictWriter(output, fieldnames=csv_data[0].keys())
                writer.writeheader()
                writer.writerows(csv_data)

                # 下载按钮
                st.download_button(
                    label="📥 下载选中记录 CSV 文件",
                    data=output.getvalue().encode("utf-8-sig"),
                    file_name=f"武装要事记录本_选中_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                )

        except Exception as e:
            st.error(f"导出选中记录时发生错误: {str(e)}")

    def _render_statistics(self):
        """渲染统计分析页面"""
        st.header("📊 统计分析")

        try:
            stats = self.record_service.get_statistics()

            # 基础统计信息
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("总记录数", stats["total_records"])

            with col2:
                monthly_stats = stats.get("monthly_statistics", {})
                current_month = datetime.now().strftime("%Y-%m")
                current_month_count = monthly_stats.get(current_month, 0)
                st.metric("本月记录", current_month_count)

            with col3:
                location_stats = stats.get("location_statistics", {})
                location_count = len(location_stats)
                st.metric("涉及地点", location_count)

            # 月度统计图表
            if monthly_stats:
                st.subheader("📈 月度记录统计")
                if PANDAS_AVAILABLE:
                    months = list(monthly_stats.keys())
                    counts = list(monthly_stats.values())

                    df_monthly = pd.DataFrame({"月份": months, "记录数": counts})

                    st.bar_chart(df_monthly.set_index("月份"))
                else:
                    for month, count in monthly_stats.items():
                        st.write(f"{month}: {count} 条记录")

            # 地点统计
            if location_stats:
                st.subheader("📍 地点分布统计")
                if PANDAS_AVAILABLE:
                    locations = list(location_stats.keys())
                    counts = list(location_stats.values())

                    df_location = pd.DataFrame({"地点": locations, "记录数": counts})

                    # 显示前10个地点
                    df_top10 = df_location.nlargest(10, "记录数")
                    st.bar_chart(df_top10.set_index("地点"))
                else:
                    for location, count in sorted(
                        location_stats.items(), key=lambda x: x[1], reverse=True
                    )[:10]:
                        st.write(f"{location}: {count} 条记录")

        except Exception as e:
            st.error(f"加载统计数据时发生错误: {str(e)}")

    def _show_batch_statistics(self):
        """显示批量统计信息"""
        try:
            with st.expander("📊 批量统计信息", expanded=True):
                stats = self.record_service.get_statistics()

                st.write("**基础统计**")
                st.write(f"- 总记录数: {stats['total_records']} 条")

                monthly_stats = stats.get("monthly_statistics", {})
                if monthly_stats:
                    st.write(
                        f"- 最活跃月份: {max(monthly_stats.items(), key=lambda x: x[1])[0]}"
                    )
                    st.write(f"- 统计月份数: {len(monthly_stats)} 个月")

                location_stats = stats.get("location_statistics", {})
                if location_stats:
                    st.write(f"- 涉及地点数: {len(location_stats)} 个")
                    st.write(
                        f"- 最多记录地点: {max(location_stats.items(), key=lambda x: x[1])[0]}"
                    )

        except Exception as e:
            st.error(f"获取批量统计信息时发生错误: {str(e)}")

    def _render_system_settings(self):
        """渲染系统设置页面"""
        st.header("⚙️ 系统设置")

        st.subheader("📋 武装要事记录本管理")

        # 数据管理
        with st.expander("🗄️ 数据管理", expanded=False):
            st.write("**数据清理**")
            if st.button("🧹 清理空记录", help="清理没有必要信息的记录"):
                st.info("数据清理功能开发中...")

            st.write("**数据备份**")
            if st.button("💾 备份数据", help="备份所有武装要事记录数据"):
                st.info("数据备份功能开发中...")

        # 系统信息
        with st.expander("ℹ️ 系统信息", expanded=False):
            try:
                stats = self.record_service.get_statistics()
                st.write(f"**数据库状态**: 正常")
                st.write(f"**总记录数**: {stats['total_records']} 条")
                st.write(f"**功能版本**: v1.0.0")
                st.write(
                    f"**最后更新**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )
            except Exception as e:
                st.error(f"获取系统信息时发生错误: {str(e)}")

    # 创建页面实例
    def _display_validation_errors(self, validation_errors, error_placeholders):
        """显示验证错误信息"""
        for field_name, error_msg in validation_errors.items():
            if field_name in error_placeholders:
                error_placeholders[field_name].error(f"❌ {error_msg}")

        # 使用toast显示总体提示
        error_count = len(validation_errors)
        st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")

    def _render_download_button(
        self, record_id: int, attachment: dict, key_suffix: str
    ):
        """渲染下载链接（直接超链接下载）"""
        try:
            filename = attachment.get("filename", "未知文件")
            file_path = attachment.get("file_path")

            if not file_path:
                # 兼容旧数据，尝试通过文件名查找
                file_path = self.record_service.get_attachment_file_path(
                    record_id, filename
                )

            if file_path and os.path.exists(file_path):
                # 读取文件并创建下载链接
                with open(file_path, "rb") as file:
                    file_data = file.read()

                # 创建base64编码的数据URL
                import base64
                import mimetypes

                # 获取MIME类型
                mime_type = (
                    attachment.get("type")
                    or mimetypes.guess_type(filename)[0]
                    or "application/octet-stream"
                )

                # 编码文件数据
                file_b64 = base64.b64encode(file_data).decode()
                data_url = f"data:{mime_type};base64,{file_b64}"

                # 显示下载链接
                st.markdown(
                    f'<a href="{data_url}" download="{filename}" style="color: #1f77b4; text-decoration: none;">📎 {filename}</a>',
                    unsafe_allow_html=True,
                )
            else:
                # 文件不存在时只显示文本
                st.write("❌ 文件缺失")

        except Exception as e:
            # 出错时只显示文本
            st.write("⚠️ 加载失败")


armed_forces_record_page = ArmedForcesRecordPage()


def show_armed_forces_record():
    """显示武装要事记录本页面的入口函数"""
    armed_forces_record_page.render()
