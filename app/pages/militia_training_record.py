"""
民兵军事训练统计表
"""

import re
from datetime import date, datetime, time
from typing import List

import pandas as pd
import streamlit as st

from ..models.militia_training_record import MilitiaTrainingRecord
from ..services.militia_training_record_service import militia_training_record_service
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class MilitiaTrainingRecordPage:
    """民兵军事训练统计表页面类"""

    def __init__(self):
        self.service = militia_training_record_service
        if "selected_records" not in st.session_state:
            st.session_state.selected_records = []
        # 页面级 key 前缀
        self.key_prefix = "militia_training_record"

    def _clean_html_for_display(self, html_content: str, max_length: int = 50) -> str:
        """清理HTML内容用于表格显示"""
        if not html_content:
            return ""
        clean_text = re.sub(r"<[^>]+>", "", html_content)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()
        if len(clean_text) > max_length:
            return clean_text[:max_length] + "..."
        return clean_text

    def render(self):
        """渲染页面"""
        st.subheader("民兵军事训练统计表")
        try:
            if "selected_records" not in st.session_state:
                st.session_state.selected_records = []

            all_records = self.service.get_all_records()

            if all_records:
                self._render_data_table(all_records)
            else:
                self._render_empty_state()
        except Exception as e:
            st.error(f"页面渲染错误: {e}")

    def _render_empty_state(self):
        """渲染无数据状态"""
        col1, _, _, _, _, _ = st.columns([1, 1, 1, 1, 1, 1.5])
        with col1:
            if st.button(
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_empty")
            ):
                self._show_add_dialog()
        st.info("暂无数据，请点击新增按钮添加。")

    def _render_data_table(self, records: List[MilitiaTrainingRecord]):
        """渲染数据表格"""
        filters = self._render_filters()
        filtered_records = self.service.search_records(filters) if filters else records

        if not filtered_records:
            st.warning("没有找到符合条件的记录")
            return

        reset_counter = st.session_state.get("table_reset_counter", 0)
        self._render_pandas_table(filtered_records, reset_counter)

        st.markdown("---")
        self._render_action_buttons(filtered_records, total_count=len(records))

    def _render_filters(self):
        """渲染筛选器"""
        with st.expander("筛选条件", expanded=False):
            # 使用带 key 的输入框，便于“清空筛选”重置状态
            col1, col2, col3 = st.columns(3)
            with col1:
                training_unit_val = st.text_input(
                    "参训分队",
                    key=mk(self.key_prefix, "filter_training_unit"),
                    placeholder="输入分队名称",
                )
            with col2:
                organizer_val = st.text_input(
                    "组训者",
                    key=mk(self.key_prefix, "filter_organizer"),
                    placeholder="输入组训者姓名",
                )
            with col3:
                training_content_val = st.text_input(
                    "训练内容",
                    key=mk(self.key_prefix, "filter_training_content"),
                    placeholder="输入训练内容关键词",
                )

            # 清空筛选：清除并重置 session_state，再强制刷新
            if st.button("🗑️ 清空筛选", key=mk(self.key_prefix, "clear_filters")):
                filter_keys = [
                    mk(self.key_prefix, "filter_training_unit"),
                    mk(self.key_prefix, "filter_organizer"),
                    mk(self.key_prefix, "filter_training_content"),
                ]
                for k in filter_keys:
                    if k in st.session_state:
                        del st.session_state[k]
                    st.session_state[k] = ""
                st.session_state[f"{self.key_prefix}_filter_reset_counter"] = (
                    st.session_state.get(f"{self.key_prefix}_filter_reset_counter", 0)
                    + 1
                )
                st.rerun()

            # 组装返回的过滤条件（去除空值与首尾空白）
            filters = {}
            if training_unit_val and training_unit_val.strip():
                filters["training_unit"] = training_unit_val.strip()
            if organizer_val and organizer_val.strip():
                filters["organizer"] = organizer_val.strip()
            if training_content_val and training_content_val.strip():
                filters["training_content"] = training_content_val.strip()

            return filters

    def _render_pandas_table(
        self, records: List[MilitiaTrainingRecord], reset_counter: int
    ):
        """使用pandas渲染表格"""
        table_data = [
            {
                "选择": False,
                "序号": i + 1,
                "日期": r.training_date.strftime("%Y-%m-%d") if r.training_date else "",
                "时间": r.training_time.strftime("%H:%M") if r.training_time else "",
                "参训分队": r.training_unit or "",
                "参训人数": r.participants_count or "",
                "编制人数": r.authorized_strength or "",
                "训练内容": r.training_content or "",
                "训练地点": r.training_location or "",
                "组训者": r.organizer or "",
                "ID": r.id,
            }
            for i, r in enumerate(records)
        ]
        df = pd.DataFrame(table_data)
        edited_df = st.data_editor(
            df,
            width="stretch",
            hide_index=True,
            num_rows="fixed",
            disabled=df.columns.drop("选择"),
            column_config={
                "选择": st.column_config.CheckboxColumn("选择", default=False),
                "ID": None,
            },
            key=mk(self.key_prefix, f"table_{reset_counter}"),
        )
        st.session_state.selected_records = edited_df[edited_df["选择"]]["ID"].tolist()

    def _render_action_buttons(
        self, records: List[MilitiaTrainingRecord], total_count: int
    ):
        """渲染操作按钮"""
        selected_count = len(st.session_state.selected_records)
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
            st.button(
                "👁️ 查看",
                disabled=selected_count != 1,
                on_click=self._show_view_dialog,
                key=mk(self.key_prefix, "view_btn"),
                width="stretch",
            )
        with col3:
            st.button(
                "✏️ 编辑",
                disabled=selected_count != 1,
                on_click=self._show_edit_dialog,
                key=mk(self.key_prefix, "edit_btn"),
                width="stretch",
            )
        with col4:
            st.button(
                "🗑️ 删除",
                disabled=selected_count == 0,
                on_click=self._show_delete_confirmation,
                key=mk(self.key_prefix, "delete_btn"),
                width="stretch",
            )
        with col5:
            if st.button(
                "🔄 重置", key=mk(self.key_prefix, "reset_btn_table"), width="stretch"
            ):
                st.session_state.selected_records = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()
        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                if total_count != len(records):
                    st.metric("筛选", len(records), delta=f"共{total_count}")
                else:
                    st.metric("总共", len(records))
            with col6_2:
                st.metric("已选中", selected_count)

    @st.dialog("新增记录", width="large")
    def _show_add_dialog(self):
        self._show_form_dialog()

    @st.dialog("查看记录", width="large")
    def _show_view_dialog(self):
        record = self.service.get_record_by_id(st.session_state.selected_records[0])
        self._show_form_dialog(record, read_only=True)

    @st.dialog("编辑记录", width="large")
    def _show_edit_dialog(self):
        record = self.service.get_record_by_id(st.session_state.selected_records[0])
        self._show_form_dialog(record)

    def _show_form_dialog(
        self, record: MilitiaTrainingRecord = None, read_only: bool = False
    ):
        """显示表单对话框（不使用st.form）"""
        is_new = record is None

        c1, c2 = st.columns(2)
        with c1:
            training_content = st.text_input(
                "训练内容 *",
                value=record.training_content if record else "",
                disabled=read_only,
                key=mk(
                    self.key_prefix,
                    f"training_content_{record.id if record else 'new'}",
                ),
            )
            training_content_error = st.empty()
            training_location = st.text_input(
                "训练地点 *",
                value=record.training_location if record else "",
                disabled=read_only,
                key=mk(
                    self.key_prefix,
                    f"training_location_{record.id if record else 'new'}",
                ),
            )
            training_location_error = st.empty()
            training_unit = st.text_input(
                "参训分队 *",
                value=record.training_unit if record else "",
                disabled=read_only,
                key=mk(
                    self.key_prefix, f"training_unit_{record.id if record else 'new'}"
                ),
            )
            training_unit_error = st.empty()
            authorized_strength = st.number_input(
                "编制人数 *",
                min_value=0,
                value=record.authorized_strength if record else 0,
                disabled=read_only,
                key=mk(
                    self.key_prefix,
                    f"authorized_strength_{record.id if record else 'new'}",
                ),
            )
            authorized_strength_error = st.empty()
            participants_count = st.number_input(
                "参训人数 *",
                min_value=0,
                value=record.participants_count if record else 0,
                disabled=read_only,
                key=mk(
                    self.key_prefix,
                    f"participants_count_{record.id if record else 'new'}",
                ),
            )
            participants_count_error = st.empty()
        with c2:
            training_date = st.date_input(
                "日期 *",
                value=record.training_date if record else date.today(),
                disabled=read_only,
                key=mk(
                    self.key_prefix, f"training_date_{record.id if record else 'new'}"
                ),
            )
            training_date_error = st.empty()
            training_time = st.time_input(
                "时间 *",
                value=(
                    record.training_time if record and record.training_time else None
                ),
                disabled=read_only,
                key=mk(
                    self.key_prefix, f"training_time_{record.id if record else 'new'}"
                ),
            )
            training_time_error = st.empty()
            organizer = st.text_input(
                "组训者 *",
                value=record.organizer if record else "",
                disabled=read_only,
                key=mk(self.key_prefix, f"organizer_{record.id if record else 'new'}"),
            )
            organizer_error = st.empty()
            # 在位率计算与显示
            if authorized_strength > 0:
                rate = participants_count / authorized_strength * 100
                st.metric("参训率", f"{rate:.1f}%")
                participation_rate = rate
            else:
                st.metric("参训率", "0.0%")
                participation_rate = 0.0

        remarks = ChineseQuillEditor.render_editor(
            key=mk(self.key_prefix, f"remarks_{record.id if record else 'new'}"),
            placeholder="请输入备注...",
            value=record.remarks if record else "",
            read_only=read_only,
        )

        if not read_only:
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "✅ 保存",
                    type="primary",
                    key=mk(self.key_prefix, f"save_{record.id if record else 'new'}"),
                    width="stretch",
                ):
                    # 清除之前的错误提示
                    for placeholder in [
                        training_date_error,
                        training_time_error,
                        training_unit_error,
                        authorized_strength_error,
                        participants_count_error,
                        training_content_error,
                        training_location_error,
                        organizer_error,
                    ]:
                        placeholder.empty()

                    form_data = {
                        "training_date": training_date,
                        "training_time": training_time,
                        "training_unit": training_unit,
                        "authorized_strength": authorized_strength,
                        "participants_count": participants_count,
                        "participation_rate": participation_rate / 100.0,
                        "training_content": training_content,
                        "training_location": training_location,
                        "organizer": organizer,
                        "remarks": remarks,
                    }
                    # 本地验证（除备注外均为必填）
                    validation_errors = {}
                    if not form_data["training_date"]:
                        validation_errors["training_date"] = "请选择日期"
                    if not form_data["training_time"]:
                        validation_errors["training_time"] = "请选择时间"
                    if not (
                        form_data["training_unit"]
                        and form_data["training_unit"].strip()
                    ):
                        validation_errors["training_unit"] = "请输入参训分队"
                    # 数值字段为必填（允许为0，因此仅检查是否为None）
                    if form_data["authorized_strength"] is None:
                        validation_errors["authorized_strength"] = "请输入编制人数"
                    if form_data["participants_count"] is None:
                        validation_errors["participants_count"] = "请输入参训人数"
                    if not (
                        form_data["training_content"]
                        and form_data["training_content"].strip()
                    ):
                        validation_errors["training_content"] = "请输入训练内容"
                    if not (
                        form_data["training_location"]
                        and form_data["training_location"].strip()
                    ):
                        validation_errors["training_location"] = "请输入训练地点"
                    if not (form_data["organizer"] and form_data["organizer"].strip()):
                        validation_errors["organizer"] = "请输入组训者"

                    if validation_errors:
                        # 显示验证错误到对应占位符
                        error_placeholders = {
                            "training_date": training_date_error,
                            "training_time": training_time_error,
                            "training_unit": training_unit_error,
                            "authorized_strength": authorized_strength_error,
                            "participants_count": participants_count_error,
                            "training_content": training_content_error,
                            "training_location": training_location_error,
                            "organizer": organizer_error,
                        }
                        for field, msg in validation_errors.items():
                            if field in error_placeholders:
                                error_placeholders[field].error(f"❌ {msg}")
                        st.toast(
                            f"发现 {len(validation_errors)} 个验证错误，请检查表单",
                            icon="⚠️",
                        )
                        return
                    try:
                        # 服务端验证（与 armed_meeting_record 一致的调用风格）
                        if hasattr(self.service, "validate_record_data"):
                            is_valid, error_message = self.service.validate_record_data(
                                form_data
                            )
                            if not is_valid:
                                st.error(f"❌ {error_message}")
                                st.toast(f"⚠️ 验证错误: {error_message}", icon="⚠️")
                                return
                        if is_new:
                            self.service.create_record(form_data)
                            st.toast("新增成功！", icon="✅")
                        else:
                            self.service.update_record(record.id, form_data)
                            st.toast("更新成功！", icon="✅")
                        # 重置表格以刷新
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"保存失败: {e}")
                        st.toast(f"保存失败: {e}", icon="❌")

            with col_submit2:
                if st.button(
                    "❌ 取消",
                    key=mk(self.key_prefix, f"cancel_{record.id if record else 'new'}"),
                    width="stretch",
                ):
                    st.rerun()
        else:
            if st.button(
                "❌ 取消",
                key=mk(self.key_prefix, f"close_{record.id if record else 'new'}"),
                width="stretch",
            ):
                st.rerun()

    @st.dialog("删除确认", width="medium")
    def _show_delete_confirmation(self):
        """显示删除确认对话框（使用 st.dialog）"""
        selected_count = len(st.session_state.selected_records)
        st.warning(f"确定要删除选中的 **{selected_count}** 条记录吗？此操作不可撤销。")

        st.markdown("")

        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "✅ 确认",
                type="primary",
                key=mk(self.key_prefix, "confirm_delete_multi"),
                width="stretch",
            ):
                try:
                    self.service.delete_multiple_records(
                        st.session_state.selected_records
                    )
                    st.session_state.selected_records = []
                    st.toast("删除成功！", icon="✅")
                    st.rerun()
                except Exception as e:
                    st.error(f"删除失败: {e}")
        with col2:
            if st.button(
                "❌ 取消",
                type="secondary",
                key=mk(self.key_prefix, "cancel_delete_multi"),
                width="stretch",
            ):
                st.rerun()


militia_training_record_page = MilitiaTrainingRecordPage()
