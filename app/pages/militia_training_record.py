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


class MilitiaTrainingRecordPage:
    """民兵军事训练统计表页面类"""

    def __init__(self):
        self.service = militia_training_record_service
        if "selected_records" not in st.session_state:
            st.session_state.selected_records = []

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
        st.header("民兵军事训练统计表")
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
            if st.button("➕ 新增", type="primary"):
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
        self._render_action_buttons()

    def _render_filters(self):
        """渲染筛选器"""
        with st.expander("🔍 筛选条件", expanded=False):
            filters = {}
            col1, col2, col3 = st.columns(3)
            with col1:
                filters["training_unit"] = st.text_input("参训分队")
            with col2:
                filters["organizer"] = st.text_input("组训者")
            with col3:
                filters["training_content"] = st.text_input("训练内容")

            if st.button("🗑️ 清空筛选"):
                st.rerun()
            return {k: v for k, v in filters.items() if v}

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
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            disabled=df.columns.drop("选择"),
            column_config={
                "选择": st.column_config.CheckboxColumn("选择", default=False),
                "ID": None,
            },
            key=f"record_table_{reset_counter}",
        )
        st.session_state.selected_records = edited_df[edited_df["选择"]]["ID"].tolist()

    def _render_action_buttons(self):
        """渲染操作按钮"""
        selected_count = len(st.session_state.selected_records)
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])
        with col1:
            if st.button("➕ 新增", type="primary"):
                self._show_add_dialog()
        with col2:
            st.button(
                "👁️ 查看", disabled=selected_count != 1, on_click=self._show_view_dialog
            )
        with col3:
            st.button(
                "✏️ 编辑", disabled=selected_count != 1, on_click=self._show_edit_dialog
            )
        with col4:
            st.button(
                "🗑️ 删除",
                disabled=selected_count == 0,
                on_click=self._show_delete_confirmation,
            )
        with col5:
            if st.button("🔄 重置"):
                st.session_state.selected_records = []
                st.rerun()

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
        title = "新增记录" if is_new else "编辑记录"
        if read_only:
            title = "查看记录"

        st.subheader(title)

        c1, c2 = st.columns(2)
        with c1:
            training_date = st.date_input(
                "日期 *",
                value=record.training_date if record else date.today(),
                disabled=read_only,
                key=f"training_date_{record.id if record else 'new'}",
            )
            training_time = st.time_input(
                "时间",
                value=(
                    record.training_time
                    if record and record.training_time
                    else time(9, 0)
                ),
                disabled=read_only,
                key=f"training_time_{record.id if record else 'new'}",
            )
            training_unit = st.text_input(
                "参训分队",
                value=record.training_unit if record else "",
                disabled=read_only,
                key=f"training_unit_{record.id if record else 'new'}",
            )
            authorized_strength = st.number_input(
                "编制人数",
                min_value=0,
                value=record.authorized_strength if record else 0,
                disabled=read_only,
                key=f"authorized_strength_{record.id if record else 'new'}",
            )
            participants_count = st.number_input(
                "参训人数",
                min_value=0,
                value=record.participants_count if record else 0,
                disabled=read_only,
                key=f"participants_count_{record.id if record else 'new'}",
            )
        with c2:
            # 在位率计算与显示
            if authorized_strength > 0:
                rate = participants_count / authorized_strength * 100
                st.metric("参训率", f"{rate:.1f}%")
                participation_rate = rate
            else:
                st.metric("参训率", "0.0%")
                participation_rate = 0.0

            training_content = st.text_input(
                "训练内容",
                value=record.training_content if record else "",
                disabled=read_only,
                key=f"training_content_{record.id if record else 'new'}",
            )
            training_location = st.text_input(
                "训练地点",
                value=record.training_location if record else "",
                disabled=read_only,
                key=f"training_location_{record.id if record else 'new'}",
            )
            organizer = st.text_input(
                "组训者",
                value=record.organizer if record else "",
                disabled=read_only,
                key=f"organizer_{record.id if record else 'new'}",
            )

        remarks = ChineseQuillEditor.render_editor(
            key=f"remarks_{record.id if record else 'new'}",
            placeholder="请输入备注...",
            value=record.remarks if record else "",
            read_only=read_only,
        )

        if not read_only:
            col_submit1, col_submit2 = st.columns([1, 1])
            with col_submit1:
                if st.button(
                    "保存", type="primary", key=f"save_{record.id if record else 'new'}"
                ):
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
                    try:
                        if is_new:
                            self.service.create_record(form_data)
                            st.toast("新增成功！", icon="✅")
                        else:
                            self.service.update_record(record.id, form_data)
                            st.toast("更新成功！", icon="✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"保存失败: {e}")
                        st.toast(f"保存失败: {e}", icon="❌")

            with col_submit2:
                if st.button("取消", key=f"cancel_{record.id if record else 'new'}"):
                    st.rerun()
        else:
            if st.button("关闭"):
                st.rerun()

    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        st.warning(
            f"确定要删除选中的 {len(st.session_state.selected_records)} 条记录吗？"
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="warning"):
                try:
                    self.service.delete_multiple_records(
                        st.session_state.selected_records
                    )
                    st.success("删除成功！")
                    st.session_state.selected_records = []
                    st.rerun()
                except Exception as e:
                    st.error(f"删除失败: {e}")
        with col2:
            st.button("取消")


militia_training_record_page = MilitiaTrainingRecordPage()
