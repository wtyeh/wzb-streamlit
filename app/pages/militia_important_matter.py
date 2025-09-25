"""
民兵要事登记本页面 - 严格参考militia_officer_roster.py实现
"""

import csv
import io
import json
import os
from datetime import date, datetime
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.militia_important_matter import MilitiaImportantMatter
from ..services.militia_important_matter_service import militia_important_matter_service
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class MilitiaImportantMatterPage:
    """民兵要事登记本页面类"""

    def __init__(self):
        self.matter_service = militia_important_matter_service
        self.key_prefix = "militia_important_matter"
        # 初始化session state
        if "selected_militia_important_matters" not in st.session_state:
            st.session_state.selected_militia_important_matters = []

    def render(self):
        """渲染页面"""
        st.subheader("民兵要事登记本")

        try:
            # 筛选器
            self._render_filters()

            # 加载数据
            year = st.session_state.get("militia_important_matter_year_filter")
            unit = st.session_state.get("militia_important_matter_unit_filter")
            matters = self.matter_service.get_matters_by_filters(year, unit)

            # 数据表格
            if matters:
                self._render_matters_table(matters)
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
                self._show_add_matter_dialog()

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
                st.session_state.selected_militia_important_matters = []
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
            col1, col2, col3 = st.columns([2, 2, 1])

            with col1:
                # 单位筛选
                available_units = self.matter_service.get_available_units()
                selected_unit = st.selectbox(
                    "单位",
                    options=available_units,
                    index=0 if available_units else None,
                    key="militia_important_matter_unit_filter",
                )

            with col2:
                # 年度筛选
                available_years = self.matter_service.get_available_years()
                selected_year = st.selectbox(
                    "年度",
                    options=available_years,
                    index=0 if available_years else None,
                    key="militia_important_matter_year_filter",
                )

            with col3:
                st.write("")  # 占位

    def _render_matters_table(self, matters: List[MilitiaImportantMatter]):
        """渲染民兵要事登记本数据表格"""
        if not matters:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            # 准备DataFrame数据
            df_data = []
            for idx, matter in enumerate(matters):
                record_date_str = (
                    matter.record_date.strftime("%Y-%m-%d")
                    if matter.record_date
                    else ""
                )

                df_data.append(
                    {
                        "选择": False,  # 添加选择列
                        "序号": idx + 1,  # 使用实际行号
                        "年月日": record_date_str,
                        "单位": matter.unit or "",
                        "事件": matter.event or "",
                        "值班员（干部）": matter.duty_officer or "",
                        "应参加（参训）人数": matter.planned_total or 0,
                        "实际参加（参训）人数": matter.actual_total or 0,
                        "到位率（参训率）": matter.attendance_rate or "",
                        "ID": matter.id,  # 隐藏列，用于操作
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
                        "年月日",
                        "单位",
                        "事件",
                        "值班员（干部）",
                        "应参加（参训）人数",
                        "实际参加（参训）人数",
                        "到位率（参训率）",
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
                    "年月日": st.column_config.TextColumn(
                        "年月日",
                        help="记录日期",
                        disabled=True,
                    ),
                    "单位": st.column_config.TextColumn(
                        "单位",
                        help="单位名称",
                        disabled=True,
                    ),
                    "事件": st.column_config.TextColumn(
                        "事件",
                        help="事件内容",
                        disabled=True,
                    ),
                    "值班员（干部）": st.column_config.TextColumn(
                        "值班员（干部）",
                        help="值班员或干部",
                        disabled=True,
                    ),
                    "应参加（参训）人数": st.column_config.NumberColumn(
                        "应参加（参训）人数",
                        help="应参加人数",
                        disabled=True,
                    ),
                    "实际参加（参训）人数": st.column_config.NumberColumn(
                        "实际参加（参训）人数",
                        help="实际参加人数",
                        disabled=True,
                    ),
                    "到位率（参训率）": st.column_config.TextColumn(
                        "到位率（参训率）",
                        help="到位率或参训率",
                        disabled=True,
                    ),
                },
                disabled=[
                    "序号",
                    "年月日",
                    "单位",
                    "事件",
                    "值班员（干部）",
                    "应参加（参训）人数",
                    "实际参加（参训）人数",
                    "到位率（参训率）",
                ],
            )

            # 获取选中的行
            selected_rows = edited_df[edited_df["选择"] == True]
            selected_matter_ids = []

            if not selected_rows.empty:
                # 直接根据选中行的索引找到对应的matter ID
                for idx in selected_rows.index:
                    if idx < len(matters):
                        matter_id = matters[idx].id
                        selected_matter_ids.append(matter_id)

            # 更新session state
            st.session_state.selected_militia_important_matters = selected_matter_ids

            # 在表格下方添加分隔线
            if matters:
                st.markdown("---")

            # 显示选择状态
            if (
                st.session_state.selected_militia_important_matters
                and not st.session_state.get("just_reset", False)
            ):
                selected_count = len(
                    st.session_state.selected_militia_important_matters
                )
                selected_events = []
                for matter_id in st.session_state.selected_militia_important_matters:
                    matter = next((m for m in matters if m.id == matter_id), None)
                    if matter:
                        selected_events.append(
                            matter.event[:20] + "..."
                            if len(matter.event) > 20
                            else matter.event
                        )
                st.toast(
                    f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_events)}"
                )

            # 清除just_reset标志
            if st.session_state.get("just_reset", False):
                st.session_state.just_reset = False

            # 统一的操作按钮行
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
                ):
                    self._show_add_matter_dialog()

            with col2:
                # 查看按钮
                can_view = len(st.session_state.selected_militia_important_matters) == 1
                if can_view:
                    view_matter_id = (
                        st.session_state.selected_militia_important_matters[0]
                    )
                    if st.button(
                        "👁️ 查看",
                        key=mk(self.key_prefix, "view_btn_table"),
                        help="查看选中的要事登记详情",
                    ):
                        self._show_view_dialog(view_matter_id)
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
                can_edit = len(st.session_state.selected_militia_important_matters) == 1
                if can_edit:
                    edit_matter_id = (
                        st.session_state.selected_militia_important_matters[0]
                    )
                    if st.button(
                        "✏️ 编辑",
                        key=mk(self.key_prefix, "edit_btn_table"),
                        help="编辑选中的要事登记信息",
                    ):
                        self._show_edit_dialog(edit_matter_id)
                else:
                    help_text = "请选择一条记录进行编辑"
                    st.button(
                        "✏️ 编辑",
                        disabled=True,
                        key=mk(self.key_prefix, "edit_btn_table_disabled"),
                        help=help_text,
                    )

            with col4:
                has_selection = bool(
                    st.session_state.selected_militia_important_matters
                )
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
                    st.session_state.selected_militia_important_matters = []
                    st.session_state.just_reset = True
                    # 重置表格计数器，强制重新渲染data_editor
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                st.metric("总数量", len(matters))
        else:
            self._render_simple_table(matters)

    def _render_simple_table(self, matters: List[MilitiaImportantMatter]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")

        # 表头
        cols = st.columns([1, 2, 3, 3, 2, 2, 2, 2])
        headers = [
            "序号",
            "年月日",
            "单位",
            "事件",
            "值班员（干部）",
            "应参加（参训）人数",
            "实际参加（参训）人数",
            "到位率（参训率）",
        ]

        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")

        st.divider()

        # 显示表格数据
        for i, matter in enumerate(matters, 1):
            with st.container():
                cols = st.columns([1, 2, 3, 3, 2, 2, 2, 2])

                cols[0].write(f"**{matter.serial_number or i}**")
                cols[1].write(
                    matter.record_date.strftime("%Y-%m-%d")
                    if matter.record_date
                    else ""
                )
                cols[2].write(matter.unit or "")
                cols[3].write(matter.event or "")
                cols[4].write(matter.duty_officer or "")
                cols[5].write(str(matter.planned_total or 0))
                cols[6].write(str(matter.actual_total or 0))
                cols[7].write(matter.attendance_rate or "")

                # 添加操作按钮
                with st.expander(f"操作 - {matter.event[:20]}"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("👁️ 查看", key=f"view_{matter.id}"):
                            self._show_view_dialog(matter.id)
                    with col2:
                        if st.button("✏️ 编辑", key=f"edit_{matter.id}"):
                            self._show_edit_dialog(matter.id)
                    with col3:
                        if st.button("🗑️ 删除", key=f"delete_{matter.id}"):
                            # 临时存储要删除的记录
                            st.session_state.selected_militia_important_matters = [
                                matter.id
                            ]
                            self._show_delete_dialog()

        st.divider()

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_militia_important_matters

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")

        try:
            # 显示将要删除的记录
            matters_to_delete = []
            for matter_id in selected_ids:
                matter = self.matter_service.get_matter_by_id(matter_id)
                if matter:
                    matters_to_delete.append(matter)

            for matter in matters_to_delete:
                event_display = (
                    matter.event[:50] + "..."
                    if len(matter.event) > 50
                    else matter.event
                )
                st.write(f"• {matter.unit} - {event_display}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ 确认删除", type="primary", use_container_width=True):
                    try:
                        success_count = 0
                        for matter_id in selected_ids:
                            if self.matter_service.delete_matter(matter_id):
                                success_count += 1

                        if success_count > 0:
                            st.success(f"✅ 成功删除 {success_count} 条记录")
                            # 清除选择状态
                            st.session_state.selected_militia_important_matters = []
                            st.rerun()
                        else:
                            st.error("删除失败")
                    except Exception as e:
                        st.error(f"删除时发生错误: {str(e)}")

            with col2:
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")

    @st.dialog("新增民兵要事登记", width="large")
    def _show_add_matter_dialog(self):
        """显示新增要事登记对话框"""
        # 新增民兵要事登记（基本信息）
        st.subheader("📋 基本信息")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            unit = st.text_input(
                "单位*",
                placeholder="请输入单位名称",
                key="add_unit",
            )
            unit_error_placeholder = st.empty()

        with col2:
            record_date = st.date_input(
                "年月日*",
                value=date.today(),
                min_value=date(1900, 1, 1),
                key="add_record_date",
            )
            record_date_error_placeholder = st.empty()

        with col3:
            # 根据选择的日期自动计算星期几
            weekday_names = ["一", "二", "三", "四", "五", "六", "日"]
            if record_date:
                # weekday()返回0-6，对应周一到周日，需要调整为中文星期
                weekday_index = record_date.weekday()  # 0=Monday, 6=Sunday
                auto_weekday = weekday_names[weekday_index]
            else:
                auto_weekday = ""

            weekday = st.text_input(
                "星期", value=auto_weekday, disabled=True, key="add_weekday"
            )

        with col4:
            weather = st.text_input(
                "天气",
                placeholder="如：晴天、雨天等",
                key="add_weather",
            )

        # 事件
        event = st.text_area(
            "事件*",
            placeholder="请输入事件内容",
            height=100,
            key="add_event",
        )
        event_error_placeholder = st.empty()

        # 参加（参训）人数统计
        st.subheader("👥 参加（参训）人数")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**应参加（参训）人数**")
            planned_officers = st.number_input(
                "专武干部",
                min_value=0,
                value=0,
                key="add_planned_officers",
            )
            planned_militia = st.number_input(
                "民兵",
                min_value=0,
                value=0,
                key="add_planned_militia",
            )
            planned_total = planned_officers + planned_militia
            st.metric("合计", planned_total)

        with col2:
            st.write("**实际参加（参训）人数**")
            actual_officers = st.number_input(
                "专武干部",
                min_value=0,
                value=0,
                key="add_actual_officers",
            )
            actual_militia = st.number_input(
                "民兵",
                min_value=0,
                value=0,
                key="add_actual_militia",
            )
            actual_total = actual_officers + actual_militia
            st.metric("合计", actual_total)

        with col3:
            st.write("**到位率（参训率）**")
            if planned_total > 0:
                attendance_rate = f"{(actual_total / planned_total * 100):.1f}%"
            else:
                attendance_rate = "0%"
            st.metric("到位率", attendance_rate)

        # 主要内容 - 详细活动安排
        st.subheader("📅 日教育、训练或组织参加会议、活动以及执行其它任务情况")

        # 上午安排
        with st.expander("🌅 上午安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 初始化session state存储上午安排
            if "add_morning_schedules" not in st.session_state:
                st.session_state.add_morning_schedules = [
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                ]

            # 初始化删除标记
            if "morning_to_delete" not in st.session_state:
                st.session_state.morning_to_delete = set()

            # 处理删除标记，移除已标记的项目
            if st.session_state.morning_to_delete:
                indices_to_remove = sorted(
                    st.session_state.morning_to_delete, reverse=True
                )
                for idx in indices_to_remove:
                    if idx < len(st.session_state.add_morning_schedules):
                        st.session_state.add_morning_schedules.pop(idx)
                st.session_state.morning_to_delete.clear()

            # 添加按钮放在顶部
            if st.button("➕ 添加上午安排", key="add_morning_schedule_btn"):
                st.session_state.add_morning_schedules.append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(st.session_state.add_morning_schedules):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule["time"],
                        key=f"add_morning_time_{i}",
                        placeholder="如：9:00-10:00",
                    )
                    st.session_state.add_morning_schedules[i]["time"] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule["content"],
                        key=f"add_morning_content_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state.add_morning_schedules[i]["content"] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule["location"],
                        key=f"add_morning_location_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state.add_morning_schedules[i]["location"] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule["planned"],
                        key=f"add_morning_planned_{i}",
                    )
                    st.session_state.add_morning_schedules[i]["planned"] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule["actual"],
                        key=f"add_morning_actual_{i}",
                    )
                    st.session_state.add_morning_schedules[i]["actual"] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"add_morning_rate_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if len(st.session_state.add_morning_schedules) > 1:
                        st.markdown("")
                        delete_key = (
                            f"delete_morning_schedule_{i}_{hash(str(schedule))}"
                        )
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.markdown("")
                            st.session_state.morning_to_delete.add(i)

        # 下午安排
        with st.expander("🌞 下午安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 初始化session state存储下午安排
            if "add_afternoon_schedules" not in st.session_state:
                st.session_state.add_afternoon_schedules = [
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                ]

            # 初始化删除标记
            if "afternoon_to_delete" not in st.session_state:
                st.session_state.afternoon_to_delete = set()

            # 处理删除标记，移除已标记的项目
            if st.session_state.afternoon_to_delete:
                indices_to_remove = sorted(
                    st.session_state.afternoon_to_delete, reverse=True
                )
                for idx in indices_to_remove:
                    if idx < len(st.session_state.add_afternoon_schedules):
                        st.session_state.add_afternoon_schedules.pop(idx)
                st.session_state.afternoon_to_delete.clear()

            # 添加按钮放在顶部
            if st.button("➕ 添加下午安排", key="add_afternoon_schedule_btn"):
                st.session_state.add_afternoon_schedules.append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(st.session_state.add_afternoon_schedules):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule["time"],
                        key=f"add_afternoon_time_{i}",
                        placeholder="如：13:00-14:00",
                    )
                    st.session_state.add_afternoon_schedules[i]["time"] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule["content"],
                        key=f"add_afternoon_content_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state.add_afternoon_schedules[i]["content"] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule["location"],
                        key=f"add_afternoon_location_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state.add_afternoon_schedules[i]["location"] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule["planned"],
                        key=f"add_afternoon_planned_{i}",
                    )
                    st.session_state.add_afternoon_schedules[i]["planned"] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule["actual"],
                        key=f"add_afternoon_actual_{i}",
                    )
                    st.session_state.add_afternoon_schedules[i]["actual"] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"add_afternoon_rate_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if len(st.session_state.add_afternoon_schedules) > 1:
                        st.markdown("")
                        delete_key = (
                            f"delete_afternoon_schedule_{i}_{hash(str(schedule))}"
                        )
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.session_state.afternoon_to_delete.add(i)

        # 晚上安排
        with st.expander("🌙 晚上安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 初始化session state存储晚上安排
            if "add_evening_schedules" not in st.session_state:
                st.session_state.add_evening_schedules = [
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                ]

            # 初始化删除标记
            if "evening_to_delete" not in st.session_state:
                st.session_state.evening_to_delete = set()

            # 处理删除标记，移除已标记的项目
            if st.session_state.evening_to_delete:
                indices_to_remove = sorted(
                    st.session_state.evening_to_delete, reverse=True
                )
                for idx in indices_to_remove:
                    if idx < len(st.session_state.add_evening_schedules):
                        st.session_state.add_evening_schedules.pop(idx)
                st.session_state.evening_to_delete.clear()

            # 添加按钮放在顶部
            if st.button("➕ 添加晚上安排", key="add_evening_schedule_btn"):
                st.session_state.add_evening_schedules.append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(st.session_state.add_evening_schedules):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule["time"],
                        key=f"add_evening_time_{i}",
                        placeholder="如：19:00-20:00",
                    )
                    st.session_state.add_evening_schedules[i]["time"] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule["content"],
                        key=f"add_evening_content_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state.add_evening_schedules[i]["content"] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule["location"],
                        key=f"add_evening_location_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state.add_evening_schedules[i]["location"] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule["planned"],
                        key=f"add_evening_planned_{i}",
                    )
                    st.session_state.add_evening_schedules[i]["planned"] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule["actual"],
                        key=f"add_evening_actual_{i}",
                    )
                    st.session_state.add_evening_schedules[i]["actual"] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"add_evening_rate_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if len(st.session_state.add_evening_schedules) > 1:
                        st.markdown("")
                        delete_key = (
                            f"delete_evening_schedule_{i}_{hash(str(schedule))}"
                        )
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.session_state.evening_to_delete.add(i)

        # 详细记录
        st.subheader("📝 详细记录")

        # 应用中文样式
        ChineseQuillEditor.apply_chinese_styles()

        # 修改为每行一个，不再使用2列布局
        st.write("**动用武器装备情况**")
        weapon_equipment = ChineseQuillEditor.render_editor(
            key="add_weapon_equipment",
            placeholder="请输入动用武器装备情况...",
            value="",
            apply_styles=True,
        )

        st.write("**训练弹药、油料消耗情况**")
        ammunition_fuel = ChineseQuillEditor.render_editor(
            key="add_ammunition_fuel",
            placeholder="请输入训练弹药、油料消耗情况...",
            value="",
            apply_styles=True,
        )

        st.write("**工作（训练）情况讲评**")
        work_evaluation = ChineseQuillEditor.render_editor(
            key="add_work_evaluation",
            placeholder="请输入工作（训练）情况讲评...",
            value="",
            apply_styles=True,
        )

        st.write("**其他事项**")
        other_matters = ChineseQuillEditor.render_editor(
            key="add_other_matters",
            placeholder="请输入其他事项...",
            value="",
            apply_styles=True,
        )

        # 签字信息
        st.subheader("✍️ 签字信息")
        col1, col2 = st.columns(2)

        with col1:
            duty_officer = st.text_input(
                "值班员（干部）",
                placeholder="请输入值班员或干部姓名",
                key="add_duty_officer",
            )

        with col2:
            leader_signature = st.text_input(
                "领导签字", placeholder="请输入领导姓名", key="add_leader_signature"
            )

        # 操作按钮区域（最后显示）
        st.markdown("---")  # 分隔线
        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "✅ 保存",
                type="primary",
                use_container_width=True,
                key="add_submit_btn",
            ):
                # 清除之前的错误信息
                record_date_error_placeholder.empty()
                unit_error_placeholder.empty()
                event_error_placeholder.empty()

                # 收集验证错误
                validation_errors = {}

                # 验证必填字段
                if not record_date:
                    validation_errors["record_date"] = "请选择记录日期"
                if not unit or not unit.strip():
                    validation_errors["unit"] = "请输入单位名称"
                if not event or not event.strip():
                    validation_errors["event"] = "请输入事件内容"

                if validation_errors:
                    # 显示字段级错误信息
                    for field_name, error_msg in validation_errors.items():
                        if field_name == "record_date":
                            record_date_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "unit":
                            unit_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "event":
                            event_error_placeholder.error(f"❌ {error_msg}")

                    # 使用toast显示总体提示
                    error_count = len(validation_errors)
                    st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")
                    return

                try:
                    import json

                    # 收集表单数据
                    form_data = {
                        "record_date": record_date,
                        "weekday": weekday,
                        "weather": weather,
                        "unit": unit.strip(),
                        "event": event.strip(),
                        "planned_officers": planned_officers,
                        "planned_militia": planned_militia,
                        "planned_total": planned_total,
                        "actual_officers": actual_officers,
                        "actual_militia": actual_militia,
                        "actual_total": actual_total,
                        "attendance_rate": attendance_rate,
                        "duty_officer": duty_officer,
                        "leader_signature": leader_signature,
                        "weapon_equipment": weapon_equipment,
                        "ammunition_fuel": ammunition_fuel,
                        "work_evaluation": work_evaluation,
                        "other_matters": other_matters,
                    }

                    # 添加动态时间段数据
                    def filter_empty_schedules(schedules):
                        return [
                            s
                            for s in schedules
                            if s.get("content")
                            or s.get("location")
                            or s.get("planned", 0) > 0
                            or s.get("actual", 0) > 0
                        ]

                    morning_schedules = st.session_state.get(
                        "add_morning_schedules", []
                    )
                    afternoon_schedules = st.session_state.get(
                        "add_afternoon_schedules", []
                    )
                    evening_schedules = st.session_state.get(
                        "add_evening_schedules", []
                    )

                    # 过滤掉空的安排
                    morning_schedules = filter_empty_schedules(morning_schedules)
                    afternoon_schedules = filter_empty_schedules(afternoon_schedules)
                    evening_schedules = filter_empty_schedules(evening_schedules)

                    form_data["morning_schedules"] = (
                        json.dumps(morning_schedules, ensure_ascii=False)
                        if morning_schedules
                        else None
                    )
                    form_data["afternoon_schedules"] = (
                        json.dumps(afternoon_schedules, ensure_ascii=False)
                        if afternoon_schedules
                        else None
                    )
                    form_data["evening_schedules"] = (
                        json.dumps(evening_schedules, ensure_ascii=False)
                        if evening_schedules
                        else None
                    )

                    # 验证数据
                    is_valid, error_message = self.matter_service.validate_matter_data(
                        form_data
                    )

                    if not is_valid:
                        st.error(f"❌ {error_message}")
                        return

                    # 创建新记录
                    new_matter = self.matter_service.create_matter(form_data)
                    if new_matter:
                        st.success(f"✅ 成功创建要事登记记录: {event[:20]}")

                        # 清空所有相关的session state
                        keys_to_clear = [
                            k for k in st.session_state.keys() if k.startswith("add_")
                        ]
                        for key in keys_to_clear:
                            if key in st.session_state:
                                del st.session_state[key]

                        st.rerun()
                    else:
                        st.error("❌ 创建失败：请检查数据")

                except Exception as e:
                    st.error(f"❌ 创建失败: {str(e)}")

        with col2:
            if st.button("❌ 取消", use_container_width=True, key="add_cancel_btn"):
                # 清空所有相关的session state
                keys_to_clear = [
                    k for k in st.session_state.keys() if k.startswith("add_")
                ]
                for key in keys_to_clear:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()

    @st.dialog("查看民兵要事登记", width="large")
    def _show_view_dialog(self, matter_id: int):
        """显示查看要事登记对话框"""
        matter = self.matter_service.get_matter_by_id(matter_id)

        if not matter:
            st.error("未找到指定的要事登记记录")
            return

        # 基本信息
        st.subheader("📋 基本信息")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.text_input(
                "单位",
                value=matter.unit or "",
                disabled=True,
            )

        with col2:
            st.text_input(
                "年月日",
                value=(
                    matter.record_date.strftime("%Y-%m-%d")
                    if matter.record_date
                    else ""
                ),
                disabled=True,
            )

        with col3:
            st.text_input(
                "星期",
                value=matter.weekday or "",
                disabled=True,
            )

        with col4:
            st.text_input(
                "天气",
                value=matter.weather or "",
                disabled=True,
            )

        # 事件
        st.text_area(
            "事件",
            value=matter.event or "",
            disabled=True,
            height=100,
        )

        # 参加（参训）人数统计
        st.subheader("👥 参加（参训）人数")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**应参加（参训）人数**")
            st.metric("专武干部", matter.planned_officers or 0)
            st.metric("民兵", matter.planned_militia or 0)
            st.metric("合计", matter.planned_total or 0)

        with col2:
            st.write("**实际参加（参训）人数**")
            st.metric("专武干部", matter.actual_officers or 0)
            st.metric("民兵", matter.actual_militia or 0)
            st.metric("合计", matter.actual_total or 0)

        with col3:
            st.write("**到位率（参训率）**")
            st.metric("到位率", matter.attendance_rate or "0%")

        # 详细活动安排
        st.subheader("📅 详细活动安排")

        def show_dynamic_schedule(period_name, schedule_data):
            """显示动态日程安排"""
            if schedule_data:
                try:
                    schedules = (
                        json.loads(schedule_data)
                        if isinstance(schedule_data, str)
                        else schedule_data
                    )
                    if schedules and len(schedules) > 0:
                        for i, schedule in enumerate(schedules):
                            if (
                                schedule.get("time")
                                or schedule.get("content")
                                or schedule.get("location")
                            ):
                                st.write(f"**安排 {i+1}**")
                                col1, col2, col3, col4, col5 = st.columns(
                                    [2, 3, 2, 1, 1]
                                )

                                with col1:
                                    st.text_input(
                                        "时间段",
                                        value=schedule.get("time", ""),
                                        disabled=True,
                                        key=f"view_{period_name}_time_{i}",
                                    )

                                with col2:
                                    st.text_input(
                                        "内容",
                                        value=schedule.get("content", ""),
                                        disabled=True,
                                        key=f"view_{period_name}_content_{i}",
                                    )

                                with col3:
                                    st.text_input(
                                        "地点",
                                        value=schedule.get("location", ""),
                                        disabled=True,
                                        key=f"view_{period_name}_location_{i}",
                                    )

                                with col4:
                                    st.text_input(
                                        "应到",
                                        value=str(schedule.get("planned", 0)),
                                        disabled=True,
                                        key=f"view_{period_name}_planned_{i}",
                                    )

                                with col5:
                                    planned = schedule.get("planned", 0)
                                    actual = schedule.get("actual", 0)
                                    if planned > 0:
                                        rate = f"{(actual / planned * 100):.1f}%"
                                    else:
                                        rate = "0%"
                                    st.text_input(
                                        "实到",
                                        value=str(actual),
                                        disabled=True,
                                        key=f"view_{period_name}_actual_{i}",
                                    )
                except (json.JSONDecodeError, TypeError, AttributeError):
                    st.write("暂无安排数据")
            else:
                st.write("暂无安排")

        # 上午安排
        with st.expander("🌅 上午安排", expanded=True):
            show_dynamic_schedule("morning", matter.morning_schedules)

        # 下午安排
        with st.expander("🌞 下午安排", expanded=True):
            show_dynamic_schedule("afternoon", matter.afternoon_schedules)

        # 晚上安排
        with st.expander("🌙 晚上安排", expanded=True):
            show_dynamic_schedule("evening", matter.evening_schedules)

        # 详细记录
        st.subheader("📝 详细记录")

        if matter.weapon_equipment:
            st.write("**动用武器装备情况**")
            st.markdown(matter.weapon_equipment, unsafe_allow_html=True)

        if matter.work_evaluation:
            st.write("**工作（训练）情况讲评**")
            st.markdown(matter.work_evaluation, unsafe_allow_html=True)

        if matter.ammunition_fuel:
            st.write("**训练弹药、油料消耗情况**")
            st.markdown(matter.ammunition_fuel, unsafe_allow_html=True)

        if matter.other_matters:
            st.write("**其他事项**")
            st.markdown(matter.other_matters, unsafe_allow_html=True)

        # 签字信息
        st.subheader("✍️ 签字信息")
        col1, col2 = st.columns(2)

        with col1:
            st.text_input(
                "值班员（干部）",
                value=matter.duty_officer or "",
                disabled=True,
            )

        with col2:
            st.text_input(
                "领导签字",
                value=matter.leader_signature or "",
                disabled=True,
            )

        # 关闭按钮
        if st.button("❌ 取消", use_container_width=True):
            st.rerun()

    @st.dialog("编辑民兵要事登记", width="large")
    def _show_edit_dialog(self, matter_id: int):
        """显示编辑要事登记对话框"""
        matter = self.matter_service.get_matter_by_id(matter_id)

        if not matter:
            st.error("未找到指定的要事登记记录")
            return

        # 编辑民兵要事登记（基本信息）
        st.subheader("📋 基本信息")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            unit = st.text_input(
                "单位*",
                value=matter.unit or "",
                placeholder="请输入单位名称",
                key=f"edit_unit_{matter_id}",
            )
            unit_error_placeholder = st.empty()

        with col2:
            record_date = st.date_input(
                "年月日*",
                value=matter.record_date if matter.record_date else date.today(),
                min_value=date(1900, 1, 1),
                key=f"edit_record_date_{matter_id}",
            )
            record_date_error_placeholder = st.empty()

        with col3:
            # 根据选择的日期自动计算星期几
            weekday_names = ["一", "二", "三", "四", "五", "六", "日"]
            if record_date:
                # weekday()返回0-6，对应周一到周日，需要调整为中文星期
                weekday_index = record_date.weekday()  # 0=Monday, 6=Sunday
                auto_weekday = weekday_names[weekday_index]
            else:
                auto_weekday = matter.weekday or ""

            weekday = st.text_input(
                "星期",
                value=auto_weekday,
                disabled=True,
                key=f"edit_weekday_{matter_id}",
            )

        with col4:
            weather = st.text_input(
                "天气",
                value=matter.weather or "",
                placeholder="如：晴天、雨天等",
                key=f"edit_weather_{matter_id}",
            )

        # 事件
        event = st.text_area(
            "事件*",
            value=matter.event or "",
            placeholder="请输入事件内容",
            height=100,
            key=f"edit_event_{matter_id}",
        )
        event_error_placeholder = st.empty()

        # 参加（参训）人数统计
        st.subheader("👥 参加（参训）人数")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**应参加（参训）人数**")
            planned_officers = st.number_input(
                "专武干部",
                min_value=0,
                value=matter.planned_officers or 0,
                key=f"edit_planned_officers_{matter_id}",
            )
            planned_militia = st.number_input(
                "民兵",
                min_value=0,
                value=matter.planned_militia or 0,
                key=f"edit_planned_militia_{matter_id}",
            )
            planned_total = planned_officers + planned_militia
            st.metric("合计", planned_total)

        with col2:
            st.write("**实际参加（参训）人数**")
            actual_officers = st.number_input(
                "专武干部",
                min_value=0,
                value=matter.actual_officers or 0,
                key=f"edit_actual_officers_{matter_id}",
            )
            actual_militia = st.number_input(
                "民兵",
                min_value=0,
                value=matter.actual_militia or 0,
                key=f"edit_actual_militia_{matter_id}",
            )
            actual_total = actual_officers + actual_militia
            st.metric("合计", actual_total)

        with col3:
            st.write("**到位率（参训率）**")
            if planned_total > 0:
                attendance_rate = f"{(actual_total / planned_total * 100):.1f}%"
            else:
                attendance_rate = "0%"
            st.metric("到位率", attendance_rate)

        # 详细活动安排
        st.subheader("📅 日教育、训练或组织参加会议、活动以及执行其它任务情况")

        # 解析现有的JSON数据或从旧格式转换
        import json

        # 初始化编辑模式的session state存储
        if f"edit_morning_schedules_{matter_id}" not in st.session_state:
            if matter.morning_schedules:
                raw_schedules = json.loads(matter.morning_schedules)
                # 标准化schedule格式，确保所有必需的键都存在
                normalized_schedules = []
                for schedule in raw_schedules:
                    normalized_schedule = {
                        "time": schedule.get("time", ""),
                        "content": schedule.get(
                            "content", schedule.get("activity", "")
                        ),  # 兼容activity字段
                        "location": schedule.get("location", ""),
                        "planned": schedule.get("planned", 0),
                        "actual": schedule.get("actual", 0),
                    }
                    normalized_schedules.append(normalized_schedule)
                st.session_state[f"edit_morning_schedules_{matter_id}"] = (
                    normalized_schedules
                )
            else:
                # 从旧格式转换
                morning_schedules = []
                for time in ["9", "10", "11"]:
                    content = getattr(matter, f"morning_{time}_content", "") or ""
                    location = getattr(matter, f"morning_{time}_location", "") or ""
                    planned = getattr(matter, f"morning_{time}_planned", 0) or 0
                    actual = getattr(matter, f"morning_{time}_actual", 0) or 0

                    if content or location or planned or actual:
                        morning_schedules.append(
                            {
                                "time": f"{time}:00",
                                "content": content,
                                "location": location,
                                "planned": planned,
                                "actual": actual,
                            }
                        )

                if not morning_schedules:
                    morning_schedules = [
                        {
                            "time": "",
                            "content": "",
                            "location": "",
                            "planned": 0,
                            "actual": 0,
                        }
                    ]
                st.session_state[f"edit_morning_schedules_{matter_id}"] = (
                    morning_schedules
                )

        if f"edit_afternoon_schedules_{matter_id}" not in st.session_state:
            if matter.afternoon_schedules:
                raw_schedules = json.loads(matter.afternoon_schedules)
                # 标准化schedule格式，确保所有必需的键都存在
                normalized_schedules = []
                for schedule in raw_schedules:
                    normalized_schedule = {
                        "time": schedule.get("time", ""),
                        "content": schedule.get(
                            "content", schedule.get("activity", "")
                        ),  # 兼容activity字段
                        "location": schedule.get("location", ""),
                        "planned": schedule.get("planned", 0),
                        "actual": schedule.get("actual", 0),
                    }
                    normalized_schedules.append(normalized_schedule)
                st.session_state[f"edit_afternoon_schedules_{matter_id}"] = (
                    normalized_schedules
                )
            else:
                # 从旧格式转换
                afternoon_schedules = []
                for time in ["13", "14", "15"]:
                    content = getattr(matter, f"afternoon_{time}_content", "") or ""
                    location = getattr(matter, f"afternoon_{time}_location", "") or ""
                    planned = getattr(matter, f"afternoon_{time}_planned", 0) or 0
                    actual = getattr(matter, f"afternoon_{time}_actual", 0) or 0

                    if content or location or planned or actual:
                        afternoon_schedules.append(
                            {
                                "time": f"{time}:00",
                                "content": content,
                                "location": location,
                                "planned": planned,
                                "actual": actual,
                            }
                        )

                if not afternoon_schedules:
                    afternoon_schedules = [
                        {
                            "time": "",
                            "content": "",
                            "location": "",
                            "planned": 0,
                            "actual": 0,
                        }
                    ]
                st.session_state[f"edit_afternoon_schedules_{matter_id}"] = (
                    afternoon_schedules
                )

        if f"edit_evening_schedules_{matter_id}" not in st.session_state:
            if matter.evening_schedules:
                raw_schedules = json.loads(matter.evening_schedules)
                # 标准化schedule格式，确保所有必需的键都存在
                normalized_schedules = []
                for schedule in raw_schedules:
                    normalized_schedule = {
                        "time": schedule.get("time", ""),
                        "content": schedule.get(
                            "content", schedule.get("activity", "")
                        ),  # 兼容activity字段
                        "location": schedule.get("location", ""),
                        "planned": schedule.get("planned", 0),
                        "actual": schedule.get("actual", 0),
                    }
                    normalized_schedules.append(normalized_schedule)
                st.session_state[f"edit_evening_schedules_{matter_id}"] = (
                    normalized_schedules
                )
            else:
                # 从旧格式转换
                evening_schedules = []
                for time in ["19", "20"]:
                    content = getattr(matter, f"evening_{time}_content", "") or ""
                    location = getattr(matter, f"evening_{time}_location", "") or ""
                    planned = getattr(matter, f"evening_{time}_planned", 0) or 0
                    actual = getattr(matter, f"evening_{time}_actual", 0) or 0

                    if content or location or planned or actual:
                        evening_schedules.append(
                            {
                                "time": f"{time}:00",
                                "content": content,
                                "location": location,
                                "planned": planned,
                                "actual": actual,
                            }
                        )

                if not evening_schedules:
                    evening_schedules = [
                        {
                            "time": "",
                            "content": "",
                            "location": "",
                            "planned": 0,
                            "actual": 0,
                        }
                    ]
                st.session_state[f"edit_evening_schedules_{matter_id}"] = (
                    evening_schedules
                )

        # 上午安排
        with st.expander("🌅 上午安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 添加按钮放在顶部
            if st.button(
                "➕ 添加上午安排", key=f"edit_add_morning_schedule_btn_{matter_id}"
            ):
                st.session_state[f"edit_morning_schedules_{matter_id}"].append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(
                st.session_state[f"edit_morning_schedules_{matter_id}"]
            ):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule.get("time", "") if schedule else "",
                        key=f"edit_morning_time_{matter_id}_{i}",
                        placeholder="如：9:00-10:00",
                    )
                    st.session_state[f"edit_morning_schedules_{matter_id}"][i][
                        "time"
                    ] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule.get("content", "") if schedule else "",
                        key=f"edit_morning_content_{matter_id}_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state[f"edit_morning_schedules_{matter_id}"][i][
                        "content"
                    ] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule.get("location", "") if schedule else "",
                        key=f"edit_morning_location_{matter_id}_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state[f"edit_morning_schedules_{matter_id}"][i][
                        "location"
                    ] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule.get("planned", 0) if schedule else 0,
                        key=f"edit_morning_planned_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_morning_schedules_{matter_id}"][i][
                        "planned"
                    ] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule.get("actual", 0) if schedule else 0,
                        key=f"edit_morning_actual_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_morning_schedules_{matter_id}"][i][
                        "actual"
                    ] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"edit_morning_rate_{matter_id}_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if len(st.session_state[f"edit_morning_schedules_{matter_id}"]) > 1:
                        st.markdown("")
                        delete_key = f"edit_delete_morning_schedule_{matter_id}_{i}_{hash(str(schedule))}"
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.session_state[f"edit_morning_schedules_{matter_id}"].pop(
                                i
                            )

        # 下午安排
        with st.expander("🌞 下午安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 添加按钮放在顶部
            if st.button(
                "➕ 添加下午安排",
                key=f"edit_add_afternoon_schedule_btn_{matter_id}",
            ):
                st.session_state[f"edit_afternoon_schedules_{matter_id}"].append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(
                st.session_state[f"edit_afternoon_schedules_{matter_id}"]
            ):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule.get("time", "") if schedule else "",
                        key=f"edit_afternoon_time_{matter_id}_{i}",
                        placeholder="如：13:00-14:00",
                    )
                    st.session_state[f"edit_afternoon_schedules_{matter_id}"][i][
                        "time"
                    ] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule.get("content", "") if schedule else "",
                        key=f"edit_afternoon_content_{matter_id}_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state[f"edit_afternoon_schedules_{matter_id}"][i][
                        "content"
                    ] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule.get("location", "") if schedule else "",
                        key=f"edit_afternoon_location_{matter_id}_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state[f"edit_afternoon_schedules_{matter_id}"][i][
                        "location"
                    ] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule.get("planned", 0) if schedule else 0,
                        key=f"edit_afternoon_planned_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_afternoon_schedules_{matter_id}"][i][
                        "planned"
                    ] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule.get("actual", 0) if schedule else 0,
                        key=f"edit_afternoon_actual_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_afternoon_schedules_{matter_id}"][i][
                        "actual"
                    ] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"edit_afternoon_rate_{matter_id}_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if (
                        len(st.session_state[f"edit_afternoon_schedules_{matter_id}"])
                        > 1
                    ):
                        st.markdown("")
                        delete_key = f"edit_delete_afternoon_schedule_{matter_id}_{i}_{hash(str(schedule))}"
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.session_state[
                                f"edit_afternoon_schedules_{matter_id}"
                            ].pop(i)

        # 晚上安排
        with st.expander("🌙 晚上安排", expanded=True):
            st.write("可以添加多个时间段的安排")

            # 添加按钮放在顶部
            if st.button(
                "➕ 添加晚上安排", key=f"edit_add_evening_schedule_btn_{matter_id}"
            ):
                st.session_state[f"edit_evening_schedules_{matter_id}"].append(
                    {
                        "time": "",
                        "content": "",
                        "location": "",
                        "planned": 0,
                        "actual": 0,
                    }
                )

            # 显示当前的安排列表
            for i, schedule in enumerate(
                st.session_state[f"edit_evening_schedules_{matter_id}"]
            ):
                st.write(f"**安排 {i+1}**")
                col1, col2, col3, col4, col5, col6, col7 = st.columns(
                    [2, 3, 2, 1, 1, 1, 0.5]
                )

                with col1:
                    time_input = st.text_input(
                        "时间段",
                        value=schedule.get("time", "") if schedule else "",
                        key=f"edit_evening_time_{matter_id}_{i}",
                        placeholder="如：19:00-20:00",
                    )
                    st.session_state[f"edit_evening_schedules_{matter_id}"][i][
                        "time"
                    ] = time_input

                with col2:
                    content = st.text_input(
                        "内容",
                        value=schedule.get("content", "") if schedule else "",
                        key=f"edit_evening_content_{matter_id}_{i}",
                        placeholder="请输入活动内容",
                    )
                    st.session_state[f"edit_evening_schedules_{matter_id}"][i][
                        "content"
                    ] = content

                with col3:
                    location = st.text_input(
                        "地点",
                        value=schedule.get("location", "") if schedule else "",
                        key=f"edit_evening_location_{matter_id}_{i}",
                        placeholder="请输入地点",
                    )
                    st.session_state[f"edit_evening_schedules_{matter_id}"][i][
                        "location"
                    ] = location

                with col4:
                    planned = st.number_input(
                        "应到",
                        min_value=0,
                        value=schedule.get("planned", 0) if schedule else 0,
                        key=f"edit_evening_planned_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_evening_schedules_{matter_id}"][i][
                        "planned"
                    ] = planned

                with col5:
                    actual = st.number_input(
                        "实到",
                        min_value=0,
                        value=schedule.get("actual", 0) if schedule else 0,
                        key=f"edit_evening_actual_{matter_id}_{i}",
                    )
                    st.session_state[f"edit_evening_schedules_{matter_id}"][i][
                        "actual"
                    ] = actual

                with col6:
                    if planned > 0:
                        rate = f"{(actual / planned * 100):.1f}%"
                    else:
                        rate = "0%"
                    st.text_input(
                        "到课率",
                        value=rate,
                        disabled=True,
                        key=f"edit_evening_rate_{matter_id}_{i}",
                    )

                with col7:
                    # 只有当有多个安排时才显示删除按钮
                    if len(st.session_state[f"edit_evening_schedules_{matter_id}"]) > 1:
                        st.markdown("")
                        delete_key = f"edit_delete_evening_schedule_{matter_id}_{i}_{hash(str(schedule))}"
                        if st.button("🗑️", key=delete_key, help="双击删除此安排"):
                            st.session_state[f"edit_evening_schedules_{matter_id}"].pop(
                                i
                            )

        # 详细记录
        st.subheader("📝 详细记录")

        # 应用中文样式
        ChineseQuillEditor.apply_chinese_styles()

        # 修改为每行一个，不再使用2列布局
        st.write("**动用武器装备情况**")
        weapon_equipment = ChineseQuillEditor.render_editor(
            key=f"edit_weapon_equipment_{matter_id}",
            placeholder="请输入动用武器装备情况...",
            value=matter.weapon_equipment or "",
            apply_styles=True,
        )

        st.write("**训练弹药、油料消耗情况**")
        ammunition_fuel = ChineseQuillEditor.render_editor(
            key=f"edit_ammunition_fuel_{matter_id}",
            placeholder="请输入训练弹药、油料消耗情况...",
            value=matter.ammunition_fuel or "",
            apply_styles=True,
        )

        st.write("**工作（训练）情况讲评**")
        work_evaluation = ChineseQuillEditor.render_editor(
            key=f"edit_work_evaluation_{matter_id}",
            placeholder="请输入工作（训练）情况讲评...",
            value=matter.work_evaluation or "",
            apply_styles=True,
        )

        st.write("**其他事项**")
        other_matters = ChineseQuillEditor.render_editor(
            key=f"edit_other_matters_{matter_id}",
            placeholder="请输入其他事项...",
            value=matter.other_matters or "",
            apply_styles=True,
        )

        # 签字信息
        st.subheader("✍️ 签字信息")
        col1, col2 = st.columns(2)

        with col1:
            duty_officer = st.text_input(
                "值班员（干部）",
                value=matter.duty_officer or "",
                placeholder="请输入值班员或干部姓名",
                key=f"edit_duty_officer_{matter_id}",
            )

        with col2:
            leader_signature = st.text_input(
                "领导签字",
                value=matter.leader_signature or "",
                placeholder="请输入领导姓名",
                key=f"edit_leader_signature_{matter_id}",
            )

        # 操作按钮区域（最后显示）
        st.markdown("---")  # 分隔线
        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "✅ 保存修改",
                type="primary",
                use_container_width=True,
                key=f"edit_submit_btn_{matter_id}",
            ):
                # 清除之前的错误信息
                record_date_error_placeholder.empty()
                unit_error_placeholder.empty()
                event_error_placeholder.empty()

                # 收集验证错误
                validation_errors = {}

                # 验证必填字段
                if not record_date:
                    validation_errors["record_date"] = "请选择记录日期"
                if not unit or not unit.strip():
                    validation_errors["unit"] = "请输入单位名称"
                if not event or not event.strip():
                    validation_errors["event"] = "请输入事件内容"

                if validation_errors:
                    # 显示字段级错误信息
                    for field_name, error_msg in validation_errors.items():
                        if field_name == "record_date":
                            record_date_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "unit":
                            unit_error_placeholder.error(f"❌ {error_msg}")
                        elif field_name == "event":
                            event_error_placeholder.error(f"❌ {error_msg}")

                    # 使用toast显示总体提示
                    error_count = len(validation_errors)
                    st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")
                    return

                try:
                    # 收集表单数据
                    updated_data = {
                        "record_date": record_date,
                        "weekday": weekday,
                        "weather": weather,
                        "unit": unit.strip(),
                        "event": event.strip(),
                        "planned_officers": planned_officers,
                        "planned_militia": planned_militia,
                        "planned_total": planned_total,
                        "actual_officers": actual_officers,
                        "actual_militia": actual_militia,
                        "actual_total": actual_total,
                        "attendance_rate": attendance_rate,
                        "duty_officer": duty_officer,
                        "leader_signature": leader_signature,
                        "weapon_equipment": weapon_equipment,
                        "ammunition_fuel": ammunition_fuel,
                        "work_evaluation": work_evaluation,
                        "other_matters": other_matters,
                    }

                    # 添加新的JSON格式的时间安排数据
                    import json

                    # 序列化时间安排数据
                    morning_schedules = st.session_state.get(
                        f"edit_morning_schedules_{matter_id}", []
                    )
                    afternoon_schedules = st.session_state.get(
                        f"edit_afternoon_schedules_{matter_id}", []
                    )
                    evening_schedules = st.session_state.get(
                        f"edit_evening_schedules_{matter_id}", []
                    )

                    # 过滤掉空的安排
                    def filter_empty_schedules(schedules):
                        return [
                            s
                            for s in schedules
                            if s.get("content")
                            or s.get("location")
                            or s.get("planned", 0) > 0
                            or s.get("actual", 0) > 0
                        ]

                    morning_schedules = filter_empty_schedules(morning_schedules)
                    afternoon_schedules = filter_empty_schedules(afternoon_schedules)
                    evening_schedules = filter_empty_schedules(evening_schedules)

                    updated_data["morning_schedules"] = (
                        json.dumps(morning_schedules, ensure_ascii=False)
                        if morning_schedules
                        else None
                    )
                    updated_data["afternoon_schedules"] = (
                        json.dumps(afternoon_schedules, ensure_ascii=False)
                        if afternoon_schedules
                        else None
                    )
                    updated_data["evening_schedules"] = (
                        json.dumps(evening_schedules, ensure_ascii=False)
                        if evening_schedules
                        else None
                    )

                    # 验证数据
                    is_valid, error_message = self.matter_service.validate_matter_data(
                        updated_data
                    )

                    if not is_valid:
                        st.error(f"❌ {error_message}")
                        return

                    # 更新记录
                    updated_matter = self.matter_service.update_matter(
                        matter_id, updated_data
                    )
                    if updated_matter:
                        st.success("✅ 成功更新要事登记记录")

                        # 清空所有相关的session state
                        keys_to_clear = [
                            k
                            for k in st.session_state.keys()
                            if k.endswith(f"_{matter_id}")
                        ]
                        for key in keys_to_clear:
                            if key in st.session_state:
                                del st.session_state[key]

                        st.rerun()
                    else:
                        st.error("❌ 更新失败：未找到指定记录")

                except Exception as e:
                    st.error(f"❌ 更新失败: {str(e)}")

        with col2:
            if st.button(
                "❌ 取消", use_container_width=True, key=f"edit_cancel_btn_{matter_id}"
            ):
                # 清空所有相关的session state
                keys_to_clear = [
                    k for k in st.session_state.keys() if k.endswith(f"_{matter_id}")
                ]
                for key in keys_to_clear:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()


# 创建页面实例
militia_important_matter_page = MilitiaImportantMatterPage()
