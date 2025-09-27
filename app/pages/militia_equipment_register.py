"""
民兵装备器材出入库登记本页面 - 参考普通民兵花名册页面样式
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

from ..models.militia_equipment_register import MilitiaEquipmentRegister
from ..services.militia_equipment_register_service import (
    militia_equipment_register_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class MilitiaEquipmentRegisterPage:
    """民兵装备器材出入库登记本页面类"""

    def __init__(self):
        self.register_service = militia_equipment_register_service
        # 页面级组件 key 前缀
        self.key_prefix = "militia_equipment_register"
        # 初始化session state
        if "selected_equipment_registers" not in st.session_state:
            st.session_state.selected_equipment_registers = []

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
        """渲染页面"""

        try:
            # 确保 session state 初始化
            if "selected_equipment_registers" not in st.session_state:
                st.session_state.selected_equipment_registers = []

            # 先获取所有数据
            all_registers = self.register_service.get_all_registers()

            st.subheader(f"民兵装备器材出入库登记本")

            # 数据表格
            if all_registers:
                self._render_data_table(all_registers)
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"页面渲染错误: {str(e)}")

    def _render_empty_state(self):
        """渲染无数据状态"""
        # 操作按钮区域
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button(
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_empty")
            ):
                self._show_add_register_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_data_table(self, registers: List[MilitiaEquipmentRegister]):
        """渲染数据表格"""
        try:
            # 确保 selected_equipment_registers 已初始化
            if "selected_equipment_registers" not in st.session_state:
                st.session_state.selected_equipment_registers = []

            # 筛选功能
            filters = self._render_filters()
            if filters:
                filtered_registers = self.register_service.search_registers(filters)
            else:
                filtered_registers = registers

            if not filtered_registers:
                st.warning("没有找到符合条件的记录")
                return

            # 获取表格重置计数器
            reset_counter = st.session_state.get("table_reset_counter", 0)

            # 先渲染表格，确保选择状态更新
            if PANDAS_AVAILABLE:
                self._render_pandas_table(filtered_registers, reset_counter)
            else:
                self._render_simple_table(filtered_registers)

            st.markdown("---")

            # 操作按钮区域（在表格渲染之后，确保选择状态已更新）
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
                ):
                    self._show_add_register_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(st.session_state.selected_equipment_registers)

            with col2:
                if (
                    st.button(
                        "👁️ 查看",
                        disabled=selected_count != 1,
                        key=mk(self.key_prefix, "view_btn_table"),
                    )
                    and selected_count == 1
                ):
                    self._show_view_register_dialog(
                        st.session_state.selected_equipment_registers[0]
                    )

            with col3:
                if (
                    st.button(
                        "✏️ 编辑",
                        disabled=selected_count != 1,
                        key=mk(self.key_prefix, "edit_btn_table"),
                    )
                    and selected_count == 1
                ):
                    self._show_edit_register_dialog(
                        st.session_state.selected_equipment_registers[0]
                    )

            with col4:
                if (
                    st.button(
                        "🗑️ 删除",
                        disabled=selected_count == 0,
                        key=mk(self.key_prefix, "delete_btn_table"),
                    )
                    and selected_count > 0
                ):
                    if selected_count == 1:
                        self._show_single_delete_confirmation(
                            st.session_state.selected_equipment_registers[0]
                        )
                    else:
                        self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table")):
                    st.session_state.selected_equipment_registers = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    st.metric(
                        "筛选", len(filtered_registers), delta=f"共{len(registers)}"
                    )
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
                name_filter = st.text_input("器材名称", key="equipment_name_filter")
                if name_filter:
                    filters["name"] = name_filter

            with col2:
                approver_filter = st.text_input(
                    "批准人", key="equipment_approver_filter"
                )
                if approver_filter:
                    filters["approver"] = approver_filter

            with col3:
                handler_filter = st.text_input("经办人", key="equipment_handler_filter")
                if handler_filter:
                    filters["handler"] = handler_filter

            # 时间范围筛选
            col4, col5 = st.columns(2)

            with col4:
                st.write("出库时间范围")
                outbound_start_date = st.date_input(
                    "出库开始日期",
                    value=None,
                    key="equipment_outbound_start_date_filter",
                )
                if outbound_start_date:
                    filters["outbound_start_date"] = datetime.combine(
                        outbound_start_date, datetime.min.time()
                    )

                outbound_end_date = st.date_input(
                    "出库结束日期", value=None, key="equipment_outbound_end_date_filter"
                )
                if outbound_end_date:
                    filters["outbound_end_date"] = datetime.combine(
                        outbound_end_date, datetime.max.time()
                    )

            with col5:
                st.write("入库时间范围")
                inbound_start_date = st.date_input(
                    "入库开始日期",
                    value=None,
                    key="equipment_inbound_start_date_filter",
                )
                if inbound_start_date:
                    filters["inbound_start_date"] = datetime.combine(
                        inbound_start_date, datetime.min.time()
                    )

                inbound_end_date = st.date_input(
                    "入库结束日期", value=None, key="equipment_inbound_end_date_filter"
                )
                if inbound_end_date:
                    filters["inbound_end_date"] = datetime.combine(
                        inbound_end_date, datetime.max.time()
                    )

            # 清空筛选按钮
            if st.button(
                "🗑️ 清空筛选",
                key=f"clear_filters_{st.session_state.get('filter_reset_counter', 0)}",
            ):
                # 清空所有筛选相关的session state
                filter_keys = [
                    "equipment_name_filter",
                    "equipment_handler_filter",
                    "equipment_approver_filter",
                    "equipment_min_quantity_filter",
                    "equipment_max_quantity_filter",
                    "equipment_outbound_start_date_filter",
                    "equipment_outbound_end_date_filter",
                    "equipment_inbound_start_date_filter",
                    "equipment_inbound_end_date_filter",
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
        self, registers: List[MilitiaEquipmentRegister], reset_counter: int
    ):
        """使用pandas渲染表格"""
        try:
            # 准备表格数据
            table_data = []
            for i, register in enumerate(registers):
                row = {
                    "选择": False,
                    "序号": i + 1,
                    "器材名称": register.name or "",
                    "出库时间": (
                        register.outbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.outbound_time
                        else ""
                    ),
                    "入库时间": (
                        register.inbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.inbound_time
                        else ""
                    ),
                    "数量": register.quantity if register.quantity is not None else "",
                    "经办人": register.handler or "",
                    "批准人": register.approver or "",
                    "备注": self._clean_html_for_display(register.remarks, 50),
                    "ID": register.id,
                }
                table_data.append(row)

            df = pd.DataFrame(table_data)

            # 使用data_editor显示可编辑表格
            edited_df = st.data_editor(
                df,
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                disabled=[
                    "序号",
                    "器材名称",
                    "出库时间",
                    "入库时间",
                    "数量",
                    "经办人",
                    "批准人",
                    "备注",
                    "ID",
                ],
                column_config={
                    "选择": st.column_config.CheckboxColumn(
                        "选择",
                        help="选择要操作的记录",
                        default=False,
                    ),
                    "序号": st.column_config.NumberColumn("序号"),
                    "器材名称": st.column_config.TextColumn("器材名称"),
                    "出库时间": st.column_config.TextColumn("出库时间"),
                    "入库时间": st.column_config.TextColumn("入库时间"),
                    "数量": st.column_config.NumberColumn("数量"),
                    "经办人": st.column_config.TextColumn("经办人"),
                    "批准人": st.column_config.TextColumn("批准人"),
                    "备注": st.column_config.TextColumn("备注"),
                    "ID": None,  # 隐藏ID列
                },
                key=f"equipment_register_table_{reset_counter}",
            )

            # 处理选中状态变化
            if edited_df is not None:
                # 获取选中的记录ID
                selected_ids = []
                for idx, row in edited_df.iterrows():
                    if row["选择"]:
                        selected_ids.append(row["ID"])

                # 更新session state中的选中记录
                st.session_state.selected_equipment_registers = selected_ids

            # 显示选择状态
            if st.session_state.selected_equipment_registers:
                selected_count = len(st.session_state.selected_equipment_registers)
                selected_names = []
                for register_id in st.session_state.selected_equipment_registers:
                    register = next((r for r in registers if r.id == register_id), None)
                    if register:
                        selected_names.append(f"{register.name}")
                st.toast(
                    f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}"
                )

        except Exception as e:
            st.error(f"表格显示错误: {str(e)}")
            # 降级到简单表格
            self._render_simple_table(registers)

    def _render_simple_table(self, registers: List[MilitiaEquipmentRegister]):
        """渲染简单表格（不使用pandas）"""
        try:
            # 确保 selected_equipment_registers 已初始化
            if "selected_equipment_registers" not in st.session_state:
                st.session_state.selected_equipment_registers = []

            # 表格标题
            cols = st.columns([1, 2, 3, 3, 2, 2, 2, 2, 3])
            headers = [
                "选择",
                "序号",
                "器材名称",
                "出库时间",
                "入库时间",
                "数量",
                "经办人",
                "批准人",
                "备注",
            ]
            for col, header in zip(cols, headers):
                col.write(f"**{header}**")

            # 表格数据
            for i, register in enumerate(registers):
                cols = st.columns([1, 2, 3, 3, 2, 2, 2, 2, 3])

                # 选择框
                selected = cols[0].checkbox(
                    "",
                    key=f"select_register_{register.id}",
                    label_visibility="collapsed",
                )
                if (
                    selected
                    and register.id not in st.session_state.selected_equipment_registers
                ):
                    st.session_state.selected_equipment_registers.append(register.id)
                elif (
                    not selected
                    and register.id in st.session_state.selected_equipment_registers
                ):
                    st.session_state.selected_equipment_registers.remove(register.id)

                # 数据列
                cols[1].write(
                    register.serial_number if register.serial_number else i + 1
                )
                cols[2].write(register.name or "")
                cols[3].write(
                    register.outbound_time.strftime("%Y-%m-%d %H:%M")
                    if register.outbound_time
                    else ""
                )
                cols[4].write(
                    register.inbound_time.strftime("%Y-%m-%d %H:%M")
                    if register.inbound_time
                    else ""
                )
                cols[5].write(
                    register.quantity if register.quantity is not None else ""
                )
                cols[6].write(register.handler or "")
                cols[7].write(register.approver or "")
                cols[8].write(self._clean_html_for_display(register.remarks, 30))

        except Exception as e:
            st.error(f"简单表格显示错误: {str(e)}")

    @st.dialog("新增登记记录", width="large")
    def _show_add_register_dialog(self) -> None:
        """显示新增登记记录对话框"""
        try:
            with st.form("add_equipment_register_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input("器材名称 *", placeholder="请输入器材名称")
                    name_error_placeholder = st.empty()

                    # 出库时间
                    st.write("出库时间")
                    outbound_date = st.date_input(
                        "出库日期", value=None, key="add_outbound_date"
                    )
                    outbound_time_input = st.time_input(
                        "出库时间", value=None, key="add_outbound_time"
                    )
                    outbound_time = None
                    if outbound_date and outbound_time_input:
                        outbound_time = datetime.combine(
                            outbound_date, outbound_time_input
                        )

                    quantity = st.number_input("数量", min_value=0, value=None)

                with col2:
                    handler = st.text_input("经办人", placeholder="请输入经办人姓名")

                    # 入库时间
                    st.write("入库时间")
                    inbound_date = st.date_input(
                        "入库日期", value=None, key="add_inbound_date"
                    )
                    inbound_time_input = st.time_input(
                        "入库时间", value=None, key="add_inbound_time"
                    )
                    inbound_time = None
                    if inbound_date and inbound_time_input:
                        inbound_time = datetime.combine(
                            inbound_date, inbound_time_input
                        )

                    approver = st.text_input("批准人", placeholder="请输入批准人姓名")

                # 备注（使用富文本编辑器）
                st.subheader("备注信息")
                remarks = ChineseQuillEditor.render_editor(
                    key="add_register_remarks",
                    placeholder="请输入备注信息...",
                    value=None,
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    if st.form_submit_button("保存", type="primary"):
                        # 清除之前的错误消息
                        name_error_placeholder.empty()

                        # 收集验证错误
                        validation_errors = {}

                        # 验证必填字段
                        if not name or not name.strip():
                            validation_errors["name"] = "请输入器材名称"

                        if validation_errors:
                            # 显示字段级错误信息
                            for field_name, error_msg in validation_errors.items():
                                if field_name == "name":
                                    name_error_placeholder.error(f"❌ {error_msg}")
                                else:
                                    st.error(f"❌ {error_msg}")

                            # 使用toast显示总体提示
                            error_count = len(validation_errors)
                            st.toast(
                                f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 准备数据
                            register_data = {
                                "name": name.strip(),
                                "outbound_time": outbound_time,
                                "inbound_time": inbound_time,
                                "quantity": quantity,
                                "handler": handler.strip() if handler else None,
                                "approver": approver.strip() if approver else None,
                                "remarks": remarks,
                            }

                            # 验证数据
                            errors = self.register_service.validate_register_data(
                                register_data
                            )
                            if errors:
                                # 显示服务层验证错误并用 Toast 提示
                                for error in errors:
                                    st.error(f"❌ {error}")
                                st.toast(
                                    f"发现 {len(errors)} 个验证错误，请检查表单",
                                    icon="⚠️",
                                )
                                return

                            # 创建记录
                            self.register_service.create_register(register_data)
                            st.toast("✅ 登记记录创建成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 创建失败：{str(e)}", icon="❌")

                with col_submit2:
                    if st.form_submit_button("❌ 取消"):
                        st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看登记记录", width="large")
    def _show_view_register_dialog(self, register_id: int) -> None:
        """显示查看登记记录对话框"""
        try:
            register = self.register_service.get_register_by_id(register_id)
            if not register:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("器材名称", value=register.name or "", disabled=True)
                st.text_input(
                    "出库时间",
                    value=(
                        register.outbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.outbound_time
                        else ""
                    ),
                    disabled=True,
                )
                st.text_input(
                    "数量",
                    value=(
                        str(register.quantity) if register.quantity is not None else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input("经办人", value=register.handler or "", disabled=True)
                st.text_input(
                    "入库时间",
                    value=(
                        register.inbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.inbound_time
                        else ""
                    ),
                    disabled=True,
                )
                st.text_input("批准人", value=register.approver or "", disabled=True)

            # 备注信息
            if register.remarks:
                st.subheader("备注信息")
                st.markdown(register.remarks, unsafe_allow_html=True)

            # 管理信息
            st.subheader("管理信息")
            col3, col4, col5 = st.columns(3)

            # 时间戳信息
            st.subheader("记录信息")
            col6, col7 = st.columns(2)

            with col6:
                st.text_input(
                    "创建时间",
                    value=(
                        register.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if register.created_at
                        else ""
                    ),
                    disabled=True,
                )

            with col7:
                st.text_input(
                    "更新时间",
                    value=(
                        register.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                        if register.updated_at
                        else ""
                    ),
                    disabled=True,
                )

            # 关闭按钮
            if st.button("关闭", type="secondary"):
                st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("编辑登记记录", width="large")
    def _show_edit_register_dialog(self, register_id: int):
        """显示编辑登记记录对话框"""
        try:
            register = self.register_service.get_register_by_id(register_id)
            if not register:
                st.error("记录不存在")
                return

            with st.form("edit_equipment_register_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "器材名称 *",
                        value=register.name or "",
                        placeholder="请输入器材名称",
                    )
                    name_error_placeholder = st.empty()

                    # 出库时间
                    st.write("出库时间")
                    outbound_date = st.date_input(
                        "出库日期",
                        value=(
                            register.outbound_time.date()
                            if register.outbound_time
                            else None
                        ),
                        key="edit_outbound_date",
                    )
                    outbound_time_input = st.time_input(
                        "出库时间",
                        value=(
                            register.outbound_time.time()
                            if register.outbound_time
                            else None
                        ),
                        key="edit_outbound_time",
                    )
                    outbound_time = None
                    if outbound_date and outbound_time_input:
                        outbound_time = datetime.combine(
                            outbound_date, outbound_time_input
                        )

                    quantity = st.number_input(
                        "数量",
                        min_value=0,
                        value=(
                            register.quantity if register.quantity is not None else None
                        ),
                    )

                with col2:
                    handler = st.text_input(
                        "经办人",
                        value=register.handler or "",
                        placeholder="请输入经办人姓名",
                    )

                    # 入库时间
                    st.write("入库时间")
                    inbound_date = st.date_input(
                        "入库日期",
                        value=(
                            register.inbound_time.date()
                            if register.inbound_time
                            else None
                        ),
                        key="edit_inbound_date",
                    )
                    inbound_time_input = st.time_input(
                        "入库时间",
                        value=(
                            register.inbound_time.time()
                            if register.inbound_time
                            else None
                        ),
                        key="edit_inbound_time",
                    )
                    inbound_time = None
                    if inbound_date and inbound_time_input:
                        inbound_time = datetime.combine(
                            inbound_date, inbound_time_input
                        )

                    approver = st.text_input(
                        "批准人",
                        value=register.approver or "",
                        placeholder="请输入批准人姓名",
                    )

                # 备注（使用富文本编辑器）
                st.subheader("备注信息")
                remarks = ChineseQuillEditor.render_editor(
                    key="edit_register_remarks",
                    value=register.remarks or "",
                    placeholder="请输入备注信息...",
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    if st.form_submit_button("保存", type="primary"):
                        # 清除之前的错误消息
                        name_error_placeholder.empty()

                        # 收集验证错误
                        validation_errors = {}

                        # 验证必填字段
                        if not name or not name.strip():
                            validation_errors["name"] = "请输入器材名称"

                        if validation_errors:
                            # 显示字段级错误信息
                            for field_name, error_msg in validation_errors.items():
                                if field_name == "name":
                                    name_error_placeholder.error(f"❌ {error_msg}")
                                else:
                                    st.error(f"❌ {error_msg}")

                            # 使用toast显示总体提示
                            error_count = len(validation_errors)
                            st.toast(
                                f"发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 准备数据
                            register_data = {
                                "name": name.strip(),
                                "outbound_time": outbound_time,
                                "inbound_time": inbound_time,
                                "quantity": quantity,
                                "handler": handler.strip() if handler else None,
                                "approver": approver.strip() if approver else None,
                                "remarks": remarks,
                            }

                            # 验证数据
                            errors = self.register_service.validate_register_data(
                                register_data
                            )
                            if errors:
                                # 显示服务层验证错误并用 Toast 提示
                                for error in errors:
                                    st.error(f"❌ {error}")
                                st.toast(
                                    f"发现 {len(errors)} 个验证错误，请检查表单",
                                    icon="⚠️",
                                )
                                return

                            # 更新数据
                            self.register_service.update_register(
                                register_id, register_data
                            )
                            st.toast("✅ 登记记录更新成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

                with col_submit2:
                    if st.form_submit_button("❌ 取消"):
                        st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("确认删除")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        try:
            # 确保 selected_equipment_registers 已初始化
            if "selected_equipment_registers" not in st.session_state:
                st.session_state.selected_equipment_registers = []

            selected_count = len(st.session_state.selected_equipment_registers)
            st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        deleted_count = self.register_service.delete_multiple_registers(
                            st.session_state.selected_equipment_registers
                        )
                        st.toast(f"✅ 已成功删除 {deleted_count} 条记录", icon="✅")
                        st.session_state.selected_equipment_registers = []
                        st.session_state.table_reset_counter = (
                            st.session_state.get("table_reset_counter", 0) + 1
                        )
                        st.rerun()
                    except Exception as e:
                        st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

            with col2:
                if st.button("❌ 取消"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("确认删除")
    def _show_single_delete_confirmation(self, register_id: int):
        """显示单条记录删除确认对话框"""
        try:
            register = self.register_service.get_register_by_id(register_id)
            if register:
                st.warning(f"确定要删除器材 {register.name} 的记录吗？此操作不可撤销！")
            else:
                st.error("记录不存在")
                return

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        success = self.register_service.delete_register(register_id)
                        if success:
                            st.toast(
                                f"✅ 已成功删除器材 {register.name} 的记录", icon="✅"
                            )
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()
                        else:
                            st.toast("❌ 删除失败：记录不存在", icon="❌")
                    except Exception as e:
                        st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

            with col2:
                if st.button("❌ 取消"):
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")


# 创建页面实例
militia_equipment_register_page = MilitiaEquipmentRegisterPage()
