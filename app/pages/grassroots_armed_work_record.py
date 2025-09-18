"""
基层武装工作要事志页面 - 严格参考important_matter_record.py样式
"""

import re
from datetime import datetime
from typing import Dict, List, Optional

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.grassroots_armed_work_record import GrassrootsArmedWorkRecord
from ..services.grassroots_armed_work_record_service import (
    grassroots_armed_work_record_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor


class GrassrootsArmedWorkRecordPage:
    """基层武装工作要事志页面类"""

    def __init__(self):
        self.record_service = grassroots_armed_work_record_service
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

        st.header(f"📋 {page_title}")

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

            # 显示记录统计
            total_count = len(records)

            # 显示表格
            if total_count > 0:
                self._render_pandas_table(records)
            else:
                st.info("暂无记录")

            # 操作按钮
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 2, 1])

            with col1:
                if st.button("➕ 新增", type="primary"):
                    self._show_add_record_dialog()

            # 获取选中记录数量
            selected_count = len(
                st.session_state.selected_grassroots_armed_work_records
            )

            with col2:
                if st.button("👁️ 查看", disabled=selected_count != 1):
                    if selected_count == 1:
                        record_id = (
                            st.session_state.selected_grassroots_armed_work_records[
                                0
                            ].id
                        )
                        self._show_view_record_dialog(record_id)

            with col3:
                if st.button("✏️ 编辑", disabled=selected_count != 1):
                    if selected_count == 1:
                        record_id = (
                            st.session_state.selected_grassroots_armed_work_records[
                                0
                            ].id
                        )
                        self._show_edit_record_dialog(record_id)

            with col4:
                if st.button("🗑️ 删除", disabled=selected_count == 0):
                    if selected_count > 0:
                        self._show_delete_confirmation()

            with col6:
                # 显示总数量
                st.metric("总数量", total_count)

        except Exception as e:
            st.error(f"加载记录列表失败：{str(e)}")

    def _render_filters(self) -> dict:
        """渲染筛选器并返回筛选条件"""
        with st.expander("🔍 筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                # 年份筛选
                current_year = datetime.now().year
                year_options = ["全部"] + [
                    str(year) for year in range(current_year - 5, current_year + 1)
                ]
                st.selectbox(
                    "年份", options=year_options, index=0, key="filter_year_grassroots"
                )

            with col2:
                # 月份筛选
                month_options = ["全部"] + [str(i) for i in range(1, 13)]
                st.selectbox(
                    "月份",
                    options=month_options,
                    index=0,
                    key="filter_month_grassroots",
                )

            with col3:
                # 周筛选
                week_options = ["全部"] + [str(i) for i in range(1, 6)]
                st.selectbox(
                    "第几周",
                    options=week_options,
                    index=0,
                    key="filter_week_grassroots",
                )

            with col4:
                # 填报人筛选
                st.text_input(
                    "填报人",
                    placeholder="输入填报人姓名筛选",
                    key="filter_reporter_grassroots",
                )

            with col5:
                # 重置按钮
                if st.button("🔄 重置筛选"):
                    # 清除所有筛选条件
                    for key in [
                        "filter_year_grassroots",
                        "filter_month_grassroots",
                        "filter_week_grassroots",
                        "filter_reporter_grassroots",
                    ]:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()

        return self._get_current_filters()

    def _render_pandas_table(self, records: List[GrassrootsArmedWorkRecord]):
        """使用pandas渲染表格"""
        if not PANDAS_AVAILABLE:
            st.error("❌ pandas库未安装，无法显示表格")
            return

        # 准备表格数据
        table_data = []
        for record in records:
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
            total_present = cadre_present + militia_present
            attendance_rate = (
                (total_present / total_quota * 100) if total_quota > 0 else 0
            )

            table_data.append(
                {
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
                }
            )

        if not table_data:
            st.warning("没有数据可显示")
            return

        # 创建DataFrame
        df = pd.DataFrame(table_data)

        # 使用dataframe显示表格，启用选择功能
        event = st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="multi-row",
            key=f"grassroots_table",
        )

        # 更新选中记录
        previous_selected = getattr(
            st.session_state, "selected_grassroots_armed_work_records", []
        )
        previous_count = len(previous_selected)

        if event.selection.rows:
            selected_indices = event.selection.rows
            st.session_state.selected_grassroots_armed_work_records = [
                records[i] for i in selected_indices
            ]
        else:
            st.session_state.selected_grassroots_armed_work_records = []

        # 检查选中状态是否发生变化并显示toast
        current_selected = st.session_state.selected_grassroots_armed_work_records
        current_count = len(current_selected)

        if current_count != previous_count:
            if current_count == 0:
                st.toast("已取消所有选择", icon="ℹ️")
            elif current_count == 1:
                record = current_selected[0]
                toast_msg = (
                    f"已选中1条记录: {record.year}年{record.month}月第{record.week}周"
                )
                if record.reporter:
                    toast_msg += f" ({record.reporter})"
                st.toast(toast_msg, icon="✅")
            else:
                # 显示选中的记录摘要
                years = set(r.year for r in current_selected)
                if len(years) == 1:
                    year = list(years)[0]
                    st.toast(f"已选中{current_count}条记录: {year}年记录", icon="✅")
                else:
                    st.toast(f"已选中{current_count}条记录", icon="✅")

    @st.dialog("新增基层武装工作要事志记录", width="large")
    def _show_add_record_dialog(self):
        """显示新增记录对话框"""
        try:
            # 基本信息
            st.subheader("基本信息")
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
            st.subheader("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.markdown("**部长**")
                director_quota = st.number_input(
                    "编制人数", min_value=0, value=1, step=1, key="add_director_quota"
                )
                director_current = st.number_input(
                    "现有人数", min_value=0, value=1, step=1, key="add_director_current"
                )
            with cadre_col2:
                st.markdown("**副部长**")
                vice_director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=1,
                    step=1,
                    key="add_vice_director_quota",
                )
                vice_director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=1,
                    step=1,
                    key="add_vice_director_current",
                )
            with cadre_col3:
                st.markdown("**干事**")
                officer_quota = st.number_input(
                    "编制人数", min_value=0, value=2, step=1, key="add_officer_quota"
                )
                officer_current = st.number_input(
                    "现有人数", min_value=0, value=2, step=1, key="add_officer_current"
                )

            # 民兵分队情况
            st.subheader("民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.markdown("**应急分队**")
                emergency_team_quota = st.number_input(
                    "编制人数", min_value=0, value=12, step=1, key="add_emergency_quota"
                )
                emergency_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=12,
                    step=1,
                    key="add_emergency_current",
                )
            with militia_col2:
                st.markdown("**支援分队**")
                support_team_quota = st.number_input(
                    "编制人数", min_value=0, value=12, step=1, key="add_support_quota"
                )
                support_team_current = st.number_input(
                    "在位人数", min_value=0, value=12, step=1, key="add_support_current"
                )
            with militia_col3:
                st.markdown("**其他分队**")
                other_team_quota = st.number_input(
                    "编制人数", min_value=0, value=8, step=1, key="add_other_quota"
                )
                other_team_current = st.number_input(
                    "在位人数", min_value=0, value=8, step=1, key="add_other_current"
                )

            # 民兵工作情况
            st.subheader("民兵工作情况")

            st.markdown("**民兵组织整顿工作进度**")
            militia_organization_progress = ChineseQuillEditor.render_editor(
                key="add_militia_organization",
                placeholder="请输入民兵组织整顿工作进度...",
                value=None,
            )

            st.markdown("**民兵军事训练情况**")
            militia_training_situation = ChineseQuillEditor.render_editor(
                key="add_militia_training",
                placeholder="请输入民兵军事训练情况...",
                value=None,
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])

            with col_submit1:
                if st.button("✅ 创建记录", type="primary", use_container_width=True):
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
                            "vice_director_quota": vice_director_quota,
                            "vice_director_current": vice_director_current,
                            "officer_quota": officer_quota,
                            "officer_current": officer_current,
                            # 民兵分队情况
                            "emergency_team_quota": emergency_team_quota,
                            "emergency_team_current": emergency_team_current,
                            "support_team_quota": support_team_quota,
                            "support_team_current": support_team_current,
                            "other_team_quota": other_team_quota,
                            "other_team_current": other_team_current,
                            # 民兵工作情况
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
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"显示新增对话框时发生错误: {str(e)}")

    @st.dialog("查看基层武装工作要事志记录", width="large")
    def _show_view_record_dialog(self, record_id: int):
        """显示查看记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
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
            st.subheader("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.markdown("**部长**")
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
            with cadre_col2:
                st.markdown("**副部长**")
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
            with cadre_col3:
                st.markdown("**干事**")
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

            # 民兵分队情况
            st.subheader("民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.markdown("**应急分队**")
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
            with militia_col2:
                st.markdown("**支援分队**")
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
            with militia_col3:
                st.markdown("**其他分队**")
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

            # 民兵工作情况
            st.subheader("民兵工作情况")

            st.markdown("**民兵组织整顿工作进度**")
            if record.militia_organization_progress:
                st.html(record.militia_organization_progress)
            else:
                st.write("无")

            st.markdown("**民兵军事训练情况**")
            if record.militia_training_situation:
                st.html(record.militia_training_situation)
            else:
                st.write("无")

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

        except Exception as e:
            st.error(f"显示记录详情时发生错误: {str(e)}")

    @st.dialog("编辑基层武装工作要事志记录", width="large")
    def _show_edit_record_dialog(self, record_id: int):
        """显示编辑记录对话框"""
        try:
            record = self.record_service.get_record_by_id(record_id)
            if not record:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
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

            with col2:
                month_options = list(range(1, 13))
                month_index = month_options.index(record.month) if record.month else 0
                month = st.selectbox("月份 *", options=month_options, index=month_index)

            with col3:
                week_options = list(range(1, 6))
                week_index = week_options.index(record.week) if record.week else 0
                week = st.selectbox("第几周 *", options=week_options, index=week_index)

            # 填报人
            reporter = st.text_input(
                "填报人", value=record.reporter or "", placeholder="请输入填报人姓名"
            )

            # 专武干部情况
            st.subheader("专武干部情况")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                st.markdown("**部长**")
                director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.director_quota or 0,
                    step=1,
                    key="edit_director_quota",
                )
                director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.director_current or 0,
                    step=1,
                    key="edit_director_current",
                )
            with cadre_col2:
                st.markdown("**副部长**")
                vice_director_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.vice_director_quota or 0,
                    step=1,
                    key="edit_vice_director_quota",
                )
                vice_director_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.vice_director_current or 0,
                    step=1,
                    key="edit_vice_director_current",
                )
            with cadre_col3:
                st.markdown("**干事**")
                officer_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.officer_quota or 0,
                    step=1,
                    key="edit_officer_quota",
                )
                officer_current = st.number_input(
                    "现有人数",
                    min_value=0,
                    value=record.officer_current or 0,
                    step=1,
                    key="edit_officer_current",
                )

            # 民兵分队情况
            st.subheader("民兵分队情况")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                st.markdown("**应急分队**")
                emergency_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.emergency_team_quota or 0,
                    step=1,
                    key="edit_emergency_quota",
                )
                emergency_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.emergency_team_current or 0,
                    step=1,
                    key="edit_emergency_current",
                )
            with militia_col2:
                st.markdown("**支援分队**")
                support_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.support_team_quota or 0,
                    step=1,
                    key="edit_support_quota",
                )
                support_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.support_team_current or 0,
                    step=1,
                    key="edit_support_current",
                )
            with militia_col3:
                st.markdown("**其他分队**")
                other_team_quota = st.number_input(
                    "编制人数",
                    min_value=0,
                    value=record.other_team_quota or 0,
                    step=1,
                    key="edit_other_quota",
                )
                other_team_current = st.number_input(
                    "在位人数",
                    min_value=0,
                    value=record.other_team_current or 0,
                    step=1,
                    key="edit_other_current",
                )

            # 民兵工作情况
            st.subheader("民兵工作情况")

            st.markdown("**民兵组织整顿工作进度**")
            militia_organization_progress = ChineseQuillEditor.render_editor(
                key="edit_militia_organization",
                placeholder="请输入民兵组织整顿工作进度...",
                value=record.militia_organization_progress or "",
            )

            st.markdown("**民兵军事训练情况**")
            militia_training_situation = ChineseQuillEditor.render_editor(
                key="edit_militia_training",
                placeholder="请输入民兵军事训练情况...",
                value=record.militia_training_situation or "",
            )

            # 提交按钮
            col_submit1, col_submit2 = st.columns([1, 1])

            with col_submit1:
                if st.button("✅ 保存修改", type="primary", use_container_width=True):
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
                            "vice_director_quota": vice_director_quota,
                            "vice_director_current": vice_director_current,
                            "officer_quota": officer_quota,
                            "officer_current": officer_current,
                            # 民兵分队情况
                            "emergency_team_quota": emergency_team_quota,
                            "emergency_team_current": emergency_team_current,
                            "support_team_quota": support_team_quota,
                            "support_team_current": support_team_current,
                            "other_team_quota": other_team_quota,
                            "other_team_current": other_team_current,
                            # 民兵工作情况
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
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"显示编辑对话框时发生错误: {str(e)}")

    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        selected_records = st.session_state.selected_grassroots_armed_work_records

        if len(selected_records) == 1:
            record = selected_records[0]
            st.warning(
                f"⚠️ 确认删除 {record.year}年{record.month}月第{record.week}周 的记录吗？"
            )
        else:
            st.warning(
                f"⚠️ 确认删除选中的 {len(selected_records)} 条记录吗？此操作不可恢复！"
            )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 确认删除", type="primary"):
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
            if st.button("❌ 取消"):
                st.rerun()


# 为了兼容旧的调用方式，保留原函数名
def show_grassroots_armed_work_record_page():
    """显示基层武装工作要事志页面"""
    page = GrassrootsArmedWorkRecordPage()
    page.render()
