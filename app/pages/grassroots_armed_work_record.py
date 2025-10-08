"""
基层武装工作要事志页面 - 严格参考important_matter_record.py样式
"""

import re
from datetime import datetime
from typing import Dict, List, Optional

import streamlit as st
import pandas as pd
from ..models.grassroots_armed_work_record import GrassrootsArmedWorkRecord
from ..services.grassroots_armed_work_record_service import (
    grassroots_armed_work_record_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk
from ..utils.config import get_config_loader


class GrassrootsArmedWorkRecordPage:
    """基层武装工作要事志页面类"""

    def __init__(self):
        self.record_service = grassroots_armed_work_record_service
        # load centralized config for selectbox options
        self.config = get_config_loader()
        # 页面级组件 key 前缀，防止与其它标签页冲突
        self.key_prefix = "grassroots_armed_work_record"
        # 初始化session state
        if "selected_grassroots_armed_work_records" not in st.session_state:
            st.session_state.selected_grassroots_armed_work_records = []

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
        """渲染基层武装工作要事志页面"""
        # 根据筛选条件生成动态标题
        filters = self._get_current_filters()
        page_title = self._get_title_by_filter(
            year=filters.get("year"),
            month=filters.get("month"),
            week=filters.get("week"),
        )

        st.subheader(f"{page_title}")

        self._render_records_list()

    def _get_title_by_filter(self, year=None, month=None, week=None) -> str:
        """根据筛选条件生成标题"""
        base_title = "基层武装工作要事志"

        if month and week:
            return f"基层武装部{month}月份第{week}周工作统计表"
        elif month:
            return f"基层武装部{month}月份工作统计表"
        elif year:
            return f"{year}年{base_title}"
        else:
            return base_title

    def _get_current_filters(self) -> dict:
        """获取当前筛选条件"""
        filters = {}

        # 从session state获取筛选条件
        if (
            hasattr(st.session_state, "filter_year_grassroots")
            and st.session_state.filter_year_grassroots
            and st.session_state.filter_year_grassroots != "全部"
        ):
            filters["year"] = int(st.session_state.filter_year_grassroots)
        if (
            hasattr(st.session_state, "filter_month_grassroots")
            and st.session_state.filter_month_grassroots
            and st.session_state.filter_month_grassroots != "全部"
        ):
            filters["month"] = int(st.session_state.filter_month_grassroots)
        if (
            hasattr(st.session_state, "filter_week_grassroots")
            and st.session_state.filter_week_grassroots
            and st.session_state.filter_week_grassroots != "全部"
        ):
            filters["week"] = int(st.session_state.filter_week_grassroots)

        # 填报人筛选条件
        if (
            hasattr(st.session_state, "filter_reporter_grassroots")
            and st.session_state.filter_reporter_grassroots
            and st.session_state.filter_reporter_grassroots.strip()
        ):
            filters["reporter"] = st.session_state.filter_reporter_grassroots.strip()

        return filters

    def _render_records_list(self):
        """渲染记录列表"""
        try:
            # 应用筛选器
            filters = self._render_filters()

            # 获取记录
            if filters:
                records = self.record_service.search_records(**filters)
            else:
                records = self.record_service.get_all_records()

            # 统计数量
            filtered_count = len(records)
            all_records = self.record_service.get_all_records()
            total_count = len(all_records)

            # 显示表格
            if filtered_count > 0:
                self._render_pandas_table(records)
                st.markdown("---")
            else:
                st.info("暂无记录")

            # 在表格渲染后再读取选中数量，保证状态为最新
            sel = st.session_state.get("selected_grassroots_armed_work_records", [])
            # 容错：确保 sel 为列表
            if not isinstance(sel, list):
                sel = []
                st.session_state.selected_grassroots_armed_work_records = []
            selected_count = len(sel)

            # 操作按钮和统计
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table"), width="stretch"
                ):
                    self._show_add_record_dialog()

            with col2:
                can_view = selected_count == 1
                if can_view:
                    try:
                        view_record_id = sel[0].id
                    except Exception:
                        # 如果意外不是对象列表，尝试按id列表处理
                        try:
                            view_record_id = int(sel[0])
                        except Exception:
                            view_record_id = None

                    if view_record_id is not None and st.button(
                        "👁️ 查看",
                        key=mk(self.key_prefix, "view_btn_table"),
                        help="查看选中的记录详情",
                        width="stretch"
                    ):
                        self._show_view_record_dialog(view_record_id)
                else:
                    st.button(
                        "👁️ 查看",
                        disabled=True,
                        key=mk(self.key_prefix, "view_btn_table_disabled"),
                        help="请选择一条记录进行查看",
                        width="stretch"
                    )

            with col3:
                can_edit = selected_count == 1
                if can_edit:
                    try:
                        edit_record_id = sel[0].id
                    except Exception:
                        try:
                            edit_record_id = int(sel[0])
                        except Exception:
                            edit_record_id = None

                    if edit_record_id is not None and st.button(
                        "✏️ 编辑",
                        key=mk(self.key_prefix, "edit_btn_table"),
                        help="编辑选中的记录信息",
                        width="stretch"
                    ):
                        self._show_edit_record_dialog(edit_record_id)
                else:
                    st.button(
                        "✏️ 编辑",
                        disabled=True,
                        key=mk(self.key_prefix, "edit_btn_table_disabled"),
                        help="请选择一条记录进行编辑",
                        width="stretch"
                    )

            with col4:
                has_selection = selected_count > 0
                if st.button(
                    "🗑️ 删除",
                    disabled=not has_selection,
                    key=mk(self.key_prefix, "delete_btn_table"),
                    width="stretch"
                ):
                    self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置", key=mk(self.key_prefix, "refresh_btn_table"), width="stretch"):
                    # 清除实际用于筛选的 session_state key
                    for key in [
                        "filter_year_grassroots",
                        "filter_month_grassroots",
                        "filter_week_grassroots",
                        "filter_reporter_grassroots",
                    ]:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.session_state.reset_filters = True
                    st.session_state.selected_grassroots_armed_work_records = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    if total_count != filtered_count:
                        st.metric("筛选", filtered_count, delta=f"共{total_count}")
                    else:
                        st.metric("总共", filtered_count)
                with col6_2:
                    st.metric("已选中", selected_count)

        except Exception as e:
            st.error(f"加载记录列表失败：{str(e)}")

    def _render_filters(self) -> dict:
        """渲染筛选器并返回筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        with st.expander("🔍 筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                current_year = datetime.now().year
                year_options = ["全部"] + [str(year) for year in range(current_year - 5, current_year + 1)]
                year_value = "全部" if reset_filters else st.session_state.get("filter_year_grassroots", "全部")
                year_index = year_options.index(str(year_value)) if str(year_value) in year_options else 0
                st.selectbox(
                    "年份",
                    options=year_options,
                    index=year_index,
                    key="filter_year_grassroots",
                )
            with col2:
                month_options = ["全部"] + [str(i) for i in range(1, 13)]
                month_value = "全部" if reset_filters else st.session_state.get("filter_month_grassroots", "全部")
                month_index = month_options.index(str(month_value)) if str(month_value) in month_options else 0
                st.selectbox(
                    "月份",
                    options=month_options,
                    index=month_index,
                    key="filter_month_grassroots",
                )
            with col3:
                week_options = ["全部"] + [str(i) for i in range(1, 6)]
                week_value = "全部" if reset_filters else st.session_state.get("filter_week_grassroots", "全部")
                week_index = week_options.index(str(week_value)) if str(week_value) in week_options else 0
                st.selectbox(
                    "第几周",
                    options=week_options,
                    index=week_index,
                    key="filter_week_grassroots",
                )
            with col4:
                reporter_value = "" if reset_filters else st.session_state.get("filter_reporter_grassroots", "")
                st.text_input(
                    "填报人",
                    placeholder="输入填报人姓名筛选",
                    key="filter_reporter_grassroots",
                    value=reporter_value,
                )
            # 清空筛选按钮
            filter_keys = [
                "filter_year_grassroots",
                "filter_month_grassroots",
                "filter_week_grassroots",
                "filter_reporter_grassroots",
            ]
            if st.button("🗑️ 清空筛选", key=mk(self.key_prefix, "clear_filters")):
                for k in filter_keys:
                    if k in st.session_state:
                        del st.session_state[k]
                st.session_state.reset_filters = True
                st.rerun()

        return self._get_current_filters()

    def _render_pandas_table(self, records: List[GrassrootsArmedWorkRecord]):
        """使用pandas渲染表格"""
        # 准备表格数据
        df_data = []
        for idx, record in enumerate(records):
            # 计算专武干部信息
            cadre_total = (
                (record.director_quota or 0)
                + (record.vice_director_quota or 0)
                + (record.officer_quota or 0)
            )
            cadre_present = (
                (record.director_current or 0)
                + (record.vice_director_current or 0)
                + (record.officer_current or 0)
            )

            # 计算民兵分队信息
            militia_total = (
                (record.emergency_team_quota or 0)
                + (record.support_team_quota or 0)
                + (record.other_team_quota or 0)
            )
            militia_present = (
                (record.emergency_team_current or 0)
                + (record.support_team_current or 0)
                + (record.other_team_current or 0)
            )

            # 计算在位率
            total_quota = cadre_total + militia_total
            total_present = cadre_present + militia_total
            attendance_rate = (
                (total_present / total_quota * 100) if total_quota > 0 else 0
            )

            df_data.append(
                {
                    "选择": False,
                    "序号": record.serial_number,
                    "年份": record.year,
                    "月份": f"{record.month}月",
                    "第几周": f"第{record.week}周",
                    "填报人": record.reporter or "-",
                    "专武干部": f"{cadre_present}/{cadre_total}",
                    "民兵分队": f"{militia_present}/{militia_total}",
                    "在位率": f"{attendance_rate:.1f}%",
                    "创建时间": (
                        record.created_at.strftime("%Y-%m-%d")
                        if record.created_at
                        else "-"
                    ),
                    "ID": record.id,
                }
            )

        if not df_data:
            st.warning("没有数据可显示")
            return

        # 创建DataFrame
        df = pd.DataFrame(df_data)

        # 使用data_editor显示表格
        editor_key = mk(
            self.key_prefix,
            f"table_{st.session_state.get('table_reset_counter', 0)}",
        )
        edited_df = st.data_editor(
            df,
            width="stretch",
            hide_index=True,
            key=editor_key,
            column_config={
                "选择": st.column_config.CheckboxColumn("选择", help="选择此行进行操作", default=False),
                "ID": None, # 隐藏ID列
            },
            disabled=[
                "序号",
                "年份",
                "月份",
                "第几周",
                "填报人",
                "专武干部",
                "民兵分队",
                "在位率",
                "创建时间",
            ],
        )

        # 更新选中记录
        selected_rows = edited_df[edited_df["选择"]]
        selected_record_ids = selected_rows["ID"].tolist()
        
        # 为了与按钮逻辑保持一致，我们将存储完整的记录对象
        selected_records = [record for record in records if record.id in selected_record_ids]
        st.session_state.selected_grassroots_armed_work_records = selected_records

    @st.dialog("新增记录", width="large")
    def _show_add_record_dialog(self):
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

            with col2:
                month_options = list(range(1, 13))
                month = st.selectbox(
                    "月份 *", options=month_options, index=datetime.now().month - 1
                )

            with col3:
                week_options = list(range(1, 6))
                week = st.selectbox("第几周 *", options=week_options, index=0)

            # 填报人
            reporter = st.text_input("填报人", placeholder="请输入填报人姓名")

            # 专武干部情况
            st.header("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.subheader("**部长**")
                director_quota = st.number_input(
                    "编制人数", min_value=0, value=0, step=1, key="add_director_quota"
                )
                director_current = st.number_input(
                    "现有人数", min_value=0, value=0, step=1, key="add_director_current"
                )
                director_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_director_leave_days",
                )
            with cadre_col2:
                st.subheader("**副部长**")
                vice_director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_vice_director_quota",
                )
                vice_director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_vice_director_current",
                )
                vice_director_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_vice_director_leave_days",
                )
            with cadre_col3:
                st.subheader("**干事**")
                officer_quota = st.number_input(
                    "编制人数", min_value=0, value=0, step=1, key="add_officer_quota"
                )
                officer_current = st.number_input(
                    "现有人数", min_value=0, value=0, step=1, key="add_officer_current"
                )
                officer_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_officer_leave_days",
                )

            # 基干民兵分队情况
            st.header("基干民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.subheader("**应急分队**")
                emergency_team_name = st.text_input(
                    "分队名称",
                    value="应急分队",
                    key="add_emergency_name",
                )
                emergency_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_emergency_quota",
                )
                emergency_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_emergency_current",
                )
                emergency_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_emergency_leave",
                )
                # 计算应急分队在位率
                if emergency_team_quota > 0:
                    emergency_rate = (
                        f"{(emergency_team_current / emergency_team_quota * 100):.1f}%"
                    )
                else:
                    emergency_rate = "0.0%"
                st.metric("在位率", emergency_rate)
            with militia_col2:
                st.subheader("**支援分队**")
                support_team_name = st.text_input(
                    "分队名称",
                    value="支援分队",
                    key="add_support_name",
                )
                support_team_quota = st.number_input(
                    "编制人数", min_value=0, value=0, step=1, key="add_support_quota"
                )
                support_team_current = st.number_input(
                    "在位人数", min_value=0, value=0, step=1, key="add_support_current"
                )
                support_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_support_leave",
                )
                # 计算支援分队在位率
                if support_team_quota > 0:
                    support_rate = (
                        f"{(support_team_current / support_team_quota * 100):.1f}%"
                    )
                else:
                    support_rate = "0.0%"
                st.metric("在位率", support_rate)
            with militia_col3:
                st.subheader("**其他分队**")
                other_team_name = st.text_input(
                    "分队名称",
                    value="其他分队",
                    key="add_other_name",
                )
                other_team_quota = st.number_input(
                    "编制人数", min_value=0, value=0, step=1, key="add_other_quota"
                )
                other_team_current = st.number_input(
                    "在位人数", min_value=0, value=0, step=1, key="add_other_current"
                )
                other_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_other_leave",
                )
                # 计算其他分队在位率
                if other_team_quota > 0:
                    other_rate = f"{(other_team_current / other_team_quota * 100):.1f}%"
                else:
                    other_rate = "0.0%"
                st.metric("在位率", other_rate)

            st.header("民兵工作")

            st.subheader("**民兵组织整顿工作进度**")
            militia_organization_progress = ChineseQuillEditor.render_editor(
                key="add_militia_organization",
                placeholder="请输入民兵组织整顿工作进度...",
                value=None,
            )

            st.subheader("**民兵军事训练情况**")
            militia_training_situation = ChineseQuillEditor.render_editor(
                key="add_militia_training",
                placeholder="请输入民兵军事训练情况...",
                value=None,
            )

            st.header("兵员征集")

            st.subheader("**征兵宣传活动情况**")
            recruitment_publicity = ChineseQuillEditor.render_editor(
                key="add_recruitment_publicity",
                placeholder="请输入征兵宣传活动情况...",
                value=None,
            )

            # 兵役登记
            st.subheader("**兵役登记**")
            recruit_col1, recruit_col2, recruit_col3 = st.columns(3)
            with recruit_col1:
                military_registration_total = st.number_input(
                    "辖区18周岁男性公民",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_military_registration_total",
                )
            with recruit_col2:
                military_registration_registered = st.number_input(
                    "已进行兵役登记",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_military_registration_registered",
                )
            with recruit_col3:
                # 计算登记率
                if military_registration_total > 0:
                    registration_rate = f"{(military_registration_registered / military_registration_total * 100):.1f}%"
                else:
                    registration_rate = "0.0%"
                st.metric("登记率", registration_rate)

            # 征兵任务数及报名情况
            st.subheader("**征兵任务数及报名情况**")
            task_col1, task_col2 = st.columns(2)
            with task_col1:
                st.subheader("**任务情况**")
                recruitment_task_count = st.number_input(
                    "任务数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_task_count",
                )
                recruitment_college_count = st.number_input(
                    "大学生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_college_count",
                )
                recruitment_graduate_count = st.number_input(
                    "毕业生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_graduate_count",
                )
                recruitment_highschool_count = st.number_input(
                    "高中生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_highschool_count",
                )
            with task_col2:
                st.subheader("**报名情况**")
                recruitment_signup_count = st.number_input(
                    "报名数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_signup_count",
                )
                signup_college_count = st.number_input(
                    "大学生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_signup_college_count",
                )
                signup_graduate_count = st.number_input(
                    "毕业生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_signup_graduate_count",
                )
                signup_highschool_count = st.number_input(
                    "高中生数（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_signup_highschool_count",
                )

            # 征兵工作其他情况
            st.subheader("**初审初检情况**")
            precheck_situation = ChineseQuillEditor.render_editor(
                key="add_precheck_situation",
                placeholder="请输入初审初检情况...",
                value=None,
            )

            st.subheader("**走访调查情况**")
            visit_investigation = ChineseQuillEditor.render_editor(
                key="add_visit_investigation",
                placeholder="请输入走访调查情况...",
                value=None,
            )

            st.subheader("**新兵欢送及后续工作**")
            farewell_followup = ChineseQuillEditor.render_editor(
                key="add_farewell_followup",
                placeholder="请输入新兵欢送及后续工作...",
                value=None,
            )

            st.header("战备执勤")
            st.subheader("**战备值班分队**")
            duty_col1, duty_col2, duty_col3 = st.columns(3)
            with duty_col1:
                duty_team_quota = st.number_input(
                    "编制（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_duty_quota",
                )
            with duty_col2:
                duty_team_current = st.number_input(
                    "在位（人）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_duty_current",
                )
            with duty_col3:
                if duty_team_quota > 0:
                    duty_rate = f"{(duty_team_current / duty_team_quota * 100):.1f}%"
                else:
                    duty_rate = "0.0%"
                st.metric("在位率", duty_rate)

            st.subheader("**战备其他情况**")
            duty_other_col1, duty_other_col2, duty_other_col3 = st.columns(3)
            with duty_other_col1:
                # Use centralized config options for boolean-like choices
                is_qualified_add_opts = [""] + list(self.config.get("is_qualified_options") or [])
                duty_plan_revised = st.selectbox(
                    "战备方案是否修订",
                    options=is_qualified_add_opts,
                    index=0,
                    key="add_duty_plan_revised",
                )
                equipment_check_maintained = st.selectbox(
                    "战备器材检查保养",
                    options=is_qualified_add_opts,
                    index=0,
                    key="add_equipment_check_maintained",
                )
            with duty_other_col2:
                duty_education_count = st.number_input(
                    "战备教育（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_duty_education_count",
                )
                equipment_check_rate = st.number_input(
                    "完好率 (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=0.0,
                    step=0.1,
                    key="add_equipment_check_rate",
                )
            with duty_other_col3:
                duty_education_person_count = st.number_input(
                    "战备教育（人数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_duty_education_person_count",
                )

            # 重大事件
            st.subheader("**辖区突发情况**")
            disaster_situation = ChineseQuillEditor.render_editor(
                key="add_disaster_situation",
                placeholder="请输入重大灾害、安全事故、重大疫情情况...",
                value=None,
            )

            st.subheader("**动用民兵情况**")
            militia_deployment = ChineseQuillEditor.render_editor(
                key="add_militia_deployment",
                placeholder="请输入动用民兵情况...",
                value=None,
            )

            # 动员准备
            st.header("动员准备")

            st.subheader("**国防动员潜力调查工作进度**")
            mobilization_survey_progress = ChineseQuillEditor.render_editor(
                key="add_mobilization_survey_progress",
                placeholder="请输入国防动员潜力调查工作进度...",
                value=None,
            )

            st.subheader("**上级下达动员需求落实情况**")
            mobilization_demand_implementation = ChineseQuillEditor.render_editor(
                key="add_mobilization_demand_implementation",
                placeholder="请输入上级下达动员需求落实情况...",
                value=None,
            )

            st.subheader("**动员演练情况**")
            mobilization_drill = ChineseQuillEditor.render_editor(
                key="add_mobilization_drill",
                placeholder="请输入动员演练情况...",
                value=None,
            )

            st.subheader("**退役士兵预备役登记情况**")
            retired_reserve_registration = ChineseQuillEditor.render_editor(
                key="add_retired_reserve_registration",
                placeholder="请输入退役士兵预备役登记情况...",
                value=None,
            )

            st.subheader("**地方与军事专业对口技术人员预备役登记情况**")
            tech_reserve_registration = ChineseQuillEditor.render_editor(
                key="add_tech_reserve_registration",
                placeholder="请输入技术人员预备役登记情况...",
                value=None,
            )

            st.subheader("**军民通用物资装备储备情况**")
            material_reserve = ChineseQuillEditor.render_editor(
                key="add_material_reserve",
                placeholder="请输入军民通用物资装备储备情况...",
                value=None,
            )

            # 学习教育
            st.header("学习教育")
            education_col1, education_col2 = st.columns(2)
            with education_col1:
                security_check_count = st.number_input(
                    "安全保密排查（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_security_check_count",
                )
                meeting_count = st.number_input(
                    "参加县级人武部专武干部例会（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_meeting_count",
                )
                meeting_person_count = st.number_input(
                    "参加县级人武部专武干部例会（人数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_meeting_person_count",
                )
                political_education_count = st.number_input(
                    "基干民兵政治教育（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_political_education_count",
                )
                political_education_person_count = st.number_input(
                    "基干民兵政治教育（人数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_political_education_person_count",
                )
            with education_col2:
                theory_study_count = st.number_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_theory_study_count",
                )
                theory_study_person_count = st.number_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（人数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_theory_study_person_count",
                )
                instructor_teaching_count = st.number_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_instructor_teaching_count",
                )
                instructor_teaching_person_count = st.number_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（人数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_instructor_teaching_person_count",
                )

            # 双拥工作
            st.header("双拥工作")

            st.subheader("**拥军优属情况**")
            military_support = ChineseQuillEditor.render_editor(
                key="add_military_support",
                placeholder="请输入拥军优属情况...",
                value=None,
            )

            st.subheader("**乡村振兴情况**")
            rural_rejuvenation = ChineseQuillEditor.render_editor(
                key="add_rural_rejuvenation",
                placeholder="请输入乡村振兴情况...",
                value=None,
            )

            st.subheader("**涉军维权情况**")
            rights_protection = ChineseQuillEditor.render_editor(
                key="add_rights_protection",
                placeholder="请输入涉军维权情况...",
                value=None,
            )

            # 双拥工作数据
            support_col1, support_col2 = st.columns(2)
            with support_col1:
                honor_medal_count = st.number_input(
                    "挂军属光荣牌（块）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_honor_medal_count",
                )
                defense_education_count = st.number_input(
                    "组织国防教育活动（次数）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_defense_education_count",
                )
            with support_col2:
                commendation_count = st.number_input(
                    "送立功喜报（份）数量",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_commendation_count",
                )

            st.subheader("**其他活动情况**")
            other_activities = ChineseQuillEditor.render_editor(
                key="add_other_activities",
                placeholder="请输入其他活动情况...",
                value=None,
            )

            # 军事设施保护
            st.header("军事设施保护")
            facility_col1, facility_col2 = st.columns(2)
            with facility_col1:
                facility_count = st.number_input(
                    "辖区军事设施数量（处）",
                    min_value=0,
                    value=0,
                    step=1,
                    key="add_facility_count",
                )
            with facility_col2:
                is_qualified_add_opts = [""] + list(self.config.get("is_qualified_options") or [])
                facility_intact = st.selectbox(
                    "军事设施是否完好",
                    options=is_qualified_add_opts,
                    index=1 if (len(is_qualified_add_opts) > 1 and is_qualified_add_opts[1] == "是") else 0,
                    key="add_facility_intact",
                )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])

            with col_submit1:
                if st.button(
                    "✅ 保存",
                    type="primary",
                    key=mk(self.key_prefix, "create_record_btn"),
                    help="点击创建基层武装工作要事志记录",
                    width="stretch",
                ):
                    try:
                        # 验证必填字段
                        if not year or not month or not week:
                            st.error("年份、月份和周数为必填项")
                            return

                        # 检查重复记录
                        existing_records = self.record_service.search_records(
                            year=year, month=month, week=week
                        )
                        if existing_records:
                            st.error(
                                f"❌ {year}年{month}月第{week}周的记录已存在，请选择其他时间"
                            )
                            return

                        # 创建记录数据
                        record_data = {
                            "year": year,
                            "month": month,
                            "week": week,
                            "reporter": reporter if reporter.strip() else None,
                            # 专武干部情况
                            "director_quota": director_quota,
                            "director_current": director_current,
                            "director_leave_days": director_leave_days,
                            "vice_director_quota": vice_director_quota,
                            "vice_director_current": vice_director_current,
                            "vice_director_leave_days": vice_director_leave_days,
                            "officer_quota": officer_quota,
                            "officer_current": officer_current,
                            "officer_leave_days": officer_leave_days,
                            # 基干民兵分队情况
                            "emergency_team_name": (
                                emergency_team_name.strip()
                                if emergency_team_name
                                else None
                            ),
                            "emergency_team_quota": emergency_team_quota,
                            "emergency_team_current": emergency_team_current,
                            "emergency_team_leave": emergency_team_leave,
                            "support_team_name": (
                                support_team_name.strip() if support_team_name else None
                            ),
                            "support_team_quota": support_team_quota,
                            "support_team_current": support_team_current,
                            "support_team_leave": support_team_leave,
                            "other_team_name": (
                                other_team_name.strip() if other_team_name else None
                            ),
                            "other_team_quota": other_team_quota,
                            "other_team_current": other_team_current,
                            "other_team_leave": other_team_leave,
                            "militia_organization_progress": (
                                militia_organization_progress
                                if militia_organization_progress
                                and militia_organization_progress.strip()
                                else None
                            ),
                            "militia_training_situation": (
                                militia_training_situation
                                if militia_training_situation
                                and militia_training_situation.strip()
                                else None
                            ),
                            "recruitment_publicity": (
                                recruitment_publicity
                                if recruitment_publicity
                                and recruitment_publicity.strip()
                                else None
                            ),
                            "military_registration_total": military_registration_total,
                            "military_registration_registered": military_registration_registered,
                            "recruitment_task_count": recruitment_task_count,
                            "recruitment_signup_count": recruitment_signup_count,
                            "recruitment_college_count": recruitment_college_count,
                            "recruitment_graduate_count": recruitment_graduate_count,
                            "recruitment_highschool_count": recruitment_highschool_count,
                            "signup_college_count": signup_college_count,
                            "signup_graduate_count": signup_graduate_count,
                            "signup_highschool_count": signup_highschool_count,
                            "precheck_situation": (
                                precheck_situation
                                if precheck_situation and precheck_situation.strip()
                                else None
                            ),
                            "visit_investigation": (
                                visit_investigation
                                if visit_investigation and visit_investigation.strip()
                                else None
                            ),
                            "farewell_followup": (
                                farewell_followup
                                if farewell_followup and farewell_followup.strip()
                                else None
                            ),
                            # 战备执勤
                            "duty_team_quota": duty_team_quota,
                            "duty_team_current": duty_team_current,
                            "duty_plan_revised": duty_plan_revised == "是",
                            "duty_education_count": duty_education_count,
                            "duty_education_person_count": duty_education_person_count,
                            "equipment_check_maintained": equipment_check_maintained == "是",
                            "equipment_check_rate": equipment_check_rate,
                            "disaster_situation": (
                                disaster_situation
                                if disaster_situation and disaster_situation.strip()
                                else None
                            ),
                            "militia_deployment": (
                                militia_deployment
                                if militia_deployment and militia_deployment.strip()
                                else None
                            ),
                            # 动员准备
                            "mobilization_survey_progress": (
                                mobilization_survey_progress
                                if mobilization_survey_progress
                                and mobilization_survey_progress.strip()
                                else None
                            ),
                            "mobilization_demand_implementation": (
                                mobilization_demand_implementation
                                if mobilization_demand_implementation
                                and mobilization_demand_implementation.strip()
                                else None
                            ),
                            "mobilization_drill": (
                                mobilization_drill
                                if mobilization_drill and mobilization_drill.strip()
                                else None
                            ),
                            "retired_reserve_registration": (
                                retired_reserve_registration
                                if retired_reserve_registration
                                and retired_reserve_registration.strip()
                                else None
                            ),
                            "tech_reserve_registration": (
                                tech_reserve_registration
                                if tech_reserve_registration
                                and tech_reserve_registration.strip()
                                else None
                            ),
                            "material_reserve": (
                                material_reserve
                                if material_reserve and material_reserve.strip()
                                else None
                            ),
                            # 学习教育
                            "security_check_count": security_check_count,
                            "meeting_count": meeting_count,
                            "meeting_person_count": meeting_person_count,
                            "political_education_count": political_education_count,
                            "political_education_person_count": political_education_person_count,
                            "theory_study_count": theory_study_count,
                            "theory_study_person_count": theory_study_person_count,
                            "instructor_teaching_count": instructor_teaching_count,
                            "instructor_teaching_person_count": instructor_teaching_person_count,
                            # 双拥工作
                            "military_support": (
                                military_support
                                if military_support and military_support.strip()
                                else None
                            ),
                            "rural_rejuvenation": (
                                rural_rejuvenation
                                if rural_rejuvenation and rural_rejuvenation.strip()
                                else None
                            ),
                            "rights_protection": (
                                rights_protection
                                if rights_protection and rights_protection.strip()
                                else None
                            ),
                            "honor_medal_count": honor_medal_count,
                            "commendation_count": commendation_count,
                            "defense_education_count": defense_education_count,
                            "other_activities": (
                                other_activities
                                if other_activities and other_activities.strip()
                                else None
                            ),
                            # 军事设施保护
                            "facility_count": facility_count,
                            "facility_intact": facility_intact == "是",
                        }

                        # 创建记录
                        new_record = self.record_service.create_record(record_data)

                        st.success(
                            f"✅ 成功创建记录：{new_record.year}年{new_record.month}月第{new_record.week}周"
                        )
                        st.rerun()

                    except ValueError as e:
                        st.error(f"❌ 创建失败：{str(e)}")
                    except Exception as e:
                        st.error(f"❌ 创建失败：{str(e)}")

            with col_submit2:
                if st.button(
                    "❌ 取消",
                    key=mk(self.key_prefix, "cancel_create_record_btn"),
                    help="点击取消并关闭对话框",
                    width="stretch",
                ):
                    st.rerun()

        except Exception as e:
            st.error(f"显示新增对话框时发生错误: {str(e)}")

    @st.dialog("查看记录", width="large")
    def _show_view_record_dialog(self, record_id: int):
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

            # 填报人
            st.text_input("填报人", value=record.reporter or "", disabled=True)

            # 专武干部情况
            st.header("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.subheader("**部长**")
                st.text_input(
                    "编制人数",
                    value=str(record.director_quota or 0),
                    disabled=True,
                    key="view_director_quota",
                )
                st.text_input(
                    "现有人数",
                    value=str(record.director_current or 0),
                    disabled=True,
                    key="view_director_current",
                )
                st.text_input(
                    "请假天数",
                    value=str(record.director_leave_days or 0),
                    disabled=True,
                    key="view_director_leave_days",
                )
            with cadre_col2:
                st.subheader("**副部长**")
                st.text_input(
                    "编制人数",
                    value=str(record.vice_director_quota or 0),
                    disabled=True,
                    key="view_vice_director_quota",
                )
                st.text_input(
                    "现有人数",
                    value=str(record.vice_director_current or 0),
                    disabled=True,
                    key="view_vice_director_current",
                )
                st.text_input(
                    "请假天数",
                    value=str(record.vice_director_leave_days or 0),
                    disabled=True,
                    key="view_vice_director_leave_days",
                )
            with cadre_col3:
                st.subheader("**干事**")
                st.text_input(
                    "编制人数",
                    value=str(record.officer_quota or 0),
                    disabled=True,
                    key="view_officer_quota",
                )
                st.text_input(
                    "现有人数",
                    value=str(record.officer_current or 0),
                    disabled=True,
                    key="view_officer_current",
                )
                st.text_input(
                    "请假天数",
                    value=str(record.officer_leave_days or 0),
                    disabled=True,
                    key="view_officer_leave_days",
                )

            # 基干民兵分队情况
            st.header("基干民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.subheader("**应急分队**")
                st.text_input(
                    "分队名称",
                    value=record.emergency_team_name or "应急分队",
                    disabled=True,
                    key="view_emergency_name",
                )
                st.text_input(
                    "编制人数",
                    value=str(record.emergency_team_quota or 0),
                    disabled=True,
                    key="view_emergency_quota",
                )
                st.text_input(
                    "在位人数",
                    value=str(record.emergency_team_current or 0),
                    disabled=True,
                    key="view_emergency_current",
                )
                st.text_input(
                    "请假情况",
                    value=str(record.emergency_team_leave or 0),
                    disabled=True,
                    key="view_emergency_leave",
                )
                st.metric("在位率", f"{record.emergency_team_rate:.1f}%")
            with militia_col2:
                st.subheader("**支援分队**")
                st.text_input(
                    "分队名称",
                    value=record.support_team_name or "支援分队",
                    disabled=True,
                    key="view_support_name",
                )
                st.text_input(
                    "编制人数",
                    value=str(record.support_team_quota or 0),
                    disabled=True,
                    key="view_support_quota",
                )
                st.text_input(
                    "在位人数",
                    value=str(record.support_team_current or 0),
                    disabled=True,
                    key="view_support_current",
                )
                st.text_input(
                    "请假情况",
                    value=str(record.support_team_leave or 0),
                    disabled=True,
                    key="view_support_leave",
                )
                st.metric("在位率", f"{record.support_team_rate:.1f}%")
            with militia_col3:
                st.subheader("**其他分队**")
                st.text_input(
                    "分队名称",
                    value=record.other_team_name or "其他分队",
                    disabled=True,
                    key="view_other_name",
                )
                st.text_input(
                    "编制人数",
                    value=str(record.other_team_quota or 0),
                    disabled=True,
                    key="view_other_quota",
                )
                st.text_input(
                    "在位人数",
                    value=str(record.other_team_current or 0),
                    disabled=True,
                    key="view_other_current",
                )
                st.text_input(
                    "请假情况",
                    value=str(record.other_team_leave or 0),
                    disabled=True,
                    key="view_other_leave",
                )
                st.metric("在位率", f"{record.other_team_rate:.1f}%")

            st.header("民兵工作")

            st.subheader("**民兵组织整顿工作进度**")
            if record.militia_organization_progress:
                st.html(record.militia_organization_progress)
            else:
                st.write("无")

            st.subheader("**民兵军事训练情况**")
            if record.militia_training_situation:
                st.html(record.militia_training_situation)
            else:
                st.write("无")

            st.header("兵员征集")

            st.subheader("**征兵宣传活动情况**")
            if record.recruitment_publicity:
                st.html(record.recruitment_publicity)
            else:
                st.write("无")

            # 兵役登记
            st.subheader("**兵役登记**")
            recruit_col1, recruit_col2, recruit_col3 = st.columns(3)
            with recruit_col1:
                st.text_input(
                    "辖区18周岁男性公民",
                    value=f"{record.military_registration_total or 0}人",
                    disabled=True,
                    key="view_military_registration_total",
                )
            with recruit_col2:
                st.text_input(
                    "已进行兵役登记",
                    value=f"{record.military_registration_registered or 0}人",
                    disabled=True,
                    key="view_military_registration_registered",
                )
            with recruit_col3:
                registration_rate = record.military_registration_rate
                st.text_input(
                    "登记率",
                    value=f"{registration_rate:.1f}%",
                    disabled=True,
                    key="view_registration_rate",
                )

            # 征兵任务数及报名情况
            st.subheader("**征兵任务数及报名情况**")
            task_col1, task_col2 = st.columns(2)
            with task_col1:
                st.subheader("**任务情况**")
                st.text_input(
                    "任务数（人）",
                    value=f"{record.recruitment_task_count or 0}人",
                    disabled=True,
                    key="view_task_count",
                )
                st.text_input(
                    "大学生数（人）",
                    value=f"{record.recruitment_college_count or 0}人",
                    disabled=True,
                    key="view_task_college",
                )
                st.text_input(
                    "毕业生数（人）",
                    value=f"{record.recruitment_graduate_count or 0}人",
                    disabled=True,
                    key="view_task_graduate",
                )
                st.text_input(
                    "高中生数（人）",
                    value=f"{record.recruitment_highschool_count or 0}人",
                    disabled=True,
                    key="view_task_highschool",
                )
            with task_col2:
                st.subheader("**报名情况**")
                st.text_input(
                    "报名数（人）",
                    value=f"{record.recruitment_signup_count or 0}人",
                    disabled=True,
                    key="view_signup_count",
                )
                st.text_input(
                    "大学生数（人）",
                    value=f"{record.signup_college_count or 0}人" if hasattr(record, "signup_college_count") else "",
                    disabled=True,
                    key="view_signup_college",
                )
                st.text_input(
                    "毕业生数（人）",
                    value=f"{record.signup_graduate_count or 0}人" if hasattr(record, "signup_graduate_count") else "",
                    disabled=True,
                    key="view_signup_graduate",
                )
                st.text_input(
                    "高中生数（人）",
                    value=f"{record.signup_highschool_count or 0}人" if hasattr(record, "signup_highschool_count") else "",
                    disabled=True,
                    key="view_signup_highschool",
                )

            # 征兵其他情况
            st.subheader("**初审初检情况**")
            if record.precheck_situation:
                st.html(record.precheck_situation)
            else:
                st.write("无")

            st.subheader("**走访调查情况**")
            if record.visit_investigation:
                st.html(record.visit_investigation)
            else:
                st.write("无")

            st.subheader("**新兵欢送及后续工作**")
            if record.farewell_followup:
                st.html(record.farewell_followup)
            else:
                st.write("无")

            st.subheader("**战备值班分队**")
            duty_col1, duty_col2, duty_col3 = st.columns(3)
            with duty_col1:
                st.text_input(
                    "编制（人）",
                    value=f"{record.duty_team_quota or 0}",
                    disabled=True,
                    key="view_duty_quota",
                )
            with duty_col2:
                st.text_input(
                    "在位（人）",
                    value=f"{record.duty_team_current or 0}",
                    disabled=True,
                    key="view_duty_current",
                )
            with duty_col3:
                duty_rate = getattr(record, "duty_team_rate", 0.0)
                st.metric("在位率", f"{duty_rate:.1f}%")

            st.subheader("**战备其他情况**")
            duty_other_col1, duty_other_col2, duty_other_col3 = st.columns(3)
            with duty_other_col1:
                st.text_input(
                    "战备方案是否修订",
                    value="是" if getattr(record, "duty_plan_revised", False) else "否",
                    disabled=True,
                    key="view_plan_revised",
                )
                st.text_input(
                    "战备器材检查保养",
                    value="是" if getattr(record, "equipment_check_maintained", False) else "否",
                    disabled=True,
                    key="view_equipment_check_maintained",
                )
            with duty_other_col2:
                st.text_input(
                    "战备教育（次数）",
                    value=f"{getattr(record, 'duty_education_count', 0)}",
                    disabled=True,
                    key="view_duty_education_count",
                )
                st.text_input(
                    "完好率 (%)",
                    value=f"{getattr(record, 'equipment_check_rate', 0.0):.1f}%",
                    disabled=True,
                    key="view_equipment_check_rate",
                )
            with duty_other_col3:
                st.text_input(
                    "战备教育（人数）",
                    value=f"{getattr(record, 'duty_education_person_count', 0)}",
                    disabled=True,
                    key="view_duty_education_person_count",
                )

            # 重大情况
            st.subheader("**辖区突发情况**")
            if record.disaster_situation:
                st.html(record.disaster_situation)
            else:
                st.write("无")

            st.subheader("**动用民兵情况**")
            if record.militia_deployment:
                st.html(record.militia_deployment)
            else:
                st.write("无")

            # 动员准备
            st.header("动员准备")

            st.subheader("**国防动员潜力调查工作进度**")
            if record.mobilization_survey_progress:
                st.html(record.mobilization_survey_progress)
            else:
                st.write("无")

            st.subheader("**上级下达动员需求落实情况**")
            if record.mobilization_demand_implementation:
                st.html(record.mobilization_demand_implementation)
            else:
                st.write("无")

            st.subheader("**动员演练情况**")
            if record.mobilization_drill:
                st.html(record.mobilization_drill)
            else:
                st.write("无")

            st.subheader("**退役士兵预备役登记情况**")
            if record.retired_reserve_registration:
                st.html(record.retired_reserve_registration)
            else:
                st.write("无")

            st.subheader("**地方与军事专业对口技术人员预备役登记情况**")
            if record.tech_reserve_registration:
                st.html(record.tech_reserve_registration)
            else:
                st.write("无")

            st.subheader("**军民通用物资装备储备情况**")
            if record.material_reserve:
                st.html(record.material_reserve)
            else:
                st.write("无")

            # 学习教育
            st.header("学习教育")

            edu_col1, edu_col2 = st.columns(2)
            with edu_col1:
                st.text_input(
                    "安全保密排查（次数）",
                    value=f"{record.security_check_count or 0}",
                    disabled=True,
                    key="view_security_check_count",
                )
                st.text_input(
                    "参加县级人武部专武干部例会（次数）",
                    value=f"{record.meeting_count or 0}",
                    disabled=True,
                    key="view_meeting_count",
                )
                st.text_input(
                    "参加县级人武部专武干部例会（人数）",
                    value=f"{record.meeting_person_count or 0}",
                    disabled=True,
                    key="view_meeting_person_count",
                )
                st.text_input(
                    "基干民兵政治教育（次数）",
                    value=f"{record.political_education_count or 0}",
                    disabled=True,
                    key="view_political_education_count",
                )
                st.text_input(
                    "基干民兵政治教育（人数）",
                    value=f"{record.political_education_person_count or 0}",
                    disabled=True,
                    key="view_political_education_person_count",
                )
            with edu_col2:
                st.text_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（次数）",
                    value=f"{record.theory_study_count or 0}",
                    disabled=True,
                    key="view_theory_study_count",
                )
                st.text_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（人数）",
                    value=f"{record.theory_study_person_count or 0}",
                    disabled=True,
                    key="view_theory_study_person_count",
                )
                st.text_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（次数）",
                    value=f"{record.instructor_teaching_count or 0}",
                    disabled=True,
                    key="view_instructor_teaching_count",
                )
                st.text_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（人数）",
                    value=f"{record.instructor_teaching_person_count or 0}",
                    disabled=True,
                    key="view_instructor_teaching_person_count",
                )

            # 双拥工作
            st.header("双拥工作")

            st.subheader("**拥军优属情况**")
            if record.military_support:
                st.html(record.military_support)
            else:
                st.write("无")

            st.subheader("**乡村振兴情况**")
            if record.rural_rejuvenation:
                st.html(record.rural_rejuvenation)
            else:
                st.write("无")

            st.subheader("**涉军维权情况**")
            if record.rights_protection:
                st.html(record.rights_protection)
            else:
                st.write("无")

            # 双拥工作数据
            support_col1, support_col2 = st.columns(2)
            with support_col1:
                st.text_input(
                    "挂军属光荣牌（块）",
                    value=f"{record.honor_medal_count or 0}块",
                    disabled=True,
                    key="view_honor_medal",
                )
                st.text_input(
                    "组织国防教育活动（次数）",
                    value=f"{record.defense_education_count or 0}次",
                    disabled=True,
                    key="view_defense_education",
                )
            with support_col2:
                st.text_input(
                    "送立功喜报（份）",
                    value=f"{record.commendation_count or 0}份",
                    disabled=True,
                    key="view_commendation",
                )

            st.subheader("**其他活动情况**")
            if record.other_activities:
                st.html(record.other_activities)
            else:
                st.write("无")

            # 军事设施保护
            st.header("军事设施保护")

            facility_col1, facility_col2 = st.columns(2)
            with facility_col1:
                st.text_input(
                    "辖区军事设施数量（处）",
                    value=f"{record.facility_count or 0}处",
                    disabled=True,
                    key="view_facility_count",
                )
            with facility_col2:
                st.text_input(
                    "军事设施是否完好",
                    value="完好" if record.facility_intact else "不完好",
                    disabled=True,
                    key="view_facility_intact",
                )

            # 系统信息
            st.subheader("系统信息")
            col1, col2 = st.columns(2)
            with col1:
                st.text_input(
                    "创建时间",
                    value=(
                        record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if record.created_at
                        else ""
                    ),
                    disabled=True,
                )
            with col2:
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
    def _show_edit_record_dialog(self, record_id: int):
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
                year = st.selectbox(
                    "年份 *",
                    options=year_options,
                    index=year_index,
                    key=f"edit_year_{record_id}",
                )

            with col2:
                month_options = list(range(1, 13))
                month_index = month_options.index(record.month) if record.month else 0
                month = st.selectbox(
                    "月份 *",
                    options=month_options,
                    index=month_index,
                    key=f"edit_month_{record_id}",
                )

            with col3:
                week_options = list(range(1, 6))
                week_index = week_options.index(record.week) if record.week else 0
                week = st.selectbox(
                    "第几周 *",
                    options=week_options,
                    index=week_index,
                    key=f"edit_week_{record_id}",
                )

            # 填报人
            reporter = st.text_input(
                "填报人",
                value=record.reporter or "",
                placeholder="请输入填报人姓名",
                key=f"edit_reporter_{record_id}",
            )

            # 专武干部情况
            st.header("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.subheader("**部长**")
                director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.director_quota or 0,
                    step=1,
                    key=f"edit_director_quota_{record_id}",
                )
                director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.director_current or 0,
                    step=1,
                    key=f"edit_director_current_{record_id}",
                )
                director_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=record.director_leave_days or 0,
                    step=1,
                    key=f"edit_director_leave_days_{record_id}",
                )
            with cadre_col2:
                st.subheader("**副部长**")
                vice_director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.vice_director_quota or 0,
                    step=1,
                    key=f"edit_vice_director_quota_{record_id}",
                )
                vice_director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.vice_director_current or 0,
                    step=1,
                    key=f"edit_vice_director_current_{record_id}",
                )
                vice_director_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=record.vice_director_leave_days or 0,
                    step=1,
                    key=f"edit_vice_director_leave_days_{record_id}",
                )
            with cadre_col3:
                st.subheader("**干事**")
                officer_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.officer_quota or 0,
                    step=1,
                    key=f"edit_officer_quota_{record_id}",
                )
                officer_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.officer_current or 0,
                    step=1,
                    key=f"edit_officer_current_{record_id}",
                )
                officer_leave_days = st.number_input(
                    "请假天数",
                    min_value=0,
                    value=record.officer_leave_days or 0,
                    step=1,
                    key=f"edit_officer_leave_days_{record_id}",
                )

            # 基干民兵分队情况
            st.header("基干民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.subheader("**应急分队**")
                # 应急分队字段定义（新增/编辑弹窗）
                emergency_team_name = st.text_input(
                    "分队名称",
                    value=record.emergency_team_name if 'record' in locals() else "应急分队",
                    key=f"edit_emergency_name_{record_id}" if 'record_id' in locals() else "add_emergency_name",
                )
                emergency_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.emergency_team_quota if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_emergency_quota_{record_id}" if 'record_id' in locals() else "add_emergency_quota",
                )
                emergency_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.emergency_team_current if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_emergency_current_{record_id}" if 'record_id' in locals() else "add_emergency_current",
                )
                emergency_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=record.emergency_team_leave if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_emergency_leave_{record_id}" if 'record_id' in locals() else "add_emergency_leave",
                )
                # 计算应急分队在位率
                emergency_rate = f"{(emergency_team_current / emergency_team_quota * 100):.1f}%" if emergency_team_quota > 0 else "0.0%"
                st.metric("在位率", emergency_rate)
            with militia_col2:
                st.subheader("**支援分队**")
                support_team_name = st.text_input(
                    "分队名称",
                    value=record.support_team_name if 'record' in locals() else "支援分队",
                    key=f"edit_support_name_{record_id}" if 'record_id' in locals() else "add_support_name",
                )
                support_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.support_team_quota if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_support_quota_{record_id}" if 'record_id' in locals() else "add_support_quota",
                )
                support_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.support_team_current if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_support_current_{record_id}" if 'record_id' in locals() else "add_support_current",
                )
                support_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=record.support_team_leave if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_support_leave_{record_id}" if 'record_id' in locals() else "add_support_leave",
                )
                # 计算支援分队在位率
                support_rate = f"{(support_team_current / support_team_quota * 100):.1f}%" if support_team_quota > 0 else "0.0%"
                st.metric("在位率", support_rate)
            with militia_col3:
                st.subheader("**其他分队**")
                other_team_name = st.text_input(
                    "分队名称",
                    value=record.other_team_name if 'record' in locals() else "其他分队",
                    key=f"edit_other_name_{record_id}" if 'record_id' in locals() else "add_other_name",
                )
                other_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.other_team_quota if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_other_quota_{record_id}" if 'record_id' in locals() else "add_other_quota",
                )
                other_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.other_team_current if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_other_current_{record_id}" if 'record_id' in locals() else "add_other_current",
                )
                other_team_leave = st.number_input(
                    "请假情况",
                    min_value=0,
                    value=record.other_team_leave if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_other_leave_{record_id}" if 'record_id' in locals() else "add_other_leave",
                )
                # 计算其他分队在位率
                other_rate = f"{(other_team_current / other_team_quota * 100):.1f}%" if other_team_quota > 0 else "0.0%"
                st.metric("在位率", other_rate)

            st.header("民兵工作")

            st.subheader("**民兵组织整顿工作进度**")
            militia_organization_progress = ChineseQuillEditor.render_editor(
                key=f"edit_militia_organization_{record_id}",
                placeholder="请输入民兵组织整顿工作进度...",
                value=record.militia_organization_progress or "",
            )

            st.subheader("**民兵军事训练情况**")
            militia_training_situation = ChineseQuillEditor.render_editor(
                key=f"edit_militia_training_{record_id}",
                placeholder="请输入民兵军事训练情况...",
                value=record.militia_training_situation or "",
            )

            st.header("兵员征集")

            st.subheader("**征兵宣传活动情况**")
            recruitment_publicity = ChineseQuillEditor.render_editor(
                key=f"edit_recruitment_publicity_{record_id}",
                placeholder="请输入征兵宣传活动情况...",
                value=record.recruitment_publicity or "",
            )

            # 兵役登记
            st.subheader("**兵役登记**")
            recruit_col1, recruit_col2, recruit_col3 = st.columns(3)
            with recruit_col1:
                military_registration_total = st.number_input(
                    "辖区18周岁男性公民",
                    min_value=0,
                    value=record.military_registration_total or 0,
                    step=1,
                    key=f"edit_military_registration_total_{record_id}",
                )
            with recruit_col2:
                military_registration_registered = st.number_input(
                    "已进行兵役登记",
                    min_value=0,
                    value=record.military_registration_registered or 0,
                    step=1,
                    key=f"edit_military_registration_registered_{record_id}",
                )
            with recruit_col3:
                # 计算登记率
                registration_rate = f"{(military_registration_registered / military_registration_total * 100):.1f}%" if military_registration_total > 0 else "0.0%"
                st.metric("登记率", registration_rate)

            # 征兵任务数及报名情况
            st.subheader("**征兵任务数及报名情况**")
            task_col1, task_col2 = st.columns(2)
            with task_col1:
                st.subheader("**任务情况**")
                recruitment_task_count = st.number_input(
                    "任务数（人）",
                    min_value=0,
                    value=record.recruitment_task_count if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_task_count_{record_id}" if 'record_id' in locals() else "add_task_count",
                )
                recruitment_college_count = st.number_input(
                    "大学生数（人）",
                    min_value=0,
                    value=record.recruitment_college_count if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_college_count_{record_id}" if 'record_id' in locals() else "add_college_count",
                )
                recruitment_graduate_count = st.number_input(
                    "毕业生数（人）",
                    min_value=0,
                    value=record.recruitment_graduate_count if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_graduate_count_{record_id}" if 'record_id' in locals() else "add_graduate_count",
                )
                recruitment_highschool_count = st.number_input(
                    "高中生数（人）",
                    min_value=0,
                    value=record.recruitment_highschool_count if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_highschool_count_{record_id}" if 'record_id' in locals() else "add_highschool_count",
                )
            with task_col2:
                st.subheader("**报名情况**")
                recruitment_signup_count = st.number_input(
                    "报名数（人）",
                    min_value=0,
                    value=record.recruitment_signup_count if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_signup_count_{record_id}" if 'record_id' in locals() else "add_signup_count",
                )
                signup_college_count = st.number_input(
                    "大学生数（人）",
                    min_value=0,
                    value=getattr(record, "signup_college_count", 0) if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_signup_college_count_{record_id}" if 'record_id' in locals() else "add_signup_college_count",
                )
                signup_graduate_count = st.number_input(
                    "毕业生数（人）",
                    min_value=0,
                    value=getattr(record, "signup_graduate_count", 0) if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_signup_graduate_count_{record_id}" if 'record_id' in locals() else "add_signup_graduate_count",
                )
                signup_highschool_count = st.number_input(
                    "高中生数（人）",
                    min_value=0,
                    value=getattr(record, "signup_highschool_count", 0) if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_signup_highschool_count_{record_id}" if 'record_id' in locals() else "add_signup_highschool_count",
                )

            # 征兵工作其他情况
            st.subheader("**初审初检情况**")
            precheck_situation = ChineseQuillEditor.render_editor(
                key=f"edit_precheck_situation_{record_id}",
                placeholder="请输入初审初检情况...",
                value=record.precheck_situation or "",
            )

            st.subheader("**走访调查情况**")
            visit_investigation = ChineseQuillEditor.render_editor(
                key=f"edit_visit_investigation_{record_id}",
                placeholder="请输入走访调查情况...",
                value=record.visit_investigation or "",
            )

            st.subheader("**新兵欢送及后续工作**")
            farewell_followup = ChineseQuillEditor.render_editor(
                key=f"edit_farewell_followup_{record_id}",
                placeholder="请输入新兵欢送及后续工作...",
                value=record.farewell_followup or "",
            )

            st.header("战备执勤")
            st.subheader("**战备值班分队**")
            duty_col1, duty_col2, duty_col3 = st.columns(3)
            with duty_col1:
                duty_team_quota = st.number_input(
                    "编制（人）",
                    min_value=0,
                    value=record.duty_team_quota or 0,
                    step=1,
                    key=f"edit_duty_quota_{record_id}",
                )
            with duty_col2:
                duty_team_current = st.number_input(
                    "在位（人）",
                    min_value=0,
                    value=record.duty_team_current or 0,
                    step=1,
                    key=f"edit_duty_current_{record_id}",
                )
            with duty_col3:
                if duty_team_quota > 0:
                    duty_rate = f"{(duty_team_current / duty_team_quota * 100):.1f}%"
                else:
                    duty_rate = "0.0%"
                st.metric("在位率", duty_rate)
            
            st.subheader("**战备其他情况**")
            duty_other_col1, duty_other_col2, duty_other_col3 = st.columns(3)
            with duty_other_col1:
                is_qualified_opts = [""] + list(self.config.get("is_qualified_options") or [])
                duty_plan_index = 1 if getattr(record, "duty_plan_revised", False) else 0
                equipment_check_index = 1 if getattr(record, "equipment_check_maintained", False) else 0
                duty_plan_revised = st.selectbox(
                    "战备方案是否修订",
                    options=is_qualified_opts,
                    index=duty_plan_index,
                    key=f"edit_duty_plan_revised_{record_id}",
                )
                equipment_check_maintained = st.selectbox(
                    "战备器材检查保养",
                    options=is_qualified_opts,
                    index=equipment_check_index,
                    key=f"edit_equipment_check_maintained_{record_id}",
                )
            with duty_other_col2:
                duty_education_count = st.number_input(
                    "战备教育（次数）",
                    min_value=0,
                    value=getattr(record, "duty_education_count", 0) if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_duty_education_count_{record_id}" if 'record_id' in locals() else "add_duty_education_count",
                )
                equipment_check_rate = st.number_input(
                    "完好率 (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=record.equipment_check_rate if 'record' in locals() else 0.0,
                    step=0.1,
                    key=f"edit_equipment_check_rate_{record_id}" if 'record_id' in locals() else "add_equipment_check_rate",
                )
            with duty_other_col3:
                duty_education_person_count = st.number_input(
                    "战备教育（人数）",
                    min_value=0,
                    value=getattr(record, "duty_education_person_count", 0) if 'record' in locals() else 0,
                    step=1,
                    key=f"edit_duty_education_person_count_{record_id}" if 'record_id' in locals() else "add_duty_education_person_count",
                )

            # 重大事件
            st.subheader("**辖区突发情况**")
            disaster_situation = ChineseQuillEditor.render_editor(
                key=f"edit_disaster_situation_{record_id}",
                placeholder="请输入重大灾害、安全事故、重大疫情情况...",
                value=record.disaster_situation or "",
            )

            st.subheader("**动用民兵情况**")
            militia_deployment = ChineseQuillEditor.render_editor(
                key=f"edit_militia_deployment_{record_id}",
                placeholder="请输入动用民兵情况...",
                value=record.militia_deployment or "",
            )

            # 动员准备
            st.header("动员准备")

            st.subheader("**国防动员潜力调查工作进度**")
            mobilization_survey_progress = ChineseQuillEditor.render_editor(
                key=f"edit_mobilization_survey_progress_{record_id}",
                placeholder="请输入国防动员潜力调查工作进度...",
                value=record.mobilization_survey_progress or "",
            )

            st.subheader("**上级下达动员需求落实情况**")
            mobilization_demand_implementation = ChineseQuillEditor.render_editor(
                key=f"edit_mobilization_demand_implementation_{record_id}",
                placeholder="请输入上级下达动员需求落实情况...",
                value=record.mobilization_demand_implementation or "",
            )

            st.subheader("**动员演练情况**")
            mobilization_drill = ChineseQuillEditor.render_editor(
                key=f"edit_mobilization_drill_{record_id}",
                placeholder="请输入动员演练情况...",
                value=record.mobilization_drill or "",
            )

            st.subheader("**退役士兵预备役登记情况**")
            retired_reserve_registration = ChineseQuillEditor.render_editor(
                key=f"edit_retired_reserve_registration_{record_id}",
                placeholder="请输入退役士兵预备役登记情况...",
                value=record.retired_reserve_registration or "",
            )

            st.subheader("**地方与军事专业对口技术人员预备役登记情况**")
            tech_reserve_registration = ChineseQuillEditor.render_editor(
                key=f"edit_tech_reserve_registration_{record_id}",
                placeholder="请输入技术人员预备役登记情况...",
                value=record.tech_reserve_registration or "",
            )

            st.subheader("**军民通用物资装备储备情况**")
            material_reserve = ChineseQuillEditor.render_editor(
                key=f"edit_material_reserve_{record_id}",
                placeholder="请输入军民通用物资装备储备情况...",
                value=record.material_reserve or "",
            )

            # 学习教育
            st.header("学习教育")
            education_col1, education_col2 = st.columns(2)
            with education_col1:
                security_check_count = st.number_input(
                    "安全保密排查（次数）",
                    min_value=0,
                    value=record.security_check_count or 0,
                    step=1,
                    key=f"edit_security_check_count_{record_id}",
                )
                meeting_count = st.number_input(
                    "参加县级人武部专武干部例会（次数）",
                    min_value=0,
                    value=record.meeting_count or 0,
                    step=1,
                    key=f"edit_meeting_count_{record_id}",
                )
                meeting_person_count = st.number_input(
                    "参加县级人武部专武干部例会（人数）",
                    min_value=0,
                    value=record.meeting_person_count or 0,
                    step=1,
                    key=f"edit_meeting_person_count_{record_id}",
                )
                political_education_count = st.number_input(
                    "基干民兵政治教育（次数）",
                    min_value=0,
                    value=record.political_education_count or 0,
                    step=1,
                    key=f"edit_political_education_count_{record_id}",
                )
                political_education_person_count = st.number_input(
                    "基干民兵政治教育（人数）",
                    min_value=0,
                    value=record.political_education_person_count or 0,
                    step=1,
                    key=f"edit_political_education_person_count_{record_id}",
                )
            with education_col2:
                theory_study_count = st.number_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（次数）",
                    min_value=0,
                    value=record.theory_study_count or 0,
                    step=1,
                    key=f"edit_theory_study_count_{record_id}",
                )
                theory_study_person_count = st.number_input(
                    "专武干部参加本级及上级组织的集中理论学习情况（人数）",
                    min_value=0,
                    value=record.theory_study_person_count or 0,
                    step=1,
                    key=f"edit_theory_study_person_count_{record_id}",
                )
                instructor_teaching_count = st.number_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（次数）",
                    min_value=0,
                    value=record.instructor_teaching_count or 0,
                    step=1,
                    key=f"edit_instructor_teaching_count_{record_id}",
                )
                instructor_teaching_person_count = st.number_input(
                    "基层武装部政治教导员为民兵上政治教育课情况（人数）",
                    min_value=0,
                    value=record.instructor_teaching_person_count or 0,
                    step=1,
                    key=f"edit_instructor_teaching_person_count_{record_id}",
                )

            # 双拥工作
            st.header("双拥工作")

            st.subheader("**拥军优属情况**")
            military_support = ChineseQuillEditor.render_editor(
                key=f"edit_military_support_{record_id}",
                placeholder="请输入拥军优属情况...",
                value=record.military_support or "",
            )

            st.subheader("**乡村振兴情况**")
            rural_rejuvenation = ChineseQuillEditor.render_editor(
                key=f"edit_rural_rejuvenation_{record_id}",
                placeholder="请输入乡村振兴情况...",
                value=record.rural_rejuvenation or "",
            )

            st.subheader("**涉军维权情况**")
            rights_protection = ChineseQuillEditor.render_editor(
                key=f"edit_rights_protection_{record_id}",
                placeholder="请输入涉军维权情况...",
                value=record.rights_protection or "",
            )

            # 双拥工作数据
            support_col1, support_col2 = st.columns(2)
            with support_col1:
                honor_medal_count = st.number_input(
                    "挂军属光荣牌（块）",
                    min_value=0,
                    value=record.honor_medal_count or 0,
                    step=1,
                    key=f"edit_honor_medal_count_{record_id}",
                )
                defense_education_count = st.number_input(
                    "组织国防教育活动（次数）",
                    min_value=0,
                    value=record.defense_education_count or 0,
                    step=1,
                    key=f"edit_defense_education_count_{record_id}",
                )
            with support_col2:
                commendation_count = st.number_input(
                    "送立功喜报（份）数量",
                    min_value=0,
                    value=record.commendation_count or 0,
                    step=1,
                    key=f"edit_commendation_count_{record_id}",
                )

            st.subheader("**其他活动情况**")
            other_activities = ChineseQuillEditor.render_editor(
                key=f"edit_other_activities_{record_id}",
                placeholder="请输入其他活动情况...",
                value=record.other_activities or "",
            )

            # 军事设施保护
            st.header("军事设施保护")
            facility_col1, facility_col2 = st.columns(2)
            with facility_col1:
                facility_count = st.number_input(
                    "辖区军事设施数量（处）",
                    min_value=0,
                    value=getattr(record, "facility_count", 0),
                    step=1,
                    key=f"edit_facility_count_{record_id}",
                )
            with facility_col2:
                facility_intact = st.selectbox(
                    "军事设施是否完好",
                    options=is_qualified_opts,
                    index=1 if getattr(record, "facility_intact", False) else 0,
                    key=f"edit_facility_intact_{record_id}",
                )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])

            with col_submit1:
                if st.button(
                    "✅ 保存",
                    type="primary",
                    key=mk(self.key_prefix, f"edit_save_{record_id}"),
                    width="stretch",
                ):
                    try:
                        # 验证必填字段
                        if not year or not month or not week:
                            st.error("年份、月份和周数为必填项")
                            return

                        # 检查重复记录（排除当前记录）
                        existing_records = self.record_service.search_records(
                            year=year, month=month, week=week
                        )
                        if existing_records and any(
                            r.id != record_id for r in existing_records
                        ):
                            st.error(
                                f"❌ {year}年{month}月第{week}周的记录已存在，请选择其他时间"
                            )
                            return

                        # 更新记录数据
                        update_data = {
                            "year": year,
                            "month": month,
                            "week": week,
                            "reporter": reporter if reporter.strip() else None,
                            # 专武干部情况
                            "director_quota": director_quota,
                            "director_current": director_current,
                            "director_leave_days": director_leave_days,
                            "vice_director_quota": vice_director_quota,
                            "vice_director_current": vice_director_current,
                            "vice_director_leave_days": vice_director_leave_days,
                            "officer_quota": officer_quota,
                            "officer_current": officer_current,
                            "officer_leave_days": officer_leave_days,
                            # 基干民兵分队情况
                            "emergency_team_name": (
                                emergency_team_name.strip()
                                if emergency_team_name
                                else None
                            ),
                            "emergency_team_quota": emergency_team_quota,
                            "emergency_team_current": emergency_team_current,
                            "emergency_team_leave": emergency_team_leave,
                            "support_team_name": (
                                support_team_name.strip() if support_team_name else None
                            ),
                            "support_team_quota": support_team_quota,
                            "support_team_current": support_team_current,
                            "support_team_leave": support_team_leave,
                            "other_team_name": (
                                other_team_name.strip() if other_team_name else None
                            ),
                            "other_team_quota": other_team_quota,
                            "other_team_current": other_team_current,
                            "other_team_leave": other_team_leave,
                            "militia_organization_progress": (
                                militia_organization_progress
                                if militia_organization_progress
                                and militia_organization_progress.strip()
                                else None
                            ),
                            "militia_training_situation": (
                                militia_training_situation
                                if militia_training_situation
                                and militia_training_situation.strip()
                                else None
                            ),
                            "recruitment_publicity": (
                                recruitment_publicity
                                if recruitment_publicity
                                and recruitment_publicity.strip()
                                else None
                            ),
                            "military_registration_total": military_registration_total,
                            "military_registration_registered": military_registration_registered,
                            "recruitment_task_count": recruitment_task_count,
                            "recruitment_signup_count": recruitment_signup_count,
                            "recruitment_college_count": recruitment_college_count,
                            "recruitment_graduate_count": recruitment_graduate_count,
                            "recruitment_highschool_count": recruitment_highschool_count,
                            "signup_college_count": signup_college_count,
                            "signup_graduate_count": signup_graduate_count,
                            "signup_highschool_count": signup_highschool_count,
                            "precheck_situation": (
                                precheck_situation
                                if precheck_situation and precheck_situation.strip()
                                else None
                            ),
                            "visit_investigation": (
                                visit_investigation
                                if visit_investigation and visit_investigation.strip()
                                else None
                            ),
                            "farewell_followup": (
                                farewell_followup
                                if farewell_followup and farewell_followup.strip()
                                else None
                            ),
                            "duty_team_quota": duty_team_quota,
                            "duty_team_current": duty_team_current,
                            "duty_plan_revised": duty_plan_revised == "是",
                            "duty_education_count": duty_education_count,
                            "duty_education_person_count": duty_education_person_count,
                            "equipment_check_maintained": equipment_check_maintained == "是",
                            "equipment_check_rate": equipment_check_rate,
                            "disaster_situation": (
                                disaster_situation
                                if disaster_situation and disaster_situation.strip()
                                else None
                            ),
                            "militia_deployment": (
                                militia_deployment
                                if militia_deployment and militia_deployment.strip()
                                else None
                            ),
                            # 动员准备
                            "mobilization_survey_progress": (
                                mobilization_survey_progress
                                if mobilization_survey_progress
                                and mobilization_survey_progress.strip()
                                else None
                            ),
                            "mobilization_demand_implementation": (
                                mobilization_demand_implementation
                                if mobilization_demand_implementation
                                and mobilization_demand_implementation.strip()
                                else None
                            ),
                            "mobilization_drill": (
                                mobilization_drill
                                if mobilization_drill and mobilization_drill.strip()
                                else None
                            ),
                            "retired_reserve_registration": (
                                retired_reserve_registration
                                if retired_reserve_registration
                                and retired_reserve_registration.strip()
                                else None
                            ),
                            "tech_reserve_registration": (
                                tech_reserve_registration
                                if tech_reserve_registration
                                and tech_reserve_registration.strip()
                                else None
                            ),
                            "material_reserve": (
                                material_reserve
                                if material_reserve and material_reserve.strip()
                                else None
                            ),
                            # 学习教育
                            "security_check_count": security_check_count,
                            "meeting_count": meeting_count,
                            "meeting_person_count": meeting_person_count,
                            "political_education_count": political_education_count,
                            "political_education_person_count": political_education_person_count,
                            "theory_study_count": theory_study_count,
                            "theory_study_person_count": theory_study_person_count,
                            "instructor_teaching_count": instructor_teaching_count,
                            "instructor_teaching_person_count": instructor_teaching_person_count,
                            # 双拥工作
                            "military_support": (
                                military_support
                                if military_support and military_support.strip()
                                else None
                            ),
                            "rural_rejuvenation": (
                                rural_rejuvenation
                                if rural_rejuvenation and rural_rejuvenation.strip()
                                else None
                            ),
                            "rights_protection": (
                                rights_protection
                                if rights_protection and rights_protection.strip()
                                else None
                            ),
                            "honor_medal_count": honor_medal_count,
                            "commendation_count": commendation_count,
                            "defense_education_count": defense_education_count,
                            "other_activities": (
                                other_activities
                                if other_activities and other_activities.strip()
                                else None
                            ),
                            # 军事设施保护
                            "facility_count": facility_count,
                            "facility_intact": facility_intact == "是",
                        }

                        # 更新记录
                        updated_record = self.record_service.update_record(
                            record_id, update_data
                        )

                        if updated_record:
                            st.success(
                                f"✅ 成功更新记录：{updated_record.year}年{updated_record.month}月第{updated_record.week}周"
                            )
                            st.rerun()
                        else:
                            st.error("❌ 更新记录失败")

                    except ValueError as e:
                        st.error(f"❌ 更新失败：{str(e)}")
                    except Exception as e:
                        st.error(f"❌ 更新失败：{str(e)}")

            with col_submit2:
                if st.button(
                    "❌ 取消",
                    key=mk(self.key_prefix, f"edit_cancel_{record_id}"),
                    width="stretch",
                ):
                    st.rerun()

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    @st.dialog("删除确认", width="medium")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        selected_records = st.session_state.selected_grassroots_armed_work_records

        st.warning(f"确定要删除选中的 **{len(selected_records)}** 条记录吗？此操作不可撤销。")

        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "✅ 确认",
                type="primary",
                key=mk(self.key_prefix, "delete_confirm_btn"),
                help="点击确认删除选中的记录",
                width="stretch",
            ):
                try:
                    success_count = 0
                    for record in selected_records:
                        if self.record_service.delete_record(record.id):
                            success_count += 1

                    if success_count == len(selected_records):
                        st.success(f"✅ 成功删除 {success_count} 条记录")
                        st.session_state.selected_grassroots_armed_work_records = []
                        st.rerun()
                    else:
                        st.warning(
                            f"⚠️ 删除了 {success_count}/{len(selected_records)} 条记录"
                        )
                        st.rerun()

                except Exception as e:
                    st.error(f"❌ 删除失败：{str(e)}")

        with col2:
            if st.button("❌ 取消", key=mk(self.key_prefix, "delete_cancel_btn"), width="stretch"):
                st.rerun()


# 为了兼容旧的调用方式，保留原函数名
def show_grassroots_armed_work_record_page():
    """显示基层武装工作要事志页面"""
    page = GrassrootsArmedWorkRecordPage()
    page.render()
