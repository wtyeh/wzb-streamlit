"""
民兵装备器材登记簿页面 - 严格参考militia_equipment_register.py样式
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

from ..models.militia_equipment_inventory import MilitiaEquipmentInventory
from ..services.militia_equipment_inventory_service import (
    militia_equipment_inventory_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class MilitiaEquipmentInventoryPage:
    """民兵装备器材登记簿页面类"""

    def __init__(self):
        self.inventory_service = militia_equipment_inventory_service
        # 页面级组件 key 前缀
        self.key_prefix = "militia_equipment_inventory"
        # 初始化session state
        if "selected_equipment_inventories" not in st.session_state:
            st.session_state.selected_equipment_inventories = []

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
            if "selected_equipment_inventories" not in st.session_state:
                st.session_state.selected_equipment_inventories = []

            # 先获取所有数据
            all_inventories = self.inventory_service.get_all_inventories()

            st.subheader(f"民兵装备器材登记簿")

            # 数据表格
            if all_inventories:
                self._render_data_table(all_inventories)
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
                self._show_add_inventory_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_data_table(self, inventories: List[MilitiaEquipmentInventory]):
        """渲染数据表格"""
        try:
            # 确保 selected_equipment_inventories 已初始化
            if "selected_equipment_inventories" not in st.session_state:
                st.session_state.selected_equipment_inventories = []

            # 筛选功能
            filters = self._render_filters()
            if filters:
                filtered_inventories = self.inventory_service.search_inventories(
                    filters
                )
            else:
                filtered_inventories = inventories

            if not filtered_inventories:
                st.warning("没有找到符合条件的记录")
                return

            # 获取表格重置计数器
            reset_counter = st.session_state.get("inventory_table_reset_counter", 0)

            # 先渲染表格，确保选择状态更新
            if PANDAS_AVAILABLE:
                self._render_pandas_table(filtered_inventories, reset_counter)
            else:
                self._render_simple_table(filtered_inventories)

            st.markdown("---")

            # 操作按钮区域（在表格渲染之后，确保选择状态已更新）
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
                ):
                    self._show_add_inventory_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(st.session_state.selected_equipment_inventories)

            with col2:
                if (
                    st.button(
                        "👁️ 查看",
                        disabled=selected_count != 1,
                        key=mk(self.key_prefix, "view_btn_table"),
                    )
                    and selected_count == 1
                ):
                    self._show_view_inventory_dialog(
                        st.session_state.selected_equipment_inventories[0]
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
                    self._show_edit_inventory_dialog(
                        st.session_state.selected_equipment_inventories[0]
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
                            st.session_state.selected_equipment_inventories[0]
                        )
                    else:
                        self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table")):
                    st.session_state.selected_equipment_inventories = []
                    st.session_state.inventory_table_reset_counter = (
                        st.session_state.get("inventory_table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    st.metric("总数量", len(filtered_inventories))
                with col6_2:
                    st.metric("已选中", selected_count)

            # 统计功能单独放在下方
            if st.button("📊 查看统计", use_container_width=True):
                self._show_statistics()

        except Exception as e:
            st.error(f"表格渲染错误: {str(e)}")

    def _render_filters(self):
        """渲染筛选器"""
        with st.expander("🔍 筛选条件", expanded=False):
            filters = {}
            col1, col2, col3 = st.columns(3)

            with col1:
                name_filter = st.text_input("器材名称", key="inventory_name_filter")
                if name_filter:
                    filters["name"] = name_filter

            with col2:
                custodian_filter = st.text_input(
                    "保管人", key="inventory_custodian_filter"
                )
                if custodian_filter:
                    filters["custodian"] = custodian_filter

            with col3:

                distribution_unit_filter = st.text_input(
                    "配发单位", key="inventory_distribution_unit_filter"
                )
                if distribution_unit_filter:
                    filters["distribution_unit"] = distribution_unit_filter

            # 时间范围筛选
            st.subheader("配发时间范围筛选")
            col4, col5 = st.columns(2)

            with col4:
                distribution_start_date = st.date_input(
                    "配发开始日期",
                    value=None,
                    key="inventory_distribution_start_date_filter",
                )
                if distribution_start_date:
                    filters["distribution_start_date"] = datetime.combine(
                        distribution_start_date, datetime.min.time()
                    )

            with col5:
                distribution_end_date = st.date_input(
                    "配发结束日期",
                    value=None,
                    key="inventory_distribution_end_date_filter",
                )
                if distribution_end_date:
                    filters["distribution_end_date"] = datetime.combine(
                        distribution_end_date, datetime.max.time()
                    )

            # 清空筛选按钮
            if st.button(
                "🗑️ 清空筛选",
                key=f"clear_inventory_filters_{st.session_state.get('inventory_filter_reset_counter', 0)}",
            ):
                # 清空所有筛选相关的session state
                filter_keys = [
                    "inventory_name_filter",
                    "inventory_distribution_unit_filter",
                    "inventory_custodian_filter",
                    "inventory_min_quantity_filter",
                    "inventory_max_quantity_filter",
                    "inventory_distribution_start_date_filter",
                    "inventory_distribution_end_date_filter",
                ]
                for key in filter_keys:
                    if key in st.session_state:
                        del st.session_state[key]

                # 增加计数器确保清空
                st.session_state.inventory_filter_reset_counter = (
                    st.session_state.get("inventory_filter_reset_counter", 0) + 1
                )
                st.rerun()

            return filters

    def _render_pandas_table(
        self, inventories: List[MilitiaEquipmentInventory], reset_counter: int
    ):
        """使用pandas渲染表格"""
        try:
            # 准备表格数据
            table_data = []
            for i, inventory in enumerate(inventories):
                row = {
                    "选择": False,
                    "序号": (
                        inventory.serial_number if inventory.serial_number else i + 1
                    ),
                    "名称": inventory.name or "",
                    "配发单位": inventory.distribution_unit or "",
                    "配发时间": (
                        inventory.distribution_time.strftime("%Y-%m-%d %H:%M")
                        if inventory.distribution_time
                        else ""
                    ),
                    "数量": (
                        inventory.quantity if inventory.quantity is not None else ""
                    ),
                    "保管人": inventory.custodian or "",
                    "备注": self._clean_html_for_display(inventory.remarks, 50),
                    "ID": inventory.id,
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
                    "名称",
                    "配发单位",
                    "配发时间",
                    "数量",
                    "保管人",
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
                    "名称": st.column_config.TextColumn("名称"),
                    "配发单位": st.column_config.TextColumn("配发单位"),
                    "配发时间": st.column_config.TextColumn("配发时间"),
                    "数量": st.column_config.NumberColumn("数量"),
                    "保管人": st.column_config.TextColumn("保管人"),
                    "备注": st.column_config.TextColumn("备注"),
                    "ID": None,  # 隐藏ID列
                },
                key=f"equipment_inventory_table_{reset_counter}",
            )

            # 处理选中状态变化
            if edited_df is not None:
                # 获取选中的记录ID
                selected_ids = []
                for idx, row in edited_df.iterrows():
                    if row["选择"]:
                        selected_ids.append(row["ID"])

                # 更新session state中的选中记录
                st.session_state.selected_equipment_inventories = selected_ids

            # 显示选择状态
            if st.session_state.selected_equipment_inventories:
                selected_count = len(st.session_state.selected_equipment_inventories)
                selected_names = []
                for inventory_id in st.session_state.selected_equipment_inventories:
                    inventory = next(
                        (r for r in inventories if r.id == inventory_id), None
                    )
                    if inventory:
                        selected_names.append(f"{inventory.name}")
                st.toast(
                    f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}"
                )

        except Exception as e:
            st.error(f"表格显示错误: {str(e)}")
            # 降级到简单表格
            self._render_simple_table(inventories)

    def _render_simple_table(self, inventories: List[MilitiaEquipmentInventory]):
        """渲染简单表格（不使用pandas）"""
        try:
            # 确保 selected_equipment_inventories 已初始化
            if "selected_equipment_inventories" not in st.session_state:
                st.session_state.selected_equipment_inventories = []

            # 表格标题
            cols = st.columns([1, 2, 3, 3, 3, 2, 2, 3])
            headers = [
                "选择",
                "序号",
                "名称",
                "配发单位",
                "配发时间",
                "数量",
                "保管人",
                "备注",
            ]
            for col, header in zip(cols, headers):
                col.write(f"**{header}**")

            # 表格数据
            for i, inventory in enumerate(inventories):
                cols = st.columns([1, 2, 3, 3, 3, 2, 2, 3])

                # 选择框
                selected = cols[0].checkbox(
                    "",
                    key=f"select_inventory_{inventory.id}",
                    label_visibility="collapsed",
                )
                if (
                    selected
                    and inventory.id
                    not in st.session_state.selected_equipment_inventories
                ):
                    st.session_state.selected_equipment_inventories.append(inventory.id)
                elif (
                    not selected
                    and inventory.id in st.session_state.selected_equipment_inventories
                ):
                    st.session_state.selected_equipment_inventories.remove(inventory.id)

                # 数据列
                cols[1].write(
                    inventory.serial_number if inventory.serial_number else i + 1
                )
                cols[2].write(inventory.name or "")
                cols[3].write(inventory.distribution_unit or "")
                cols[4].write(
                    inventory.distribution_time.strftime("%Y-%m-%d %H:%M")
                    if inventory.distribution_time
                    else ""
                )
                cols[5].write(
                    inventory.quantity if inventory.quantity is not None else ""
                )
                cols[6].write(inventory.custodian or "")
                cols[7].write(self._clean_html_for_display(inventory.remarks, 30))

        except Exception as e:
            st.error(f"简单表格显示错误: {str(e)}")

    @st.dialog("新增登记记录", width="large")
    def _show_add_inventory_dialog(self) -> None:
        """显示新增登记记录对话框"""
        try:
            with st.form("add_equipment_inventory_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input("器材名称 *", placeholder="请输入器材名称")
                    name_error_placeholder = st.empty()

                    distribution_unit = st.text_input(
                        "配发单位", placeholder="请输入配发单位"
                    )

                    # 配发时间
                    st.write("配发时间")
                    distribution_date = st.date_input(
                        "配发日期", value=None, key="add_distribution_date"
                    )
                    distribution_time_input = st.time_input(
                        "配发时间", value=None, key="add_distribution_time"
                    )
                    distribution_time = None
                    if distribution_date and distribution_time_input:
                        distribution_time = datetime.combine(
                            distribution_date, distribution_time_input
                        )

                with col2:
                    quantity = st.number_input("数量", min_value=0, value=None)

                    custodian = st.text_input("保管人", placeholder="请输入保管人姓名")

                # 备注（使用富文本编辑器）
                st.subheader("备注信息")
                remarks = ChineseQuillEditor.render_editor(
                    key="add_inventory_remarks",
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
                                f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 准备数据
                            inventory_data = {
                                "name": name.strip(),
                                "distribution_unit": (
                                    distribution_unit.strip()
                                    if distribution_unit
                                    else None
                                ),
                                "distribution_time": distribution_time,
                                "quantity": quantity,
                                "custodian": custodian.strip() if custodian else None,
                                "remarks": remarks,
                            }

                            # 验证数据
                            errors = self.inventory_service.validate_inventory_data(
                                inventory_data
                            )
                            if errors:
                                # 显示服务层验证错误并用 Toast 提示
                                for error in errors:
                                    st.error(f"❌ {error}")
                                st.toast(
                                    f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单",
                                    icon="⚠️",
                                )
                                return

                            # 创建记录
                            self.inventory_service.create_inventory(inventory_data)
                            st.toast("✅ 登记记录创建成功！", icon="✅")
                            st.session_state.inventory_table_reset_counter = (
                                st.session_state.get("inventory_table_reset_counter", 0)
                                + 1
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
    def _show_view_inventory_dialog(self, inventory_id: int) -> None:
        """显示查看登记记录对话框"""
        try:
            inventory = self.inventory_service.get_inventory_by_id(inventory_id)
            if not inventory:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("器材名称", value=inventory.name or "", disabled=True)
                st.text_input(
                    "配发单位", value=inventory.distribution_unit or "", disabled=True
                )
                st.text_input(
                    "配发时间",
                    value=(
                        inventory.distribution_time.strftime("%Y-%m-%d %H:%M")
                        if inventory.distribution_time
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input(
                    "数量",
                    value=(
                        str(inventory.quantity)
                        if inventory.quantity is not None
                        else ""
                    ),
                    disabled=True,
                )
                st.text_input("保管人", value=inventory.custodian or "", disabled=True)

            # 备注信息
            if inventory.remarks:
                st.subheader("备注信息")
                st.markdown(inventory.remarks, unsafe_allow_html=True)

            # 时间戳信息
            st.subheader("记录信息")
            col6, col7 = st.columns(2)

            with col6:
                st.text_input(
                    "创建时间",
                    value=(
                        inventory.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if inventory.created_at
                        else ""
                    ),
                    disabled=True,
                )

            with col7:
                st.text_input(
                    "更新时间",
                    value=(
                        inventory.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                        if inventory.updated_at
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
    def _show_edit_inventory_dialog(self, inventory_id: int):
        """显示编辑登记记录对话框"""
        try:
            inventory = self.inventory_service.get_inventory_by_id(inventory_id)
            if not inventory:
                st.error("记录不存在")
                return

            with st.form("edit_equipment_inventory_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "器材名称 *",
                        value=inventory.name or "",
                        placeholder="请输入器材名称",
                    )
                    name_error_placeholder = st.empty()

                    distribution_unit = st.text_input(
                        "配发单位",
                        value=inventory.distribution_unit or "",
                        placeholder="请输入配发单位",
                    )

                    # 配发时间
                    st.write("配发时间")
                    distribution_date = st.date_input(
                        "配发日期",
                        value=(
                            inventory.distribution_time.date()
                            if inventory.distribution_time
                            else None
                        ),
                        key="edit_distribution_date",
                    )
                    distribution_time_input = st.time_input(
                        "配发时间",
                        value=(
                            inventory.distribution_time.time()
                            if inventory.distribution_time
                            else None
                        ),
                        key="edit_distribution_time",
                    )
                    distribution_time = None
                    if distribution_date and distribution_time_input:
                        distribution_time = datetime.combine(
                            distribution_date, distribution_time_input
                        )

                with col2:
                    quantity = st.number_input(
                        "数量",
                        min_value=0,
                        value=(
                            inventory.quantity
                            if inventory.quantity is not None
                            else None
                        ),
                    )

                    custodian = st.text_input(
                        "保管人",
                        value=inventory.custodian or "",
                        placeholder="请输入保管人姓名",
                    )

                # 备注（使用富文本编辑器）
                st.subheader("备注信息")
                remarks = ChineseQuillEditor.render_editor(
                    key="edit_inventory_remarks",
                    value=inventory.remarks or "",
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
                                f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                            )
                            return

                        try:
                            # 准备数据
                            inventory_data = {
                                "name": name.strip(),
                                "distribution_unit": (
                                    distribution_unit.strip()
                                    if distribution_unit
                                    else None
                                ),
                                "distribution_time": distribution_time,
                                "quantity": quantity,
                                "custodian": custodian.strip() if custodian else None,
                                "remarks": remarks,
                            }

                            # 验证数据
                            errors = self.inventory_service.validate_inventory_data(
                                inventory_data
                            )
                            if errors:
                                # 显示服务层验证错误并用 Toast 提示
                                for error in errors:
                                    st.error(f"❌ {error}")
                                st.toast(
                                    f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单",
                                    icon="⚠️",
                                )
                                return

                            # 更新数据
                            self.inventory_service.update_inventory(
                                inventory_id, inventory_data
                            )
                            st.toast("✅ 登记记录更新成功！", icon="✅")
                            st.session_state.inventory_table_reset_counter = (
                                st.session_state.get("inventory_table_reset_counter", 0)
                                + 1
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
            # 确保 selected_equipment_inventories 已初始化
            if "selected_equipment_inventories" not in st.session_state:
                st.session_state.selected_equipment_inventories = []

            selected_count = len(st.session_state.selected_equipment_inventories)
            st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        deleted_count = (
                            self.inventory_service.delete_multiple_inventories(
                                st.session_state.selected_equipment_inventories
                            )
                        )
                        st.toast(f"✅ 已成功删除 {deleted_count} 条记录", icon="✅")
                        st.session_state.selected_equipment_inventories = []
                        st.session_state.inventory_table_reset_counter = (
                            st.session_state.get("inventory_table_reset_counter", 0) + 1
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
    def _show_single_delete_confirmation(self, inventory_id: int):
        """显示单条记录删除确认对话框"""
        try:
            inventory = self.inventory_service.get_inventory_by_id(inventory_id)
            if inventory:
                st.warning(
                    f"确定要删除器材 {inventory.name} 的记录吗？此操作不可撤销！"
                )
            else:
                st.error("记录不存在")
                return

            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("确认删除", type="primary"):
                    try:
                        success = self.inventory_service.delete_inventory(inventory_id)
                        if success:
                            st.toast(
                                f"✅ 已成功删除器材 {inventory.name} 的记录", icon="✅"
                            )
                            st.session_state.inventory_table_reset_counter = (
                                st.session_state.get("inventory_table_reset_counter", 0)
                                + 1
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

    @st.dialog("数据统计", width="large")
    def _show_statistics(self):
        """显示统计信息对话框"""
        try:
            # 获取统计数据
            stats = self.inventory_service.get_statistics()

            if not stats:
                st.warning("暂无统计数据")
                return

            st.subheader("📊 民兵装备器材登记统计")

            # 基础统计
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "总记录数",
                    stats.get("total_records", 0),
                    help="系统中所有装备器材记录总数",
                )

            with col2:
                st.metric(
                    "总数量",
                    stats.get("total_quantity", 0),
                    help="所有装备器材的总数量",
                )

            with col3:
                avg_quantity = 0
                if stats.get("total_records", 0) > 0:
                    avg_quantity = round(
                        stats.get("total_quantity", 0) / stats.get("total_records", 0),
                        1,
                    )
                st.metric("平均数量", f"{avg_quantity}", help="每条记录的平均数量")

            st.markdown("---")

            # 按配发单位统计
            if "unit_stats" in stats and stats["unit_stats"]:
                st.subheader("🏢 配发单位统计")

                unit_data = []
                for unit in stats["unit_stats"]:
                    unit_data.append(
                        {
                            "配发单位": unit.get("unit", "未知"),
                            "记录数": unit.get("count", 0),
                            "总数量": unit.get("total_quantity", 0),
                        }
                    )

                if unit_data:
                    import pandas as pd

                    df = pd.DataFrame(unit_data)
                    st.dataframe(df, use_container_width=True)

            # 按器材类型统计
            if "equipment_stats" in stats and stats["equipment_stats"]:
                st.subheader("🎯 器材类型统计")

                equipment_data = []
                for equipment in stats["equipment_stats"]:
                    equipment_data.append(
                        {
                            "器材名称": equipment.get("name", "未知"),
                            "记录数": equipment.get("count", 0),
                            "总数量": equipment.get("total_quantity", 0),
                        }
                    )

                if equipment_data:
                    import pandas as pd

                    df = pd.DataFrame(equipment_data)
                    st.dataframe(df, use_container_width=True)

            # 时间统计
            if "monthly_stats" in stats and stats["monthly_stats"]:
                st.subheader("📅 月度配发统计")

                monthly_data = []
                for month in stats["monthly_stats"]:
                    monthly_data.append(
                        {
                            "月份": month.get("month", "未知"),
                            "配发次数": month.get("distribution_count", 0),
                            "配发数量": month.get("distribution_quantity", 0),
                        }
                    )

                if monthly_data:
                    import pandas as pd

                    df = pd.DataFrame(monthly_data)
                    st.dataframe(df, use_container_width=True)

            # 关闭按钮
            if st.button("关闭", type="secondary"):
                st.rerun()

        except Exception as e:
            st.error(f"获取统计数据时发生错误: {str(e)}")


# 创建页面实例
militia_equipment_inventory_page = MilitiaEquipmentInventoryPage()
