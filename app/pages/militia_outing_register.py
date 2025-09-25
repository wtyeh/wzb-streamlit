"""
民兵外出登记本页面 - 参考民兵干部花名册页面样式
"""

from datetime import date, datetime
from typing import List

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd
    import streamlit as st

    PANDAS_AVAILABLE = True
except ImportError:
    import streamlit as st

    PANDAS_AVAILABLE = False

from ..models.militia_outing_register import MilitiaOutingRegister
from ..services.militia_outing_register_service import militia_outing_register_service
from ..utils.key_helpers import mk


class MilitiaOutingRegisterPage:
    """民兵外出登记本页面类"""

    def __init__(self):
        self.register_service = militia_outing_register_service
        self.key_prefix = "militia_outing_register"
        # 初始化session state
        if "selected_militia_outing_registers" not in st.session_state:
            st.session_state.selected_militia_outing_registers = []

    def render(self):
        """渲染页面"""
        st.subheader("民兵外出登记本")

        try:
            # 筛选器
            self._render_filters()

            # 加载数据
            name_keyword = st.session_state.get(
                "militia_outing_register_name_filter", ""
            )
            outing_start_date = st.session_state.get(
                "militia_outing_register_outing_start_date"
            )
            outing_end_date = st.session_state.get(
                "militia_outing_register_outing_end_date"
            )
            return_start_date = st.session_state.get(
                "militia_outing_register_return_start_date"
            )
            return_end_date = st.session_state.get(
                "militia_outing_register_return_end_date"
            )

            registers = self.register_service.get_registers_by_filters(
                name_keyword=name_keyword,
                outing_start_date=outing_start_date,
                outing_end_date=outing_end_date,
                return_start_date=return_start_date,
                return_end_date=return_end_date,
            )

            # 数据表格
            if registers:
                self._render_registers_table(registers)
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
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_empty")
            ):
                self._show_add_register_dialog()

        with col2:
            st.button(
                "👁️ 查看",
                disabled=True,
                help="无数据可查看",
                key=mk(self.key_prefix, "view_btn_empty"),
            )

        with col3:
            st.button(
                "✏️ 编辑",
                disabled=True,
                help="无数据可编辑",
                key=mk(self.key_prefix, "edit_btn_empty"),
            )

        with col4:
            st.button(
                "🗑️ 删除",
                disabled=True,
                help="无数据可删除",
                key=mk(self.key_prefix, "delete_btn_empty"),
            )

        with col5:
            if st.button("🔄 重置", key=mk(self.key_prefix, "refresh_btn_empty")):
                st.session_state.reset_filters = True
                st.session_state.selected_militia_outing_registers = []
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总数量", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_filters(self):
        """渲染筛选器"""

        with st.expander("筛选条件", expanded=False):
            col1, col2, col3 = st.columns([1, 2, 2])

            with col1:
                # 姓名模糊匹配
                name_keyword = st.text_input(
                    "姓名关键字",
                    value=st.session_state.get(
                        "militia_outing_register_name_filter", ""
                    ),
                    placeholder="输入姓名进行模糊匹配",
                    key="militia_outing_register_name_filter",
                )

            with col2:
                fill_col1, fill_col2 = st.columns(2)
                with fill_col1:
                    outing_start_date = st.date_input(
                        "外出 - 开始时间",
                        value=st.session_state.get(
                            "militia_outing_register_outing_start_date", None
                        ),
                        key="militia_outing_register_outing_start_date",
                    )
                with fill_col2:
                    outing_end_date = st.date_input(
                        "结束时间",
                        value=st.session_state.get(
                            "militia_outing_register_outing_end_date", None
                        ),
                        key="militia_outing_register_outing_end_date",
                    )

        with col3:
            fill_col1, fill_col2 = st.columns(2)
            with fill_col1:
                return_start_date = st.date_input(
                    "归队 - 开始时间",
                    value=st.session_state.get(
                        "militia_outing_register_return_start_date", None
                    ),
                    key="militia_outing_register_return_start_date",
                )

            with fill_col2:
                return_end_date = st.date_input(
                    "归队 - 结束时间",
                    value=st.session_state.get(
                        "militia_outing_register_return_end_date", None
                    ),
                    key="militia_outing_register_return_end_date",
                )

    def _render_registers_table(self, registers: List[MilitiaOutingRegister]):
        """渲染民兵外出登记本数据表格"""
        if not registers:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            # 准备DataFrame数据
            df_data = []
            for idx, register in enumerate(registers):
                outing_date_str = (
                    register.outing_date.strftime("%Y-%m-%d")
                    if register.outing_date
                    else ""
                )
                planned_return_str = (
                    register.planned_return_date.strftime("%Y-%m-%d")
                    if register.planned_return_date
                    else ""
                )
                actual_return_str = (
                    register.actual_return_date.strftime("%Y-%m-%d")
                    if register.actual_return_date
                    else ""
                )

                df_data.append(
                    {
                        "选择": False,  # 添加选择列
                        "序号": idx + 1,  # 使用实际行号
                        "姓名": register.name or "",
                        "部职别": register.position or "",
                        "外出事由": register.outing_reason or "",
                        "外出地点": register.outing_location or "",
                        "外出时间": outing_date_str,
                        "拟外出时间": planned_return_str,
                        "联系电话": register.contact_phone or "",
                        "归队时间": actual_return_str,
                        "ID": register.id,  # 隐藏列，用于操作
                    }
                )

            # 创建DataFrame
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
                        "部职别",
                        "外出事由",
                        "外出地点",
                        "外出时间",
                        "拟外出时间",
                        "联系电话",
                        "归队时间",
                    ]
                ],  # 不显示ID列
                use_container_width=True,
                hide_index=True,
                height=400,
                key=editor_key,
                column_config={
                    "选择": st.column_config.CheckboxColumn(
                        "选择",
                        help="选择此行进行操作",
                        default=False,
                    ),
                    "序号": st.column_config.NumberColumn(
                        "序号",
                        help="序号",
                        disabled=True,
                    ),
                    "姓名": st.column_config.TextColumn(
                        "姓名",
                        help="民兵姓名",
                        disabled=True,
                    ),
                    "部职别": st.column_config.TextColumn(
                        "部职别",
                        help="部职别",
                        disabled=True,
                    ),
                    "外出事由": st.column_config.TextColumn(
                        "外出事由",
                        help="外出事由",
                        disabled=True,
                    ),
                    "外出地点": st.column_config.TextColumn(
                        "外出地点",
                        help="外出地点",
                        disabled=True,
                    ),
                    "外出时间": st.column_config.TextColumn(
                        "外出时间",
                        help="外出时间",
                        disabled=True,
                    ),
                    "拟外出时间": st.column_config.TextColumn(
                        "拟外出时间",
                        help="拟外出时间",
                        disabled=True,
                    ),
                    "联系电话": st.column_config.TextColumn(
                        "联系电话",
                        help="联系电话",
                        disabled=True,
                    ),
                    "归队时间": st.column_config.TextColumn(
                        "归队时间",
                        help="归队时间",
                        disabled=True,
                    ),
                },
                disabled=[
                    "序号",
                    "姓名",
                    "部职别",
                    "外出事由",
                    "外出地点",
                    "外出时间",
                    "拟外出时间",
                    "联系电话",
                    "归队时间",
                ],
            )

            # 获取选中的行
            selected_rows = edited_df[edited_df["选择"] == True]
            selected_register_ids = []

            if not selected_rows.empty:
                # 直接根据选中行的索引找到对应的register ID
                for idx in selected_rows.index:
                    if idx < len(registers):
                        register_id = registers[idx].id
                        selected_register_ids.append(register_id)

            # 更新session state
            st.session_state.selected_militia_outing_registers = selected_register_ids

            # 在表格下方添加分隔线
            if registers:
                st.markdown("---")

            # 显示选择状态
            if st.session_state.selected_militia_outing_registers:
                selected_count = len(st.session_state.selected_militia_outing_registers)
                selected_names = []
                for register_id in st.session_state.selected_militia_outing_registers:
                    register = next((r for r in registers if r.id == register_id), None)
                    if register:
                        selected_names.append(register.name)
                st.toast(
                    f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}"
                )

            # 统一的操作按钮行
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
                ):
                    self._show_add_register_dialog()

            with col2:
                # 查看按钮
                can_view = len(st.session_state.selected_militia_outing_registers) == 1
                if can_view:
                    view_register_id = (
                        st.session_state.selected_militia_outing_registers[0]
                    )
                    if st.button(
                        "👁️ 查看",
                        key=mk(self.key_prefix, "view_btn_table"),
                        help="查看选中的外出登记详情",
                    ):
                        self._show_view_dialog(view_register_id)
                else:
                    help_text = "请选择一条记录进行查看"
                    st.button(
                        "👁️ 查看",
                        disabled=True,
                        key=mk(self.key_prefix, "view_btn_table_disabled"),
                        help=help_text,
                    )

            with col3:
                # 编辑按钮
                can_edit = len(st.session_state.selected_militia_outing_registers) == 1
                if can_edit:
                    edit_register_id = (
                        st.session_state.selected_militia_outing_registers[0]
                    )
                    if st.button(
                        "✏️ 编辑",
                        key=mk(self.key_prefix, "edit_btn_table"),
                        help="编辑选中的外出登记信息",
                    ):
                        self._show_edit_dialog(edit_register_id)
                else:
                    help_text = "请选择一条记录进行编辑"
                    st.button(
                        "✏️ 编辑",
                        disabled=True,
                        key=mk(self.key_prefix, "edit_btn_table_disabled"),
                        help=help_text,
                    )

            with col4:
                has_selection = bool(st.session_state.selected_militia_outing_registers)
                if st.button(
                    "🗑️ 删除",
                    disabled=not has_selection,
                    key=mk(self.key_prefix, "delete_btn_table"),
                ):
                    if has_selection:
                        self._show_delete_dialog()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "refresh_btn_table")):
                    st.session_state.reset_filters = True
                    st.session_state.selected_militia_outing_registers = []
                    # 重置表格计数器，强制重新渲染data_editor
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                st.metric("总数量", len(registers))
        else:
            self._render_simple_table(registers)

    def _render_simple_table(self, registers: List[MilitiaOutingRegister]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")

        # 表头
        cols = st.columns([1, 2, 2, 3, 3, 2, 2, 2, 2])
        headers = [
            "序号",
            "姓名",
            "部职别",
            "外出事由",
            "外出地点",
            "外出时间",
            "拟外出时间",
            "联系电话",
            "归队时间",
        ]

        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")

        st.divider()

        # 显示表格数据
        for i, register in enumerate(registers, 1):
            with st.container():
                cols = st.columns([1, 2, 2, 3, 3, 2, 2, 2, 2])

                cols[0].write(f"**{i}**")
                cols[1].write(register.name or "")
                cols[2].write(register.position or "")
                cols[3].write(register.outing_reason or "")
                cols[4].write(register.outing_location or "")
                cols[5].write(
                    register.outing_date.strftime("%Y-%m-%d")
                    if register.outing_date
                    else ""
                )
                cols[6].write(
                    register.planned_return_date.strftime("%Y-%m-%d")
                    if register.planned_return_date
                    else ""
                )
                cols[7].write(register.contact_phone or "")
                cols[8].write(
                    register.actual_return_date.strftime("%Y-%m-%d")
                    if register.actual_return_date
                    else ""
                )

                # 添加操作按钮
                with st.expander(f"操作 - {register.name}"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("👁️ 查看", key=f"view_{register.id}"):
                            self._show_view_dialog(register.id)
                    with col2:
                        if st.button("✏️ 编辑", key=f"edit_{register.id}"):
                            self._show_edit_dialog(register.id)
                    with col3:
                        if st.button("🗑️ 删除", key=f"delete_{register.id}"):
                            # 临时存储要删除的记录
                            st.session_state.selected_militia_outing_registers = [
                                register.id
                            ]
                            self._show_delete_dialog()

        st.divider()

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_militia_outing_registers

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")

        try:
            # 显示将要删除的记录
            registers_to_delete = []
            for register_id in selected_ids:
                register = self.register_service.get_register_by_id(register_id)
                if register:
                    registers_to_delete.append(register)

            for register in registers_to_delete:
                st.write(f"• {register.name} - {register.outing_reason}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ 确认删除", type="primary", use_container_width=True):
                    try:
                        success_count = 0
                        for register_id in selected_ids:
                            if self.register_service.delete_register(register_id):
                                success_count += 1

                        if success_count > 0:
                            st.success(f"✅ 成功删除 {success_count} 条记录")
                            st.toast(f"🗑️ 已成功删除 {success_count} 条记录", icon="✅")
                            # 清除选择状态
                            st.session_state.selected_militia_outing_registers = []
                            st.rerun()
                        else:
                            st.error("删除失败")
                            st.toast("删除失败", icon="❌")
                    except Exception as e:
                        st.error(f"删除时发生错误: {str(e)}")
                        st.toast(f"删除失败: {str(e)}", icon="❌")

            with col2:
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")

    @st.dialog("新增民兵外出登记", width="large")
    def _show_add_register_dialog(self):
        """显示新增外出登记对话框"""
        # 初始化表单数据
        if "add_militia_outing_register_form_data" not in st.session_state:
            st.session_state.add_militia_outing_register_form_data = {}

        with st.form("add_militia_outing_register_form", clear_on_submit=False):
            st.subheader("新增民兵外出登记")

            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2 = st.columns(2)

            with col1:
                # 姓名字段
                name = st.text_input(
                    "姓名*",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "name", ""
                    ),
                    placeholder="请输入姓名",
                )
                name_error_placeholder = st.empty()  # 错误占位符

                position = st.text_input(
                    "部职别",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "position", ""
                    ),
                    placeholder="请输入部职别",
                )

            with col2:
                outing_reason = st.text_input(
                    "外出事由*",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "outing_reason", ""
                    ),
                    placeholder="请输入外出事由",
                )
                reason_error_placeholder = st.empty()

                outing_location = st.text_input(
                    "外出地点*",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "outing_location", ""
                    ),
                    placeholder="请输入外出地点",
                )
                location_error_placeholder = st.empty()

            # 时间信息
            st.markdown("---")
            st.subheader("⏰ 时间信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                outing_date = st.date_input(
                    "外出时间*",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "outing_date", date.today()
                    ),
                    min_value=date(2000, 1, 1),
                )
                date_error_placeholder = st.empty()

            with col2:
                planned_return_date = st.date_input(
                    "拟外出时间",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "planned_return_date", None
                    ),
                    min_value=date(2000, 1, 1),
                )

            with col3:
                actual_return_date = st.date_input(
                    "归队时间",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "actual_return_date", None
                    ),
                    min_value=date(2000, 1, 1),
                )

            # 联系信息
            st.markdown("---")
            st.subheader("📞 联系信息")
            col1, col2 = st.columns(2)

            with col1:
                contact_phone = st.text_input(
                    "联系电话",
                    value=st.session_state.add_militia_outing_register_form_data.get(
                        "contact_phone", ""
                    ),
                    placeholder="请输入联系电话",
                )

            with col2:
                st.write("")  # 占位

            # 备注
            st.markdown("---")
            remarks = st.text_area(
                "备注",
                value=st.session_state.add_militia_outing_register_form_data.get(
                    "remarks", ""
                ),
                placeholder="请输入备注信息（可选）",
                height=100,
            )

            # 提交按钮
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
            with col2:
                submitted = st.form_submit_button(
                    "✅ 确认新增", type="primary", use_container_width=True
                )

            with col4:
                cancelled = st.form_submit_button("❌ 取消", use_container_width=True)

            if cancelled:
                # 清除表单数据
                st.session_state.add_militia_outing_register_form_data = {}
                st.rerun()

            if submitted:
                # 验证必填字段
                errors = []

                if not name or not name.strip():
                    errors.append("姓名不能为空")
                    name_error_placeholder.error("请输入姓名")

                if not outing_reason or not outing_reason.strip():
                    errors.append("外出事由不能为空")
                    reason_error_placeholder.error("请输入外出事由")

                if not outing_location or not outing_location.strip():
                    errors.append("外出地点不能为空")
                    location_error_placeholder.error("请输入外出地点")

                if not outing_date:
                    errors.append("外出时间不能为空")
                    date_error_placeholder.error("请选择外出时间")

                if not errors:
                    try:
                        register_data = {
                            "name": name.strip(),
                            "position": position.strip() if position else None,
                            "outing_reason": outing_reason.strip(),
                            "outing_location": outing_location.strip(),
                            "outing_date": outing_date,
                            "planned_return_date": planned_return_date,
                            "actual_return_date": actual_return_date,
                            "contact_phone": (
                                contact_phone.strip() if contact_phone else None
                            ),
                            "remarks": remarks.strip() if remarks else None,
                        }

                        if self.register_service.create_register(register_data):
                            # 清除表单数据
                            st.session_state.add_militia_outing_register_form_data = {}
                            st.rerun()
                        else:
                            st.error("❌ 新增失败，请检查数据后重试")

                    except Exception as e:
                        st.error(f"新增时发生错误: {str(e)}")
                else:
                    # 使用toast显示总体提示
                    error_count = len(errors)
                    st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")

    @st.dialog("查看民兵外出登记详情", width="large")
    def _show_view_dialog(self, register_id: int):
        """显示查看对话框"""
        try:
            register = self.register_service.get_register_by_id(register_id)
            if not register:
                st.error("记录不存在")
                return

            st.subheader(f"查看民兵外出登记 - {register.name}")

            # 基本信息
            st.markdown("### 📋 基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("姓名", value=register.name or "", disabled=True)
                st.text_input(
                    "外出事由", value=register.outing_reason or "", disabled=True
                )

            with col2:
                st.text_input("部职别", value=register.position or "", disabled=True)
                st.text_input(
                    "外出地点", value=register.outing_location or "", disabled=True
                )

            st.markdown("---")

            # 时间信息
            st.markdown("### ⏰ 时间信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input(
                    "外出时间",
                    value=(
                        register.outing_date.strftime("%Y-%m-%d")
                        if register.outing_date
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input(
                    "拟外出时间",
                    value=(
                        register.planned_return_date.strftime("%Y-%m-%d")
                        if register.planned_return_date
                        else ""
                    ),
                    disabled=True,
                )

            with col3:
                st.text_input(
                    "归队时间",
                    value=(
                        register.actual_return_date.strftime("%Y-%m-%d")
                        if register.actual_return_date
                        else ""
                    ),
                    disabled=True,
                )

            st.markdown("---")

            # 联系信息
            st.markdown("### 📞 联系信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input(
                    "联系电话", value=register.contact_phone or "", disabled=True
                )

            with col2:
                st.write("")  # 占位

            if register.remarks:
                st.markdown("### 📝 备注")
                st.text_area("备注", value=register.remarks, disabled=True, height=100)

            # 系统信息
            st.markdown("---")
            st.markdown("### ℹ️ 系统信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input(
                    "创建时间",
                    value=(
                        register.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if register.created_at
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input(
                    "更新时间",
                    value=(
                        register.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                        if register.updated_at
                        else ""
                    ),
                    disabled=True,
                )

            # 操作按钮
            st.markdown("---")
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

            with col2:
                if st.button("✏️ 编辑", use_container_width=True):
                    st.session_state.selected_militia_outing_registers = [register.id]
                    self._show_edit_dialog(register.id)

            with col4:
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载外出登记信息时发生错误: {str(e)}")

    @st.dialog("编辑民兵外出登记", width="large")
    def _show_edit_dialog(self, register_id: int):
        """显示编辑对话框"""
        try:
            register = self.register_service.get_register_by_id(register_id)
            if not register:
                st.error("记录不存在")
                return

            # 每次打开编辑对话框都重置表单数据，确保显示最新的数据库数据
            edit_form_key = f"edit_militia_outing_register_form_data_{register_id}"
            # 检查是否是新打开的对话框
            dialog_open_key = f"edit_militia_outing_register_dialog_open_{register_id}"
            if dialog_open_key not in st.session_state:
                st.session_state[dialog_open_key] = True
                # 重置表单数据为数据库中的最新数据
                st.session_state[edit_form_key] = {
                    "name": register.name,
                    "position": register.position,
                    "outing_reason": register.outing_reason,
                    "outing_location": register.outing_location,
                    "outing_date": register.outing_date,
                    "planned_return_date": register.planned_return_date,
                    "actual_return_date": register.actual_return_date,
                    "contact_phone": register.contact_phone,
                    "remarks": register.remarks,
                }

            # 初始化session state
            if edit_form_key not in st.session_state:
                st.session_state[edit_form_key] = {
                    "name": register.name,
                    "position": register.position,
                    "outing_reason": register.outing_reason,
                    "outing_location": register.outing_location,
                    "outing_date": register.outing_date,
                    "planned_return_date": register.planned_return_date,
                    "actual_return_date": register.actual_return_date,
                    "contact_phone": register.contact_phone,
                    "remarks": register.remarks,
                }

            with st.form(f"edit_militia_outing_register_form_{register_id}"):
                st.subheader(f"编辑民兵外出登记 - {register.name}")

                # 基本信息
                st.subheader("📋 基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名*",
                        value=st.session_state[edit_form_key].get("name", ""),
                        placeholder="请输入姓名",
                    )
                    name_error_placeholder = st.empty()

                    position = st.text_input(
                        "部职别",
                        value=st.session_state[edit_form_key].get("position", "") or "",
                        placeholder="请输入部职别",
                    )

                with col2:
                    outing_reason = st.text_input(
                        "外出事由*",
                        value=st.session_state[edit_form_key].get("outing_reason", ""),
                        placeholder="请输入外出事由",
                    )
                    reason_error_placeholder = st.empty()

                    outing_location = st.text_input(
                        "外出地点*",
                        value=st.session_state[edit_form_key].get(
                            "outing_location", ""
                        ),
                        placeholder="请输入外出地点",
                    )
                    location_error_placeholder = st.empty()

                # 时间信息
                st.markdown("---")
                st.subheader("⏰ 时间信息")
                col1, col2, col3 = st.columns(3)

                with col1:
                    outing_date = st.date_input(
                        "外出时间*",
                        value=st.session_state[edit_form_key].get("outing_date"),
                        min_value=date(2000, 1, 1),
                    )
                    date_error_placeholder = st.empty()

                with col2:
                    planned_return_date = st.date_input(
                        "拟外出时间",
                        value=st.session_state[edit_form_key].get(
                            "planned_return_date"
                        ),
                        min_value=date(2000, 1, 1),
                    )

                with col3:
                    actual_return_date = st.date_input(
                        "归队时间",
                        value=st.session_state[edit_form_key].get("actual_return_date"),
                        min_value=date(2000, 1, 1),
                    )

                # 联系信息
                st.markdown("---")
                st.subheader("📞 联系信息")
                col1, col2 = st.columns(2)

                with col1:
                    contact_phone = st.text_input(
                        "联系电话",
                        value=st.session_state[edit_form_key].get("contact_phone", "")
                        or "",
                        placeholder="请输入联系电话",
                    )

                with col2:
                    st.write("")  # 占位

                # 备注
                st.markdown("---")
                remarks = st.text_area(
                    "备注",
                    value=st.session_state[edit_form_key].get("remarks", "") or "",
                    placeholder="请输入备注信息（可选）",
                    height=100,
                )

                # 提交按钮
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
                with col2:
                    submitted = st.form_submit_button(
                        "✅ 确认修改", type="primary", use_container_width=True
                    )

                with col4:
                    cancelled = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                if cancelled:
                    # 清除对话框状态
                    if dialog_open_key in st.session_state:
                        del st.session_state[dialog_open_key]
                    st.rerun()

                if submitted:
                    # 验证必填字段
                    errors = []

                    if not name or not name.strip():
                        errors.append("姓名不能为空")
                        name_error_placeholder.error("请输入姓名")

                    if not outing_reason or not outing_reason.strip():
                        errors.append("外出事由不能为空")
                        reason_error_placeholder.error("请输入外出事由")

                    if not outing_location or not outing_location.strip():
                        errors.append("外出地点不能为空")
                        location_error_placeholder.error("请输入外出地点")

                    if not outing_date:
                        errors.append("外出时间不能为空")
                        date_error_placeholder.error("请选择外出时间")

                    if not errors:
                        try:
                            register_data = {
                                "name": name.strip(),
                                "position": position.strip() if position else None,
                                "outing_reason": outing_reason.strip(),
                                "outing_location": outing_location.strip(),
                                "outing_date": outing_date,
                                "planned_return_date": planned_return_date,
                                "actual_return_date": actual_return_date,
                                "contact_phone": (
                                    contact_phone.strip() if contact_phone else None
                                ),
                                "remarks": remarks.strip() if remarks else None,
                            }

                            if self.register_service.update_register(
                                register_id, register_data
                            ):
                                st.success("✅ 民兵外出登记修改成功！")
                                # 清除对话框状态
                                if dialog_open_key in st.session_state:
                                    del st.session_state[dialog_open_key]
                                st.rerun()
                            else:
                                st.error("❌ 修改失败，请检查数据后重试")

                        except Exception as e:
                            st.error(f"修改时发生错误: {str(e)}")
                    else:
                        # 使用toast显示总体提示
                        error_count = len(errors)
                        st.toast(
                            f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️"
                        )

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")


# 创建页面实例
militia_outing_register_page = MilitiaOutingRegisterPage()
