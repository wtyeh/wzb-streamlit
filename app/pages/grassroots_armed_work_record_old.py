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
        page_title = self.record_service.get_title_by_filter(
            year=filters.get("year"),
            month=filters.get("month"),
            week=filters.get("week"),
        )

        st.subheader(f"{page_title}")

        self._render_records_list()

    def _get_current_filters(self) -> dict:
        """获取当前筛选条件"""
        filters = {}

        # 从session state获取筛选条件
        if (
            hasattr(st.session_state, "filter_year_grassroots")
            and st.session_state.filter_year_grassroots
        ):
            filters["year"] = st.session_state.filter_year_grassroots
        if (
            hasattr(st.session_state, "filter_month_grassroots")
            and st.session_state.filter_month_grassroots
        ):
            filters["month"] = st.session_state.filter_month_grassroots
        if (
            hasattr(st.session_state, "filter_week_grassroots")
            and st.session_state.filter_week_grassroots
        ):
            filters["week"] = st.session_state.filter_week_grassroots

        # 填报人筛选条件
        if (
            hasattr(st.session_state, "filter_reporter_grassroots")
            and st.session_state.filter_reporter_grassroots
            and st.session_state.filter_reporter_grassroots.strip()
        ):
            filters["reporter"] = st.session_state.filter_reporter_grassroots.strip()

        return filters

    def _render_records_list(self):
        """渲染记录列表页面"""
        try:
            # 获取所有记录
            records = self.record_service.get_all_records()

            if not records:
                st.info('暂无基层武装工作要事志数据，请点击"新增"按钮添加数据')
                if st.button("➕ 新增记录", type="primary"):
                    self._show_add_record_dialog()
                return

            # 清空选择状态（如果表格重置）
            if st.session_state.get("grassroots_table_reset_counter", 0) > 0:
                st.session_state.selected_grassroots_armed_work_records = []

            # 筛选功能
            filters = self._render_filters()
            if filters:
                filtered_records = self.record_service.search_records(**filters)
            else:
                filtered_records = records

            if not filtered_records:
                st.warning("没有找到符合条件的记录")
                return

            # 获取表格重置计数器
            reset_counter = st.session_state.get("grassroots_table_reset_counter", 0)

            # 先渲染表格，确保选择状态更新
            self._render_pandas_table(filtered_records, reset_counter)

            st.markdown("---")

            # 操作按钮区域（在表格渲染之后，确保选择状态已更新）
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button("➕ 新增", type="primary"):
                    self._show_add_record_dialog()

            # 检查是否有选中项（在表格渲染之后）
            selected_count = len(
                st.session_state.selected_grassroots_armed_work_records
            )

            with col2:
                if st.button("👁️ 查看", disabled=selected_count != 1):
                    if selected_count == 1:
                        self._show_view_record_dialog(
                            st.session_state.selected_grassroots_armed_work_records[
                                0
                            ].id
                        )

            with col3:
                if st.button("✏️ 编辑", disabled=selected_count != 1):
                    if selected_count == 1:
                        self._show_edit_record_dialog(
                            st.session_state.selected_grassroots_armed_work_records[
                                0
                            ].id
                        )

            with col4:
                if st.button("🗑️ 删除", disabled=selected_count == 0):
                    if selected_count > 0:
                        if selected_count == 1:
                            self._show_single_delete_confirmation(
                                st.session_state.selected_grassroots_armed_work_records[
                                    0
                                ]
                            )
                        else:
                            self._show_delete_confirmation()

            with col5:
                if st.button("🔄 重置"):
                    st.session_state.selected_grassroots_armed_work_records = []
                    st.session_state.grassroots_table_reset_counter = (
                        st.session_state.get("grassroots_table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                col6_1, col6_2 = st.columns([1, 1])
                with col6_1:
                    st.metric("总数量", len(filtered_records))
                with col6_2:
                    st.metric("已选", selected_count)

        except Exception as e:
            st.error(f"❌ 加载记录列表失败：{str(e)}")

    def _render_filters(self):
        """渲染筛选器"""
        with st.expander("🔍 筛选条件", expanded=False):
            col1, col2, col3 = st.columns(3)

            with col1:
                # 年份筛选
                current_year = datetime.now().year
                year_options = [None] + list(range(current_year, current_year - 30, -1))
                year_filter = st.selectbox(
                    "年份",
                    options=year_options,
                    format_func=lambda x: "请选择年份" if x is None else str(x),
                    key="filter_year_grassroots",
                )

            with col2:
                # 月份筛选
                month_options = [None] + list(range(1, 13))
                month_filter = st.selectbox(
                    "月份",
                    options=month_options,
                    format_func=lambda x: "请选择月份" if x is None else f"{x}月",
                    key="filter_month_grassroots",
                )

            with col3:
                # 周数筛选
                week_options = [None] + list(range(1, 6))
                week_filter = st.selectbox(
                    "第几周",
                    options=week_options,
                    format_func=lambda x: "请选择周数" if x is None else f"第{x}周",
                    key="filter_week_grassroots",
                )

            # 第二行筛选 - 填报人筛选
            col4, col5, col6 = st.columns(3)

            with col4:
                reporter_filter = st.text_input(
                    "填报人",
                    key="filter_reporter_grassroots",
                    placeholder="输入填报人姓名进行搜索",
                )

            # 清空按钮
            if st.button("清空筛选", key="clear_grassroots_filters"):
                # 清除所有筛选相关的session state，并设置为None确保页面显示也清空
                filter_keys = [
                    "filter_year_grassroots",
                    "filter_month_grassroots",
                    "filter_week_grassroots",
                    "filter_reporter_grassroots",
                ]
                for key in filter_keys:
                    # 删除旧值
                    if key in st.session_state:
                        del st.session_state[key]
                    # 显式设置为None或空字符串，确保页面显示清空
                    if key in [
                        "filter_year_grassroots",
                        "filter_month_grassroots",
                        "filter_week_grassroots",
                    ]:
                        st.session_state[key] = None
                    else:
                        st.session_state[key] = ""

                # 增加计数器确保清空
                st.session_state.grassroots_filter_reset_counter = (
                    st.session_state.get("grassroots_filter_reset_counter", 0) + 1
                )
                st.rerun()

            # 返回当前的筛选条件
            return self._get_current_filters()

    def _render_pandas_table(
        self, records: List[GrassrootsArmedWorkRecord], reset_counter: int
    ):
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

            # 获取主要工作内容（使用民兵组织整顿工作进度）
            work_content = self._clean_html_for_display(
                record.militia_organization_progress or "", max_length=50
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
                    "主要工作": work_content,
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
            key=f"grassroots_dataframe_{reset_counter}",
        )

        # 更新选择状态
        if event.selection and "rows" in event.selection:
            selected_indices = event.selection["rows"]
            st.session_state.selected_grassroots_armed_work_records = [
                records[i] for i in selected_indices if i < len(records)
            ]
        else:
            # 如果没有选择，清空选择状态
            if "selected_grassroots_armed_work_records" not in st.session_state:
                st.session_state.selected_grassroots_armed_work_records = []

        # 显示选择状态
        selected_count = len(st.session_state.selected_grassroots_armed_work_records)
        if selected_count > 0:
            st.info(f"已选择 {selected_count} 条记录")

    def _show_add_record_dialog(self):
        """显示新增记录对话框"""
        # 设置状态标记
        if "show_add_grassroots_dialog" not in st.session_state:
            st.session_state.show_add_grassroots_dialog = True

        if st.session_state.get("show_add_grassroots_dialog", False):
            with st.form("add_grassroots_record_form", clear_on_submit=True):
                st.subheader("➕ 新增基层武装工作要事志记录")

                col1, col2, col3 = st.columns(3)

                with col1:
                    year = st.number_input(
                        "年份 *",
                        min_value=1900,
                        max_value=2100,
                        value=datetime.now().year,
                        step=1,
                    )

                with col2:
                    month = st.number_input(
                        "月份 *",
                        min_value=1,
                        max_value=12,
                        value=datetime.now().month,
                        step=1,
                    )

                with col3:
                    week = st.number_input(
                        "周数 *", min_value=1, max_value=5, value=1, step=1
                    )

                # 填报人
                reporter = st.text_input("填报人", placeholder="请输入填报人姓名")

                # 专武干部情况
                st.write("**专武干部情况**")
                cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
                with cadre_col1:
                    director_quota = st.number_input(
                        "部长编制", min_value=0, value=1, step=1
                    )
                    director_current = st.number_input(
                        "部长现有", min_value=0, value=1, step=1
                    )
                with cadre_col2:
                    vice_director_quota = st.number_input(
                        "副部长编制", min_value=0, value=1, step=1
                    )
                    vice_director_current = st.number_input(
                        "副部长现有", min_value=0, value=1, step=1
                    )
                with cadre_col3:
                    officer_quota = st.number_input(
                        "干事编制", min_value=0, value=2, step=1
                    )
                    officer_current = st.number_input(
                        "干事现有", min_value=0, value=2, step=1
                    )

                # 民兵分队情况
                st.write("**民兵分队情况**")
                militia_col1, militia_col2, militia_col3 = st.columns(3)
                with militia_col1:
                    emergency_team_quota = st.number_input(
                        "应急分队编制", min_value=0, value=12, step=1
                    )
                    emergency_team_current = st.number_input(
                        "应急分队在位", min_value=0, value=12, step=1
                    )
                with militia_col2:
                    support_team_quota = st.number_input(
                        "支援分队编制", min_value=0, value=12, step=1
                    )
                    support_team_current = st.number_input(
                        "支援分队在位", min_value=0, value=12, step=1
                    )
                with militia_col3:
                    other_team_quota = st.number_input(
                        "其他分队编制", min_value=0, value=8, step=1
                    )
                    other_team_current = st.number_input(
                        "其他分队在位", min_value=0, value=8, step=1
                    )

                # 民兵工作情况
                st.write("**民兵工作情况**")
                militia_organization_progress = ChineseQuillEditor(
                    key="add_militia_organization",
                    height=150,
                    placeholder="请输入民兵组织整顿工作进度...",
                )

                militia_training_situation = ChineseQuillEditor(
                    key="add_militia_training",
                    height=150,
                    placeholder="请输入民兵军事训练情况...",
                )

                # 提交按钮
                col1, col2 = st.columns(2)

                with col1:
                    submitted = st.form_submit_button(
                        "✅ 创建记录", use_container_width=True
                    )

                with col2:
                    if st.form_submit_button("❌ 取消", use_container_width=True):
                        st.session_state.show_add_grassroots_dialog = False
                        st.rerun()

                if submitted:
                    try:
                        # 验证数据
                        is_valid, error_msg = self.record_service.validate_record_data(
                            {"year": year, "month": month, "week": week}
                        )

                        if not is_valid:
                            st.error(f"❌ 数据验证失败：{error_msg}")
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
                                if militia_organization_progress.strip()
                                else None
                            ),
                            "militia_training_situation": (
                                militia_training_situation
                                if militia_training_situation.strip()
                                else None
                            ),
                        }

                        # 创建记录
                        new_record = self.record_service.create_record(record_data)

                        st.success(
                            f"✅ 成功创建记录：{new_record.year}年{new_record.month}月第{new_record.week}周"
                        )
                        st.session_state.show_add_grassroots_dialog = False
                        st.rerun()

                    except ValueError as e:
                        st.error(f"❌ 创建失败：{str(e)}")
                    except Exception as e:
                        st.error(f"❌ 创建失败：{str(e)}")

    def _show_view_record_dialog(self, record_id: int):
        """显示查看记录对话框"""
        record = self.record_service.get_record_by_id(record_id)
        if not record:
            st.error("❌ 记录不存在")
            return

        with st.expander(
            f"👁️ 查看记录 - {record.year}年{record.month}月第{record.week}周",
            expanded=True,
        ):
            col1, col2 = st.columns(2)

            with col1:
                st.write("**基本信息**")
                st.write(f"序号：{record.serial_number}")
                st.write(f"时间：{record.year}年{record.month}月第{record.week}周")
                st.write(f"填报人：{record.reporter or '-'}")

                # 计算在位率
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
                total_quota = cadre_total + militia_total
                total_present = cadre_present + militia_present
                attendance_rate = (
                    (total_present / total_quota * 100) if total_quota > 0 else 0
                )
                st.write(f"在位率：{attendance_rate:.1f}%")

            with col2:
                st.write("**时间信息**")
                st.write(
                    f"创建时间：{record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else '-'}"
                )
                st.write(
                    f"更新时间：{record.updated_at.strftime('%Y-%m-%d %H:%M:%S') if record.updated_at else '-'}"
                )

            # 专武干部情况
            st.write("**专武干部情况**")
            st.write(
                f"部长：{record.director_current or 0}/{record.director_quota or 0}"
            )
            st.write(
                f"副部长：{record.vice_director_current or 0}/{record.vice_director_quota or 0}"
            )
            st.write(f"干事：{record.officer_current or 0}/{record.officer_quota or 0}")

            # 民兵分队情况
            st.write("**民兵分队情况**")
            st.write(
                f"应急分队：{record.emergency_team_current or 0}/{record.emergency_team_quota or 0}"
            )
            st.write(
                f"支援分队：{record.support_team_current or 0}/{record.support_team_quota or 0}"
            )
            st.write(
                f"其他分队：{record.other_team_current or 0}/{record.other_team_quota or 0}"
            )

            # 主要工作情况
            if record.militia_organization_progress:
                st.write("**民兵组织整顿工作**")
                st.markdown(
                    record.militia_organization_progress, unsafe_allow_html=True
                )

            if record.militia_training_situation:
                st.write("**民兵军事训练情况**")
                st.markdown(record.militia_training_situation, unsafe_allow_html=True)

    def _show_edit_record_dialog(self, record_id: int):
        """显示编辑记录对话框"""
        record = self.record_service.get_record_by_id(record_id)
        if not record:
            st.error("❌ 记录不存在")
            return

        with st.form("edit_grassroots_record_form"):
            st.subheader(
                f"✏️ 编辑记录 - {record.year}年{record.month}月第{record.week}周"
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                year = st.number_input(
                    "年份 *", min_value=1900, max_value=2100, value=record.year, step=1
                )

            with col2:
                month = st.number_input(
                    "月份 *", min_value=1, max_value=12, value=record.month, step=1
                )

            with col3:
                week = st.number_input(
                    "周数 *", min_value=1, max_value=5, value=record.week, step=1
                )

            # 填报人
            reporter = st.text_input("填报人", value=record.reporter or "")

            # 专武干部情况
            st.write("**专武干部情况**")
            cadre_col1, cadre_col2, cadre_col3 = st.columns(3)
            with cadre_col1:
                director_quota = st.number_input(
                    "部长编制", min_value=0, value=record.director_quota or 0, step=1
                )
                director_current = st.number_input(
                    "部长现有", min_value=0, value=record.director_current or 0, step=1
                )
            with cadre_col2:
                vice_director_quota = st.number_input(
                    "副部长编制",
                    min_value=0,
                    value=record.vice_director_quota or 0,
                    step=1,
                )
                vice_director_current = st.number_input(
                    "副部长现有",
                    min_value=0,
                    value=record.vice_director_current or 0,
                    step=1,
                )
            with cadre_col3:
                officer_quota = st.number_input(
                    "干事编制", min_value=0, value=record.officer_quota or 0, step=1
                )
                officer_current = st.number_input(
                    "干事现有", min_value=0, value=record.officer_current or 0, step=1
                )

            # 民兵分队情况
            st.write("**民兵分队情况**")
            militia_col1, militia_col2, militia_col3 = st.columns(3)
            with militia_col1:
                emergency_team_quota = st.number_input(
                    "应急分队编制",
                    min_value=0,
                    value=record.emergency_team_quota or 0,
                    step=1,
                )
                emergency_team_current = st.number_input(
                    "应急分队在位",
                    min_value=0,
                    value=record.emergency_team_current or 0,
                    step=1,
                )
            with militia_col2:
                support_team_quota = st.number_input(
                    "支援分队编制",
                    min_value=0,
                    value=record.support_team_quota or 0,
                    step=1,
                )
                support_team_current = st.number_input(
                    "支援分队在位",
                    min_value=0,
                    value=record.support_team_current or 0,
                    step=1,
                )
            with militia_col3:
                other_team_quota = st.number_input(
                    "其他分队编制",
                    min_value=0,
                    value=record.other_team_quota or 0,
                    step=1,
                )
                other_team_current = st.number_input(
                    "其他分队在位",
                    min_value=0,
                    value=record.other_team_current or 0,
                    step=1,
                )

            # 民兵工作情况
            st.write("**民兵工作情况**")
            militia_organization_progress = ChineseQuillEditor(
                key="edit_militia_organization",
                height=150,
                value=record.militia_organization_progress or "",
                placeholder="请输入民兵组织整顿工作进度...",
            )

            militia_training_situation = ChineseQuillEditor(
                key="edit_militia_training",
                height=150,
                value=record.militia_training_situation or "",
                placeholder="请输入民兵军事训练情况...",
            )

            # 提交按钮
            col1, col2 = st.columns(2)

            with col1:
                submitted = st.form_submit_button(
                    "✅ 保存修改", use_container_width=True
                )

            with col2:
                if st.form_submit_button("❌ 取消", use_container_width=True):
                    st.rerun()

            if submitted:
                try:
                    # 验证数据
                    is_valid, error_msg = self.record_service.validate_record_data(
                        {"year": year, "month": month, "week": week}
                    )

                    if not is_valid:
                        st.error(f"❌ 数据验证失败：{error_msg}")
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
                            if militia_organization_progress.strip()
                            else None
                        ),
                        "militia_training_situation": (
                            militia_training_situation
                            if militia_training_situation.strip()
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

    def _show_delete_confirmation(self):
        """显示批量删除确认对话框"""
        selected_records = st.session_state.selected_grassroots_armed_work_records

        st.warning(
            f"⚠️ 确认删除选中的 {len(selected_records)} 条记录吗？此操作不可恢复！"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 确认删除", type="primary", key="confirm_batch_delete"):
                try:
                    deleted_count = 0
                    for record in selected_records:
                        if self.record_service.delete_record(record.id):
                            deleted_count += 1

                    st.success(f"✅ 成功删除 {deleted_count} 条记录")
                    st.session_state.selected_grassroots_armed_work_records = []
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ 删除失败：{str(e)}")

        with col2:
            if st.button("❌ 取消", key="cancel_batch_delete"):
                st.rerun()

    def _show_single_delete_confirmation(self, record: GrassrootsArmedWorkRecord):
        """显示单个删除确认对话框"""
        st.warning(
            f"⚠️ 确认删除 {record.year}年{record.month}月第{record.week}周 的记录吗？"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "✅ 确认删除", type="primary", key=f"confirm_single_delete_{record.id}"
            ):
                try:
                    if self.record_service.delete_record(record.id):
                        st.success(
                            f"✅ 成功删除记录：{record.year}年{record.month}月第{record.week}周"
                        )
                        st.session_state.selected_grassroots_armed_work_records = []
                        st.rerun()
                    else:
                        st.error("❌ 删除记录失败")
                except Exception as e:
                    st.error(f"❌ 删除失败：{str(e)}")

        with col2:
            if st.button("❌ 取消", key=f"cancel_single_delete_{record.id}"):
                st.rerun()


# 为了兼容旧的调用方式，保留原函数名
def show_grassroots_armed_work_record_page():
    """显示基层武装工作要事志页面"""
    page = GrassrootsArmedWorkRecordPage()
    page.render()


if __name__ == "__main__":
    show_grassroots_armed_work_record_page()
if __name__ == "__main__":
    show_grassroots_armed_work_record_page()
