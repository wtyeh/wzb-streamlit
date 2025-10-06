"""
政治面貌基础数据管理页面

实现要求：页面交互严格参照 `app/pages/militia_outing_register.py` 的风格，提供增删改查操作，数据保存在 `data/config.yaml` 的 `political_statuses` 列表中。
"""
from typing import List

import streamlit as st

from ..utils.config import get_config_loader
from ..utils.key_helpers import mk


class PoliticalStatusManagementPage:
    def __init__(self):
        self.key_prefix = "political_status_mgmt"
        self.cfg = get_config_loader()

    def render(self):
        # st.header("政治面貌基础数据管理")

        # 加载当前配置
        statuses: List[str] = self.cfg.get_political_statuses()

        # 筛选区域（使用 expander 包裹）
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        with st.expander("🔍 筛选条件", expanded=False):
            search_val = st.text_input(
                "搜索",
                placeholder="按名称搜索政治面貌",
                value=("" if reset_filters else st.session_state.get(mk(self.key_prefix, "search"), "")),
                key=mk(self.key_prefix, "search"),
            )

            # 清除筛选按钮（与 militia_outing_register 保持一致）
            if st.button("清除筛选", key=mk(self.key_prefix, "clear_filters")):
                if mk(self.key_prefix, "search") in st.session_state:
                    del st.session_state[mk(self.key_prefix, "search")]
                st.session_state.reset_filters = True
                st.rerun()

        # 过滤列表
        if search_val and search_val.strip():
            filtered = [s for s in statuses if search_val.strip().lower() in s.lower()]
        else:
            filtered = statuses

        if not filtered:
            st.info("未找到符合搜索条件的政治面貌。")

        # 构建用于 data_editor 的表格（保存原始索引为 _idx）
        # 保证 _idx 对应到原始的 statuses 列表索引，序号为展示序号
        filtered_pairs = [
            (orig_i, name)
            for orig_i, name in enumerate(statuses)
            if (not search_val or search_val.strip().lower() in name.lower())
        ]
        table_rows = [
            {"选择": False, "序号": display_i + 1, "名称": name, "_idx": orig_i}
            for display_i, (orig_i, name) in enumerate(filtered_pairs)
        ]

        # 渲染 data_editor，以 CheckboxColumn 做为选择列
        if table_rows:
            import pandas as pd

            df = pd.DataFrame(table_rows)
            edited = st.data_editor(
                df,
                hide_index=True,
                width="stretch",
                num_rows="fixed",
                column_config={
                    "选择": st.column_config.CheckboxColumn("选择", default=False),
                    "序号": st.column_config.NumberColumn("序号"),
                    "名称": st.column_config.TextColumn("名称"),
                    "_idx": None,
                },
                key=mk(self.key_prefix, f"data_editor"),
            )

            # 将选中的行映射回原始索引（注意：filtered 中的顺序与原始 statuses 的索引关系）
            selected_indices = edited[edited["选择"]]["_idx"].tolist()
            st.session_state[f"{self.key_prefix}_selected_indices"] = selected_indices

        st.divider()

        # 操作按钮布局（与其他页面风格一致）
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col1:
            if st.button("➕ 添加", key=mk(self.key_prefix, "add_btn"), width="stretch"):
                self._show_add_dialog()
        with col2:
            selected = st.session_state.get(f"{self.key_prefix}_selected_indices", [])
            st.button(
                "✏️ 编辑",
                disabled=(len(selected) != 1),
                on_click=(lambda: self._show_edit_dialog(selected[0], statuses[selected[0]])) if len(selected) == 1 else None,
                key=mk(self.key_prefix, "edit_btn"),
                width="stretch"
            )
        with col3:
            st.button(
                "🗑️ 删除",
                disabled=(len(st.session_state.get(f"{self.key_prefix}_selected_indices", [])) == 0),
                on_click=self._show_delete_confirmation,
                key=mk(self.key_prefix, "delete_btn"),
                width="stretch"
            )
        with col4:
            if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn"), width="stretch"):
                st.session_state.pop(mk(self.key_prefix, "search"), None)
                st.session_state[f"{self.key_prefix}_selected_indices"] = []
                st.rerun()

    @st.dialog("编辑记录", width="medium")
    def _show_edit_dialog(self, index: int, current_value: str):
        st.write(f"当前值: **{current_value}**")
        new_value = st.text_input("新名称", value=current_value, key=mk(self.key_prefix, f"edit_input_{index}"))
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 保存", type="primary", key=mk(self.key_prefix, "save_edit_btn"), width="stretch"):
                if not new_value or not new_value.strip():
                    st.warning("请输入有效的新名称")
                else:
                    try:
                        self.cfg.update_item("political_statuses", index, new_value.strip())
                        st.success("更新成功")
                        st.rerun()
                    except Exception as e:
                        st.error(f"更新失败: {e}")
        with col2:
            if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_edit_btn"), width="stretch"):
                st.rerun()

    @st.dialog("添加记录", width="medium")
    def _show_add_dialog(self):
        new_value = st.text_input("政治面貌名称", key=mk(self.key_prefix, "add_input"))
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 保存", type="primary", key=mk(self.key_prefix, "save_add_btn"), width="stretch"):
                if not new_value or not new_value.strip():
                    st.warning("请输入有效的政治面貌名称")
                else:
                    try:
                        self.cfg.add_item("political_statuses", new_value.strip())
                        st.success("新增成功")
                        st.rerun()
                    except Exception as e:
                        st.error(f"新增失败: {e}")
        with col2:
            if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_add_btn"), width="stretch"):
                st.rerun()

    @st.dialog("删除确认", width="medium")
    def _show_delete_confirmation(self):
        selected = st.session_state.get(f"{self.key_prefix}_selected_indices", [])
        if not selected:
            st.info("当前未选中任何项目。")
            return
        # 显示待删除项的名称（最多前 10 项）
        all_statuses = self.cfg.get_political_statuses()
        st.warning(f"确认删除选中的 {len(selected)} 项吗？此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("确认删除", type="primary", key=mk(self.key_prefix, "confirm_delete_btn"), width="stretch"):
                try:
                    # 删除时按原始索引排序，避免索引移动问题
                    indices_sorted = sorted(selected)
                    self.cfg.remove_items_by_indices("political_statuses", indices_sorted)
                    st.success("删除成功")
                    # 重置选择
                    st.session_state[f"{self.key_prefix}_selected_indices"] = []
                    st.rerun()
                except Exception as e:
                    st.error(f"删除失败: {e}")
        with col2:
            if st.button("❌ 取消", key=mk(self.key_prefix, "cancel_delete_btn"), width="stretch"):
                st.rerun()
