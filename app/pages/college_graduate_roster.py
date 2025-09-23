"""
适龄大学毕业生兵员潜力摸排花名册页面 - 严格参考民兵干部花名册页面样式
"""

import csv
import io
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

from ..models.college_graduate_roster import CollegeGraduateRoster
from ..services.college_graduate_roster_service import college_graduate_roster_service
from ..utils.chinese_quill_editor import ChineseQuillEditor


class CollegeGraduateRosterPage:
    """适龄大学毕业生兵员潜力摸排花名册页面类"""

    def __init__(self):
        self.roster_service = college_graduate_roster_service
        self.key_prefix = "college_graduate_roster"
        # 初始化session state
        if "selected_college_graduate_rosters" not in st.session_state:
            st.session_state.selected_college_graduate_rosters = []

    def render(self):
        """渲染页面"""
        # 根据筛选条件动态生成标题
        county = st.session_state.get("college_graduate_roster_county_filter", "全部")
        town = st.session_state.get("college_graduate_roster_town_filter", "全部")
        title = self.roster_service.get_title_by_filters(county, town)

        st.header(f"🎓 {title}")

        try:
            # 筛选器
            self._render_filters()

            # 加载数据
            county = st.session_state.get("college_graduate_roster_county_filter")
            town = st.session_state.get("college_graduate_roster_town_filter")
            year = st.session_state.get("college_graduate_roster_year_filter")
            month = st.session_state.get("college_graduate_roster_month_filter")
            rosters = self.roster_service.get_rosters_by_filters(
                county, town, year, month
            )

            # 数据表格
            if rosters:
                self._render_rosters_table(rosters)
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
                "➕ 新增", type="primary", key=f"{self.key_prefix}_add_btn_empty"
            ):
                self._show_add_roster_dialog()

        with col2:
            st.button(
                "👁️ 查看",
                disabled=True,
                help="无数据可查看",
                key=f"{self.key_prefix}_view_btn_empty_disabled",
            )

        with col3:
            st.button(
                "✏️ 编辑",
                disabled=True,
                help="无数据可编辑",
                key=f"{self.key_prefix}_edit_btn_empty_disabled",
            )

        with col4:
            st.button(
                "🗑️ 删除",
                disabled=True,
                help="无数据可删除",
                key=f"{self.key_prefix}_delete_btn_empty_disabled",
            )

        with col5:
            if st.button("🔄 重置", key=f"{self.key_prefix}_refresh_btn_empty"):
                st.session_state.reset_filters = True
                st.session_state.selected_college_graduate_rosters = []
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
            col1, col2, col3, col4 = st.columns([2, 2, 2, 2])

            with col1:
                # 县筛选
                available_counties = self.roster_service.get_available_counties()
                selected_county = st.selectbox(
                    "县",
                    options=available_counties,
                    index=0 if available_counties else None,
                    key="college_graduate_roster_county_filter",
                )

            with col2:
                # 镇筛选（根据选择的县动态更新）
                available_towns = self.roster_service.get_available_towns(
                    selected_county
                )
                selected_town = st.selectbox(
                    "镇",
                    options=available_towns,
                    index=0 if available_towns else None,
                    key="college_graduate_roster_town_filter",
                )

            with col3:
                # 年度筛选
                available_years = self.roster_service.get_available_years()
                year_options = []
                if available_years:
                    year_options = ["全部"] + [
                        str(year) for year in available_years if year != 0
                    ]

                selected_year_str = st.selectbox(
                    "年",
                    options=year_options,
                    index=0 if year_options else None,
                    key="college_graduate_roster_year_filter_str",
                )

                # 转换为数字存储
                if selected_year_str == "全部":
                    st.session_state["college_graduate_roster_year_filter"] = 0
                else:
                    st.session_state["college_graduate_roster_year_filter"] = (
                        int(selected_year_str) if selected_year_str else 0
                    )

            with col4:
                # 月份筛选
                available_months = self.roster_service.get_available_months()
                month_options = []
                if available_months:
                    month_options = ["全部"] + [
                        f"{month}月" for month in available_months if month != 0
                    ]

                selected_month_str = st.selectbox(
                    "月",
                    options=month_options,
                    index=0 if month_options else None,
                    key="college_graduate_roster_month_filter_str",
                )

                # 转换为数字存储
                if selected_month_str == "全部":
                    st.session_state["college_graduate_roster_month_filter"] = 0
                else:
                    st.session_state["college_graduate_roster_month_filter"] = (
                        int(selected_month_str.replace("月", ""))
                        if selected_month_str and selected_month_str != "全部"
                        else 0
                    )

    def _render_rosters_table(self, rosters: List[CollegeGraduateRoster]):
        """渲染适龄大学毕业生兵员潜力摸排花名册数据表格"""
        if not rosters:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            # 准备DataFrame数据
            df_data = []
            for idx, roster in enumerate(rosters):
                # 处理参军意愿情况调查的显示（去除HTML标签，只显示文本内容）
                military_intention_text = ""
                if roster.military_intention_survey:
                    import re

                    # 简单地去除HTML标签
                    military_intention_text = re.sub(
                        r"<[^>]+>", "", roster.military_intention_survey
                    )
                    # 限制显示长度
                    if len(military_intention_text) > 50:
                        military_intention_text = military_intention_text[:50] + "..."

                df_data.append(
                    {
                        "选择": False,  # 添加选择列
                        "序号": idx + 1,  # 使用实际行号
                        "姓名": roster.name or "",
                        "身份证号": roster.id_number or "",
                        "政治面貌": roster.political_status or "",
                        "民族": roster.ethnicity or "",
                        "学历": roster.education_level or "",
                        "学校名称": roster.school_name or "",
                        "家庭地址": roster.home_address or "",
                        "本人及家庭联系电话": roster.contact_phone or "",
                        "参军意愿情况调查": military_intention_text,
                        "ID": roster.id,  # 隐藏列，用于操作
                    }
                )

            # 创建DataFrame
            df = pd.DataFrame(df_data)

            # 为data_editor创建一个唯一的key，当需要重置时会改变
            editor_key = f"{self.key_prefix}_table_{st.session_state.get('table_reset_counter', 0)}"

            # 使用data_editor显示可编辑表格
            edited_df = st.data_editor(
                df[
                    [
                        "选择",
                        "序号",
                        "姓名",
                        "身份证号",
                        "政治面貌",
                        "民族",
                        "学历",
                        "学校名称",
                        "家庭地址",
                        "本人及家庭联系电话",
                        "参军意愿情况调查",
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
                        help="姓名",
                        disabled=True,
                    ),
                    "身份证号": st.column_config.TextColumn(
                        "身份证号",
                        help="身份证号",
                        disabled=True,
                    ),
                    "政治面貌": st.column_config.TextColumn(
                        "政治面貌",
                        help="政治面貌",
                        disabled=True,
                    ),
                    "民族": st.column_config.TextColumn(
                        "民族",
                        help="民族",
                        disabled=True,
                    ),
                    "学历": st.column_config.TextColumn(
                        "学历",
                        help="学历",
                        disabled=True,
                    ),
                    "学校名称": st.column_config.TextColumn(
                        "学校名称",
                        help="学校名称",
                        disabled=True,
                    ),
                    "家庭地址": st.column_config.TextColumn(
                        "家庭地址",
                        help="家庭地址",
                        disabled=True,
                    ),
                    "本人及家庭联系电话": st.column_config.TextColumn(
                        "本人及家庭联系电话",
                        help="本人及家庭联系电话",
                        disabled=True,
                    ),
                    "参军意愿情况调查": st.column_config.TextColumn(
                        "参军意愿情况调查",
                        help="参军意愿情况调查",
                        disabled=True,
                    ),
                },
                disabled=[
                    "序号",
                    "姓名",
                    "身份证号",
                    "政治面貌",
                    "民族",
                    "学历",
                    "学校名称",
                    "家庭地址",
                    "本人及家庭联系电话",
                    "参军意愿情况调查",
                ],
            )

            # 获取选中的行
            selected_rows = edited_df[edited_df["选择"] == True]
            selected_roster_ids = []

            if not selected_rows.empty:
                # 直接根据选中行的索引找到对应的roster ID
                for idx in selected_rows.index:
                    if idx < len(rosters):
                        roster_id = rosters[idx].id
                        selected_roster_ids.append(roster_id)

            # 更新session state
            st.session_state.selected_college_graduate_rosters = selected_roster_ids

            # 在表格下方添加分隔线
            if rosters:
                st.markdown("---")

            # 显示选择状态
            if st.session_state.selected_college_graduate_rosters:
                selected_count = len(st.session_state.selected_college_graduate_rosters)
                selected_names = []
                for roster_id in st.session_state.selected_college_graduate_rosters:
                    roster = next((r for r in rosters if r.id == roster_id), None)
                    if roster:
                        selected_names.append(roster.name)
                st.toast(
                    f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}"
                )

            # 统一的操作按钮行
            col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

            with col1:
                if st.button(
                    "➕ 新增", type="primary", key=f"{self.key_prefix}_add_btn_table"
                ):
                    self._show_add_roster_dialog()

            with col2:
                # 查看按钮
                can_view = len(st.session_state.selected_college_graduate_rosters) == 1
                if can_view:
                    view_roster_id = st.session_state.selected_college_graduate_rosters[
                        0
                    ]
                    if st.button(
                        "👁️ 查看",
                        key=f"{self.key_prefix}_view_btn_table",
                        help="查看选中的记录详情",
                    ):
                        self._show_view_dialog(view_roster_id)
                else:
                    help_text = "请选择一条记录进行查看"
                    st.button(
                        "👁️ 查看",
                        disabled=True,
                        key=f"{self.key_prefix}_view_btn_table_disabled",
                        help=help_text,
                    )

            with col3:
                # 编辑按钮
                can_edit = len(st.session_state.selected_college_graduate_rosters) == 1
                if can_edit:
                    edit_roster_id = st.session_state.selected_college_graduate_rosters[
                        0
                    ]
                    if st.button(
                        "✏️ 编辑",
                        key=f"{self.key_prefix}_edit_btn_table",
                        help="编辑选中的记录信息",
                    ):
                        self._show_edit_dialog(edit_roster_id)
                else:
                    help_text = "请选择一条记录进行编辑"
                    st.button(
                        "✏️ 编辑",
                        disabled=True,
                        key=f"{self.key_prefix}_edit_btn_table_disabled",
                        help=help_text,
                    )

            with col4:
                has_selection = bool(st.session_state.selected_college_graduate_rosters)
                if st.button(
                    "🗑️ 删除",
                    disabled=not has_selection,
                    key=f"{self.key_prefix}_delete_btn_table",
                ):
                    if has_selection:
                        self._show_delete_dialog()

            with col5:
                if st.button("🔄 重置", key=f"{self.key_prefix}_refresh_btn_table"):
                    st.session_state.reset_filters = True
                    st.session_state.selected_college_graduate_rosters = []
                    # 重置表格计数器，强制重新渲染data_editor
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                st.metric("总数量", len(rosters))
        else:
            self._render_simple_table(rosters)

    def _render_simple_table(self, rosters: List[CollegeGraduateRoster]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")

        # 表头
        cols = st.columns([1, 2, 3, 2, 1, 2, 3, 3, 3, 4])
        headers = [
            "序号",
            "姓名",
            "身份证号",
            "政治面貌",
            "民族",
            "学历",
            "学校名称",
            "家庭地址",
            "本人及家庭联系电话",
            "参军意愿情况调查",
        ]

        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")

        st.divider()

        # 显示表格数据
        for i, roster in enumerate(rosters, 1):
            with st.container():
                cols = st.columns([1, 2, 3, 2, 1, 2, 3, 3, 3, 4])

                # 处理参军意愿情况调查的显示
                military_intention_text = ""
                if roster.military_intention_survey:
                    import re

                    military_intention_text = re.sub(
                        r"<[^>]+>", "", roster.military_intention_survey
                    )
                    if len(military_intention_text) > 30:
                        military_intention_text = military_intention_text[:30] + "..."

                cols[0].write(f"**{i}**")
                cols[1].write(roster.name or "")
                cols[2].write(roster.id_number or "")
                cols[3].write(roster.political_status or "")
                cols[4].write(roster.ethnicity or "")
                cols[5].write(roster.education_level or "")
                cols[6].write(roster.school_name or "")
                cols[7].write(roster.home_address or "")
                cols[8].write(roster.contact_phone or "")
                cols[9].write(military_intention_text)

                # 添加操作按钮
                with st.expander(f"操作 - {roster.name}"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("👁️ 查看", key=f"view_{roster.id}"):
                            self._show_view_dialog(roster.id)
                    with col2:
                        if st.button("✏️ 编辑", key=f"edit_{roster.id}"):
                            self._show_edit_dialog(roster.id)
                    with col3:
                        if st.button("🗑️ 删除", key=f"delete_{roster.id}"):
                            # 临时存储要删除的记录
                            st.session_state.selected_college_graduate_rosters = [
                                roster.id
                            ]
                            self._show_delete_dialog()

        st.divider()

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_college_graduate_rosters

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")

        try:
            # 显示将要删除的记录
            rosters_to_delete = []
            for roster_id in selected_ids:
                roster = self.roster_service.get_roster_by_id(roster_id)
                if roster:
                    rosters_to_delete.append(roster)

            for roster in rosters_to_delete:
                st.write(f"• {roster.name} - {roster.id_number}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ 确认删除", type="primary", use_container_width=True):
                    try:
                        success_count = 0
                        for roster_id in selected_ids:
                            if self.roster_service.delete_roster(roster_id):
                                success_count += 1

                        if success_count > 0:
                            st.success(f"✅ 成功删除 {success_count} 条记录")
                            # 清除选择状态
                            st.session_state.selected_college_graduate_rosters = []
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

    @st.dialog("新增适龄大学毕业生兵员潜力摸排花名册", width="large")
    def _show_add_roster_dialog(self):
        """显示新增摸排花名册对话框"""
        # 初始化表单数据
        if "add_college_graduate_roster_form_data" not in st.session_state:
            st.session_state.add_college_graduate_roster_form_data = {}

        with st.form("add_college_graduate_roster_form", clear_on_submit=False):
            st.subheader("新增适龄大学毕业生兵员潜力摸排花名册")

            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                # 姓名字段
                name = st.text_input(
                    "姓名*",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "name", ""
                    ),
                    placeholder="请输入姓名",
                )
                name_error_placeholder = st.empty()  # 错误占位符

                # 身份证号
                id_number = st.text_input(
                    "身份证号*",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "id_number", ""
                    ),
                    placeholder="请输入18位身份证号",
                )
                id_number_error_placeholder = st.empty()

                # 民族选择
                ethnicity_options = [
                    "",
                    "汉族",
                    "蒙古族",
                    "回族",
                    "藏族",
                    "维吾尔族",
                    "苗族",
                    "彝族",
                    "壮族",
                    "布依族",
                    "朝鲜族",
                    "满族",
                    "侗族",
                    "瑶族",
                    "白族",
                    "土家族",
                    "哈尼族",
                    "哈萨克族",
                    "傣族",
                    "黎族",
                    "傈僳族",
                    "佤族",
                    "畲族",
                    "高山族",
                    "拉祜族",
                    "水族",
                    "东乡族",
                    "纳西族",
                    "景颇族",
                    "柯尔克孜族",
                    "土族",
                    "达斡尔族",
                    "仫佬族",
                    "羌族",
                    "布朗族",
                    "撒拉族",
                    "毛南族",
                    "仡佬族",
                    "锡伯族",
                    "阿昌族",
                    "普米族",
                    "塔吉克族",
                    "怒族",
                    "乌孜别克族",
                    "俄罗斯族",
                    "鄂温克族",
                    "德昂族",
                    "保安族",
                    "裕固族",
                    "京族",
                    "塔塔尔族",
                    "独龙族",
                    "鄂伦春族",
                    "赫哲族",
                    "门巴族",
                    "珞巴族",
                    "基诺族",
                ]
                ethnicity_index = 0
                if (
                    st.session_state.add_college_graduate_roster_form_data.get(
                        "ethnicity"
                    )
                    in ethnicity_options
                ):
                    ethnicity_index = ethnicity_options.index(
                        st.session_state.add_college_graduate_roster_form_data.get(
                            "ethnicity"
                        )
                    )
                ethnicity = st.selectbox(
                    "民族",
                    ethnicity_options,
                    index=ethnicity_index,
                )

            with col2:
                # 政治面貌
                political_options = [
                    "",
                    "中共党员",
                    "中共预备党员",
                    "共青团员",
                    "民革党员",
                    "民盟盟员",
                    "民建会员",
                    "民进会员",
                    "农工党党员",
                    "致公党党员",
                    "九三学社社员",
                    "台盟盟员",
                    "群众",
                ]
                political_index = 0
                if (
                    st.session_state.add_college_graduate_roster_form_data.get(
                        "political_status"
                    )
                    in political_options
                ):
                    political_index = political_options.index(
                        st.session_state.add_college_graduate_roster_form_data.get(
                            "political_status"
                        )
                    )
                political_status = st.selectbox(
                    "政治面貌",
                    political_options,
                    index=political_index,
                )

                # 学历
                education_options = [
                    "",
                    "专科",
                    "本科",
                    "硕士",
                    "博士",
                ]
                education_index = 0
                if (
                    st.session_state.add_college_graduate_roster_form_data.get(
                        "education_level"
                    )
                    in education_options
                ):
                    education_index = education_options.index(
                        st.session_state.add_college_graduate_roster_form_data.get(
                            "education_level"
                        )
                    )
                education_level = st.selectbox(
                    "学历",
                    education_options,
                    index=education_index,
                )

                # 学校名称
                school_name = st.text_input(
                    "学校名称",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "school_name", ""
                    ),
                    placeholder="请输入毕业学校名称",
                )

            with col3:
                # 家庭地址
                home_address = st.text_input(
                    "家庭地址",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "home_address", ""
                    ),
                    placeholder="请输入家庭地址",
                )

                # 联系电话
                contact_phone = st.text_input(
                    "本人及家庭联系电话",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "contact_phone", ""
                    ),
                    placeholder="请输入联系电话",
                )

            # 辖区信息
            st.markdown("---")
            st.subheader("📍 辖区信息")
            col1, col2 = st.columns(2)

            with col1:
                county = st.text_input(
                    "县*",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "county", ""
                    ),
                    placeholder="如：xx县",
                )
                county_error_placeholder = st.empty()

            with col2:
                town = st.text_input(
                    "镇*",
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "town", ""
                    ),
                    placeholder="如：xx镇",
                )
                town_error_placeholder = st.empty()

            # 时间信息
            col1, col2 = st.columns(2)
            with col1:
                year = st.number_input(
                    "年度*",
                    min_value=2000,
                    max_value=2100,
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "year", datetime.now().year
                    ),
                    step=1,
                )

            with col2:
                month = st.number_input(
                    "月份",
                    min_value=1,
                    max_value=12,
                    value=st.session_state.add_college_graduate_roster_form_data.get(
                        "month", datetime.now().month
                    ),
                    step=1,
                )

            # 参军意愿情况调查 - 使用富文本编辑器
            st.markdown("---")
            st.subheader("🎖️ 参军意愿情况调查")

            current_military_intention = (
                st.session_state.add_college_graduate_roster_form_data.get(
                    "military_intention_survey", ""
                )
            )
            military_intention_survey = ChineseQuillEditor.render_editor(
                key="add_military_intention_survey",
                placeholder="请详细填写参军意愿情况调查内容...",
                value=current_military_intention,
                apply_styles=True,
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
                st.session_state.add_college_graduate_roster_form_data = {}
                st.rerun()

            if submitted:
                # 验证必填字段
                errors = []

                if not name or not name.strip():
                    errors.append("姓名不能为空")
                    name_error_placeholder.error("请输入姓名")

                if not id_number or not id_number.strip():
                    errors.append("身份证号不能为空")
                    id_number_error_placeholder.error("请输入身份证号")
                elif len(id_number.strip()) != 18:
                    errors.append("身份证号必须是18位")
                    id_number_error_placeholder.error("身份证号必须是18位")

                if not county or not county.strip():
                    errors.append("县不能为空")
                    county_error_placeholder.error("请输入县")

                if not town or not town.strip():
                    errors.append("镇不能为空")
                    town_error_placeholder.error("请输入镇")

                if not errors:
                    try:
                        # 创建摸排花名册记录
                        roster_data = {
                            "name": name.strip(),
                            "id_number": id_number.strip(),
                            "political_status": political_status,
                            "ethnicity": ethnicity,
                            "education_level": education_level,
                            "school_name": school_name.strip() if school_name else None,
                            "home_address": (
                                home_address.strip() if home_address else None
                            ),
                            "contact_phone": (
                                contact_phone.strip() if contact_phone else None
                            ),
                            "military_intention_survey": (
                                military_intention_survey
                                if military_intention_survey
                                else None
                            ),
                            "county": county.strip(),
                            "town": town.strip(),
                            "year": year,
                            "month": month,
                        }

                        if self.roster_service.create_roster(roster_data):
                            st.success("✅ 适龄大学毕业生兵员潜力摸排花名册新增成功！")
                            # 清除表单数据
                            st.session_state.add_college_graduate_roster_form_data = {}
                            st.rerun()
                        else:
                            st.error("新增失败，请检查输入的数据")
                    except Exception as e:
                        st.error(f"新增时发生错误: {str(e)}")
                else:
                    st.toast(f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单", icon="⚠️")

    @st.dialog("查看适龄大学毕业生兵员潜力摸排花名册", width="large")
    def _show_view_dialog(self, roster_id: int):
        """显示查看摸排花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            st.subheader(f"查看摸排花名册 - {roster.name}")

            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input("姓名", value=roster.name or "", disabled=True)
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)

            with col2:
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )
                st.text_input("学历", value=roster.education_level or "", disabled=True)
                st.text_input("学校名称", value=roster.school_name or "", disabled=True)

            with col3:
                st.text_input(
                    "家庭地址", value=roster.home_address or "", disabled=True
                )
                st.text_input(
                    "联系电话", value=roster.contact_phone or "", disabled=True
                )

            # 辖区信息
            st.subheader("📍 辖区信息")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.text_input("县", value=roster.county or "", disabled=True)

            with col2:
                st.text_input("镇", value=roster.town or "", disabled=True)

            with col3:
                st.text_input(
                    "年度", value=str(roster.year) if roster.year else "", disabled=True
                )

            with col4:
                st.text_input(
                    "月份",
                    value=f"{roster.month}月" if roster.month else "",
                    disabled=True,
                )

            # 参军意愿情况调查
            st.subheader("🎖️ 参军意愿情况调查")
            if roster.military_intention_survey:
                # 显示富文本内容
                st.markdown(roster.military_intention_survey, unsafe_allow_html=True)
            else:
                st.info("暂无参军意愿情况调查内容")

            # 关闭按钮
            if st.button("关闭", use_container_width=True):
                st.rerun()

        except Exception as e:
            st.error(f"加载记录详情时发生错误: {str(e)}")

    @st.dialog("编辑适龄大学毕业生兵员潜力摸排花名册", width="large")
    def _show_edit_dialog(self, roster_id: int):
        """显示编辑摸排花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 初始化编辑表单数据
            if (
                f"edit_college_graduate_roster_form_data_{roster_id}"
                not in st.session_state
            ):
                st.session_state[
                    f"edit_college_graduate_roster_form_data_{roster_id}"
                ] = {
                    "name": roster.name or "",
                    "id_number": roster.id_number or "",
                    "political_status": roster.political_status or "",
                    "ethnicity": roster.ethnicity or "",
                    "education_level": roster.education_level or "",
                    "school_name": roster.school_name or "",
                    "home_address": roster.home_address or "",
                    "contact_phone": roster.contact_phone or "",
                    "military_intention_survey": roster.military_intention_survey or "",
                    "county": roster.county or "",
                    "town": roster.town or "",
                    "year": roster.year or datetime.now().year,
                    "month": roster.month or datetime.now().month,
                }

            with st.form(
                f"edit_college_graduate_roster_form_{roster_id}", clear_on_submit=False
            ):
                st.subheader(f"编辑摸排花名册 - {roster.name}")

                # 基本信息
                st.subheader("📋 基本信息")
                col1, col2, col3 = st.columns(3)

                with col1:
                    # 姓名字段
                    name = st.text_input(
                        "姓名*",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("name", ""),
                        placeholder="请输入姓名",
                    )
                    name_error_placeholder = st.empty()

                    # 身份证号
                    id_number = st.text_input(
                        "身份证号*",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("id_number", ""),
                        placeholder="请输入18位身份证号",
                    )
                    id_number_error_placeholder = st.empty()

                    # 民族选择
                    ethnicity_options = [
                        "",
                        "汉族",
                        "蒙古族",
                        "回族",
                        "藏族",
                        "维吾尔族",
                        "苗族",
                        "彝族",
                        "壮族",
                        "布依族",
                        "朝鲜族",
                        "满族",
                        "侗族",
                        "瑶族",
                        "白族",
                        "土家族",
                        "哈尼族",
                        "哈萨克族",
                        "傣族",
                        "黎族",
                        "傈僳族",
                        "佤族",
                        "畲族",
                        "高山族",
                        "拉祜族",
                        "水族",
                        "东乡族",
                        "纳西族",
                        "景颇族",
                        "柯尔克孜族",
                        "土族",
                        "达斡尔族",
                        "仫佬族",
                        "羌族",
                        "布朗族",
                        "撒拉族",
                        "毛南族",
                        "仡佬族",
                        "锡伯族",
                        "阿昌族",
                        "普米族",
                        "塔吉克族",
                        "怒族",
                        "乌孜别克族",
                        "俄罗斯族",
                        "鄂温克族",
                        "德昂族",
                        "保安族",
                        "裕固族",
                        "京族",
                        "塔塔尔族",
                        "独龙族",
                        "鄂伦春族",
                        "赫哲族",
                        "门巴族",
                        "珞巴族",
                        "基诺族",
                    ]
                    ethnicity_index = 0
                    current_ethnicity = st.session_state[
                        f"edit_college_graduate_roster_form_data_{roster_id}"
                    ].get("ethnicity", "")
                    if current_ethnicity in ethnicity_options:
                        ethnicity_index = ethnicity_options.index(current_ethnicity)
                    ethnicity = st.selectbox(
                        "民族",
                        ethnicity_options,
                        index=ethnicity_index,
                    )

                with col2:
                    # 政治面貌
                    political_options = [
                        "",
                        "中共党员",
                        "中共预备党员",
                        "共青团员",
                        "民革党员",
                        "民盟盟员",
                        "民建会员",
                        "民进会员",
                        "农工党党员",
                        "致公党党员",
                        "九三学社社员",
                        "台盟盟员",
                        "群众",
                    ]
                    political_index = 0
                    current_political = st.session_state[
                        f"edit_college_graduate_roster_form_data_{roster_id}"
                    ].get("political_status", "")
                    if current_political in political_options:
                        political_index = political_options.index(current_political)
                    political_status = st.selectbox(
                        "政治面貌",
                        political_options,
                        index=political_index,
                    )

                    # 学历
                    education_options = [
                        "",
                        "专科",
                        "本科",
                        "硕士",
                        "博士",
                    ]
                    education_index = 0
                    current_education = st.session_state[
                        f"edit_college_graduate_roster_form_data_{roster_id}"
                    ].get("education_level", "")
                    if current_education in education_options:
                        education_index = education_options.index(current_education)
                    education_level = st.selectbox(
                        "学历",
                        education_options,
                        index=education_index,
                    )

                    # 学校名称
                    school_name = st.text_input(
                        "学校名称",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("school_name", ""),
                        placeholder="请输入毕业学校名称",
                    )

                with col3:
                    # 家庭地址
                    home_address = st.text_input(
                        "家庭地址",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("home_address", ""),
                        placeholder="请输入家庭地址",
                    )

                    # 联系电话
                    contact_phone = st.text_input(
                        "本人及家庭联系电话",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("contact_phone", ""),
                        placeholder="请输入联系电话",
                    )

                # 辖区信息
                st.markdown("---")
                st.subheader("📍 辖区信息")
                col1, col2 = st.columns(2)

                with col1:
                    county = st.text_input(
                        "县*",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("county", ""),
                        placeholder="如：xx县",
                    )
                    county_error_placeholder = st.empty()

                with col2:
                    town = st.text_input(
                        "镇*",
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("town", ""),
                        placeholder="如：xx镇",
                    )
                    town_error_placeholder = st.empty()

                # 时间信息
                col1, col2 = st.columns(2)
                with col1:
                    year = st.number_input(
                        "年度*",
                        min_value=2000,
                        max_value=2100,
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("year", datetime.now().year),
                        step=1,
                    )

                with col2:
                    month = st.number_input(
                        "月份",
                        min_value=1,
                        max_value=12,
                        value=st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ].get("month", datetime.now().month),
                        step=1,
                    )

                # 参军意愿情况调查 - 使用富文本编辑器
                st.markdown("---")
                st.subheader("🎖️ 参军意愿情况调查")

                current_military_intention = st.session_state[
                    f"edit_college_graduate_roster_form_data_{roster_id}"
                ].get("military_intention_survey", "")
                military_intention_survey = ChineseQuillEditor.render_editor(
                    key=f"edit_military_intention_survey_{roster_id}",
                    placeholder="请详细填写参军意愿情况调查内容...",
                    value=current_military_intention,
                    apply_styles=True,
                )

                # 提交按钮
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
                with col2:
                    submitted = st.form_submit_button(
                        "✅ 确认更新", type="primary", use_container_width=True
                    )

                with col4:
                    cancelled = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                if cancelled:
                    # 清除表单数据
                    if (
                        f"edit_college_graduate_roster_form_data_{roster_id}"
                        in st.session_state
                    ):
                        del st.session_state[
                            f"edit_college_graduate_roster_form_data_{roster_id}"
                        ]
                    st.rerun()

                if submitted:
                    # 验证必填字段
                    errors = []

                    if not name or not name.strip():
                        errors.append("姓名不能为空")
                        name_error_placeholder.error("请输入姓名")

                    if not id_number or not id_number.strip():
                        errors.append("身份证号不能为空")
                        id_number_error_placeholder.error("请输入身份证号")
                    elif len(id_number.strip()) != 18:
                        errors.append("身份证号必须是18位")
                        id_number_error_placeholder.error("身份证号必须是18位")

                    if not county or not county.strip():
                        errors.append("县不能为空")
                        county_error_placeholder.error("请输入县")

                    if not town or not town.strip():
                        errors.append("镇不能为空")
                        town_error_placeholder.error("请输入镇")

                    if not errors:
                        try:
                            # 更新摸排花名册记录
                            roster_data = {
                                "name": name.strip(),
                                "id_number": id_number.strip(),
                                "political_status": political_status,
                                "ethnicity": ethnicity,
                                "education_level": education_level,
                                "school_name": (
                                    school_name.strip() if school_name else None
                                ),
                                "home_address": (
                                    home_address.strip() if home_address else None
                                ),
                                "contact_phone": (
                                    contact_phone.strip() if contact_phone else None
                                ),
                                "military_intention_survey": (
                                    military_intention_survey
                                    if military_intention_survey
                                    else None
                                ),
                                "county": county.strip(),
                                "town": town.strip(),
                                "year": year,
                                "month": month,
                            }

                            if self.roster_service.update_roster(
                                roster_id, roster_data
                            ):
                                st.success(
                                    "✅ 适龄大学毕业生兵员潜力摸排花名册更新成功！"
                                )
                                # 清除表单数据
                                if (
                                    f"edit_college_graduate_roster_form_data_{roster_id}"
                                    in st.session_state
                                ):
                                    del st.session_state[
                                        f"edit_college_graduate_roster_form_data_{roster_id}"
                                    ]
                                st.rerun()
                            else:
                                st.error("更新失败，请检查输入的数据")
                        except Exception as e:
                            st.error(f"更新时发生错误: {str(e)}")
                    else:
                        st.toast(
                            f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单", icon="⚠️"
                        )

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")


# 页面函数（供main.py调用）
def show_college_graduate_roster_page():
    """显示适龄大学毕业生兵员潜力摸排花名册页面"""
    page = CollegeGraduateRosterPage()
    page.render()
    page.render()
