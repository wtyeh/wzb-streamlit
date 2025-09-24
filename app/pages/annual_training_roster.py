"""
年度参训民兵花名册页面 - 严格参考民兵干部花名册页面样式
"""

import os
from datetime import date, datetime
from typing import List

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

import streamlit as st

from ..models.annual_training_roster import AnnualTrainingRoster
from ..services.annual_training_roster_service import annual_training_roster_service
from ..utils.key_helpers import mk


class AnnualTrainingRosterPage:
    """年度参训民兵花名册页面类"""

    def __init__(self):
        self.roster_service = annual_training_roster_service
        self.key_prefix = "annual_training_roster"
        # 初始化session state
        if "selected_annual_training_rosters" not in st.session_state:
            st.session_state.selected_annual_training_rosters = []

    def render(self):
        """渲染页面"""
        st.subheader("年度参训民兵花名册")

        try:
            # 筛选器
            self._render_filters()

            # 加载数据
            year = st.session_state.get("annual_training_roster_year_filter")
            unit = st.session_state.get("annual_training_roster_unit_filter")
            rosters = self.roster_service.get_rosters_by_filters(year, unit)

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
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_empty")
            ):
                self._show_add_roster_dialog()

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
                st.session_state.selected_annual_training_rosters = []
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
                available_units = self.roster_service.get_available_units()
                selected_unit = st.selectbox(
                    "参训单位",
                    options=available_units,
                    index=0 if available_units else None,
                    key="annual_training_roster_unit_filter",
                )

            with col2:
                # 年度筛选
                available_years = self.roster_service.get_available_years()
                selected_year = st.selectbox(
                    "训练年度",
                    options=available_years,
                    index=0 if available_years else None,
                    key="annual_training_roster_year_filter",
                )

            with col3:
                st.write("")  # 占位

    def _render_rosters_table(self, rosters: List[AnnualTrainingRoster]):
        """渲染年度参训民兵花名册数据表格"""
        if not rosters:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            # 准备DataFrame数据
            df_data = []
            for idx, roster in enumerate(rosters):
                birth_str = (
                    roster.birth_date.strftime("%Y-%m-%d") if roster.birth_date else ""
                )

                # 训练时间字符串
                training_time_str = ""
                if roster.training_start_date and roster.training_end_date:
                    training_time_str = f"{roster.training_start_date.strftime('%Y-%m-%d')} ~ {roster.training_end_date.strftime('%Y-%m-%d')}"
                elif roster.training_start_date:
                    training_time_str = roster.training_start_date.strftime("%Y-%m-%d")

                df_data.append(
                    {
                        "选择": False,  # 添加选择列
                        "序号": idx + 1,  # 使用实际行号
                        "姓名": roster.name or "",
                        "部职别": roster.position or "",
                        "身份证号": roster.id_number or "",
                        "性别": roster.gender or "",
                        "政治面貌": roster.political_status or "",
                        "文化程度": roster.education_level or "",
                        "训练时间": training_time_str,
                        "训练内容": roster.training_content or "",
                        "组训地点": roster.training_location or "",
                        "工作单位": roster.work_unit or "",
                        "联系电话": roster.contact_phone or "",
                        "ID": roster.id,  # 隐藏列，用于操作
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
                        "身份证号",
                        "性别",
                        "政治面貌",
                        "文化程度",
                        "训练时间",
                        "训练内容",
                        "组训地点",
                        "工作单位",
                        "联系电话",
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
                        help="参训民兵姓名",
                        disabled=True,
                    ),
                    "部职别": st.column_config.TextColumn(
                        "部职别",
                        help="部职别",
                        disabled=True,
                    ),
                    "身份证号": st.column_config.TextColumn(
                        "身份证号",
                        help="身份证号",
                        disabled=True,
                    ),
                    "性别": st.column_config.TextColumn(
                        "性别",
                        help="性别",
                        disabled=True,
                    ),
                    "政治面貌": st.column_config.TextColumn(
                        "政治面貌",
                        help="政治面貌",
                        disabled=True,
                    ),
                    "文化程度": st.column_config.TextColumn(
                        "文化程度",
                        help="文化程度",
                        disabled=True,
                    ),
                    "训练时间": st.column_config.TextColumn(
                        "训练时间",
                        help="训练时间",
                        disabled=True,
                    ),
                    "训练内容": st.column_config.TextColumn(
                        "训练内容",
                        help="训练内容",
                        disabled=True,
                    ),
                    "组训地点": st.column_config.TextColumn(
                        "组训地点",
                        help="组训地点",
                        disabled=True,
                    ),
                    "工作单位": st.column_config.TextColumn(
                        "工作单位",
                        help="工作单位",
                        disabled=True,
                    ),
                    "联系电话": st.column_config.TextColumn(
                        "联系电话",
                        help="联系电话",
                        disabled=True,
                    ),
                },
                disabled=[
                    "序号",
                    "姓名",
                    "部职别",
                    "身份证号",
                    "性别",
                    "政治面貌",
                    "文化程度",
                    "训练时间",
                    "训练内容",
                    "组训地点",
                    "工作单位",
                    "联系电话",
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
            st.session_state.selected_annual_training_rosters = selected_roster_ids

            # 在表格下方添加分隔线
            if rosters:
                st.markdown("---")

            # 显示选择状态
            if st.session_state.selected_annual_training_rosters:
                selected_count = len(st.session_state.selected_annual_training_rosters)
                selected_names = []
                for roster_id in st.session_state.selected_annual_training_rosters:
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
                can_view = len(st.session_state.selected_annual_training_rosters) == 1
                if can_view:
                    view_roster_id = st.session_state.selected_annual_training_rosters[
                        0
                    ]
                    if st.button(
                        "👁️ 查看",
                        key=f"{self.key_prefix}_view_btn_table",
                        help="查看选中的参训民兵详情",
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
                can_edit = len(st.session_state.selected_annual_training_rosters) == 1
                if can_edit:
                    edit_roster_id = st.session_state.selected_annual_training_rosters[
                        0
                    ]
                    if st.button(
                        "✏️ 编辑",
                        key=f"{self.key_prefix}_edit_btn_table",
                        help="编辑选中的参训民兵信息",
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
                has_selection = bool(st.session_state.selected_annual_training_rosters)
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
                    st.session_state.selected_annual_training_rosters = []
                    # 重置表格计数器，强制重新渲染data_editor
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

            with col6:
                st.metric("总数量", len(rosters))
        else:
            self._render_simple_table(rosters)

    def _render_simple_table(self, rosters: List[AnnualTrainingRoster]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")

        # 表头
        cols = st.columns([1, 2, 2, 3, 1, 2, 2, 2, 2, 3, 3, 2])
        headers = [
            "序号",
            "姓名",
            "部职别",
            "身份证号",
            "性别",
            "政治面貌",
            "文化程度",
            "训练时间",
            "训练内容",
            "组训地点",
            "工作单位",
            "联系电话",
        ]

        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")

        st.divider()

        # 显示表格数据
        for i, roster in enumerate(rosters, 1):
            with st.container():
                cols = st.columns([1, 2, 2, 3, 1, 2, 2, 2, 2, 3, 3, 2])

                cols[0].write(f"**{roster.serial_number or i}**")
                cols[1].write(roster.name or "")
                cols[2].write(roster.position or "")
                cols[3].write(roster.id_number or "")
                cols[4].write(roster.gender or "")
                cols[5].write(roster.political_status or "")
                cols[6].write(roster.education_level or "")

                # 训练时间
                training_time_str = ""
                if roster.training_start_date and roster.training_end_date:
                    training_time_str = f"{roster.training_start_date.strftime('%Y-%m-%d')} ~ {roster.training_end_date.strftime('%Y-%m-%d')}"
                elif roster.training_start_date:
                    training_time_str = roster.training_start_date.strftime("%Y-%m-%d")
                cols[7].write(training_time_str)

                cols[8].write(roster.training_content or "")
                cols[9].write(roster.training_location or "")
                cols[10].write(roster.work_unit or "")
                cols[11].write(roster.contact_phone or "")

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
                            st.session_state.selected_annual_training_rosters = [
                                roster.id
                            ]
                            self._show_delete_dialog()

        st.divider()

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_annual_training_rosters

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
                st.write(f"• {roster.name} - {roster.training_year}年度")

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
                            st.session_state.selected_annual_training_rosters = []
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

    @st.dialog("新增年度参训民兵花名册", width="large")
    def _show_add_roster_dialog(self):
        """显示新增花名册对话框（严格参考民兵干部花名册）"""
        # 初始化表单数据
        if "add_annual_training_roster_form_data" not in st.session_state:
            st.session_state.add_annual_training_roster_form_data = {}

        with st.form(f"{self.key_prefix}_add_form", clear_on_submit=False):
            st.subheader("新增年度参训民兵花名册")

            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                # 姓名字段
                name = st.text_input(
                    "姓名*",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "name", ""
                    ),
                    placeholder="请输入姓名",
                )
                name_error_placeholder = st.empty()  # 错误占位符

                birth_date = st.date_input(
                    "出生年月",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "birth_date", None
                    ),
                    min_value=date(1900, 1, 1),
                )

                gender_options = ["", "男", "女"]
                gender_index = 0
                if (
                    st.session_state.add_annual_training_roster_form_data.get("gender")
                    in gender_options
                ):
                    gender_index = gender_options.index(
                        st.session_state.add_annual_training_roster_form_data.get(
                            "gender"
                        )
                    )
                gender = st.selectbox(
                    "性别",
                    gender_options,
                    index=gender_index,
                )

            with col2:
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
                    st.session_state.add_annual_training_roster_form_data.get(
                        "political_status"
                    )
                    in political_options
                ):
                    political_index = political_options.index(
                        st.session_state.add_annual_training_roster_form_data.get(
                            "political_status"
                        )
                    )
                political_status = st.selectbox(
                    "政治面貌",
                    political_options,
                    index=political_index,
                )

                education_options = [
                    "",
                    "小学",
                    "初中",
                    "高中",
                    "中专",
                    "大专",
                    "本科",
                    "硕士",
                    "博士",
                ]
                education_index = 0
                if (
                    st.session_state.add_annual_training_roster_form_data.get(
                        "education_level"
                    )
                    in education_options
                ):
                    education_index = education_options.index(
                        st.session_state.add_annual_training_roster_form_data.get(
                            "education_level"
                        )
                    )
                education_level = st.selectbox(
                    "文化程度",
                    education_options,
                    index=education_index,
                )

            with col3:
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
                ]
                ethnicity_index = 0
                if (
                    st.session_state.add_annual_training_roster_form_data.get(
                        "ethnicity"
                    )
                    in ethnicity_options
                ):
                    ethnicity_index = ethnicity_options.index(
                        st.session_state.add_annual_training_roster_form_data.get(
                            "ethnicity"
                        )
                    )
                ethnicity = st.selectbox(
                    "民族",
                    ethnicity_options,
                    index=ethnicity_index,
                )

                # 部职别
                position = st.text_input(
                    "部职别*",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "position", ""
                    ),
                    placeholder="如：民兵连长、民兵排长等",
                )
                position_error_placeholder = st.empty()

            # 身份信息
            st.markdown("---")
            st.subheader("🆔 身份信息")
            col1, col2 = st.columns(2)

            with col1:
                id_number = st.text_input(
                    "身份证号",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "id_number", ""
                    ),
                    placeholder="请输入18位身份证号",
                    max_chars=18,
                )

            with col2:
                contact_phone = st.text_input(
                    "联系电话",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "contact_phone", ""
                    ),
                    placeholder="请输入联系电话",
                )

            # 工作信息
            st.markdown("---")
            st.subheader("📝 工作信息")
            col1, col2 = st.columns(2)

            with col1:
                work_unit = st.text_input(
                    "工作单位",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "work_unit", ""
                    ),
                    placeholder="请输入工作单位",
                )

                work_position = st.text_input(
                    "工作职务",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "work_position", ""
                    ),
                    placeholder="请输入在工作单位的职务",
                )

            with col2:
                address = st.text_input(
                    "家庭住址",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "address", ""
                    ),
                    placeholder="请输入家庭住址",
                )

                militia_unit = st.text_input(
                    "所属民兵组织",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "militia_unit", ""
                    ),
                    placeholder="请输入所属民兵组织",
                )

            # 训练信息
            st.markdown("---")
            st.subheader("🎯 训练信息")
            col1, col2 = st.columns(2)

            with col1:
                training_year = st.number_input(
                    "训练年度*",
                    min_value=2000,
                    max_value=2100,
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_year", datetime.now().year
                    ),
                    step=1,
                )
                training_year_error_placeholder = st.empty()

                training_unit = st.text_input(
                    "参训单位*",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_unit", ""
                    ),
                    placeholder="请输入参训单位",
                )
                training_unit_error_placeholder = st.empty()

                training_start_date = st.date_input(
                    "训练开始时间",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_start_date", None
                    ),
                )

            with col2:
                training_location = st.text_input(
                    "组训地点",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_location", ""
                    ),
                    placeholder="请输入组训地点",
                )

                training_end_date = st.date_input(
                    "训练结束时间",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_end_date", None
                    ),
                )

                # 自动计算训练天数
                training_days = 0
                if training_start_date and training_end_date:
                    training_days = (training_end_date - training_start_date).days + 1

                st.number_input(
                    "训练天数",
                    value=training_days,
                    disabled=True,
                    help="根据训练开始和结束时间自动计算",
                )

            # 训练详情
            col1, col2 = st.columns(2)

            with col1:
                training_content = st.text_area(
                    "训练内容",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "training_content", ""
                    ),
                    placeholder="请输入训练内容",
                    height=100,
                )

            with col2:
                training_result_options = ["", "优秀", "良好", "合格", "不合格"]
                training_result_index = 0
                if (
                    st.session_state.add_annual_training_roster_form_data.get(
                        "training_result"
                    )
                    in training_result_options
                ):
                    training_result_index = training_result_options.index(
                        st.session_state.add_annual_training_roster_form_data.get(
                            "training_result"
                        )
                    )
                training_result = st.selectbox(
                    "训练成绩",
                    training_result_options,
                    index=training_result_index,
                )

                is_qualified = st.checkbox(
                    "是否合格",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "is_qualified", False
                    ),
                )

            # 其他信息
            col1, col2 = st.columns(2)
            with col1:
                unit = st.text_input(
                    "所属单位",
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "unit_filter", ""
                    ),
                    placeholder="请输入所属单位",
                )

            with col2:
                year = st.number_input(
                    "年度",
                    min_value=2000,
                    max_value=2100,
                    value=st.session_state.add_annual_training_roster_form_data.get(
                        "year", datetime.now().year
                    ),
                    step=1,
                )

            # 照片上传
            st.subheader("📷 照片上传")
            uploaded_file = st.file_uploader(
                "选择照片",
                type=["jpg", "jpeg", "png"],
                help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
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
                st.session_state.add_annual_training_roster_form_data = {}
                st.rerun()

            if submitted:
                # 验证必填字段
                errors = []

                if not name or not name.strip():
                    errors.append("姓名不能为空")
                    name_error_placeholder.error("请输入姓名")

                if not position or not position.strip():
                    errors.append("部职别不能为空")
                    position_error_placeholder.error("请输入部职别")

                if not training_unit or not training_unit.strip():
                    errors.append("参训单位不能为空")
                    training_unit_error_placeholder.error("请输入参训单位")

                if not errors:
                    try:
                        # 构建数据
                        roster_data = {
                            "name": name.strip(),
                            "position": position.strip(),
                            "id_number": id_number.strip() if id_number else None,
                            "gender": gender if gender else None,
                            "birth_date": birth_date,
                            "ethnicity": ethnicity if ethnicity else None,
                            "political_status": (
                                political_status if political_status else None
                            ),
                            "education_level": (
                                education_level if education_level else None
                            ),
                            "work_unit": work_unit.strip() if work_unit else None,
                            "work_position": (
                                work_position.strip() if work_position else None
                            ),
                            "address": address.strip() if address else None,
                            "contact_phone": (
                                contact_phone.strip() if contact_phone else None
                            ),
                            "training_year": training_year,
                            "training_unit": training_unit.strip(),
                            "training_start_date": training_start_date,
                            "training_end_date": training_end_date,
                            "training_days": training_days,
                            "training_location": (
                                training_location.strip() if training_location else None
                            ),
                            "training_content": (
                                training_content.strip() if training_content else None
                            ),
                            "training_result": (
                                training_result if training_result else None
                            ),
                            "is_qualified": is_qualified,
                            "militia_unit": (
                                militia_unit.strip() if militia_unit else None
                            ),
                            "unit_filter": unit.strip() if unit else None,
                            "year": year,
                        }

                        # 创建记录
                        new_roster = self.roster_service.create_roster(roster_data)

                        # 处理照片上传
                        if uploaded_file:
                            photo_path = self.roster_service.save_uploaded_photo(
                                uploaded_file, new_roster.id
                            )
                            if photo_path:
                                self.roster_service.update_roster(
                                    new_roster.id, {"photo": photo_path}
                                )

                        st.success(f"成功添加年度参训民兵: {name}")
                        st.toast(f"🎉 {name} 已成功添加到系统", icon="✅")

                        # 清除表单数据
                        st.session_state.add_annual_training_roster_form_data = {}
                        st.rerun()

                    except Exception as e:
                        st.error(f"添加时发生错误: {str(e)}")
                        st.toast(f"添加失败: {str(e)}", icon="❌")
                else:
                    st.toast(f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单", icon="⚠️")

    @st.dialog("查看年度参训民兵花名册详情", width="large")
    def _show_view_dialog(self, roster_id: int):
        """显示查看对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            st.subheader(f"查看年度参训民兵花名册 - {roster.name}")

            # 基本信息 - 参照编辑对话框的布局
            st.markdown("### 📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input("姓名", value=roster.name or "", disabled=True)
                st.text_input("性别", value=roster.gender or "", disabled=True)
                st.text_input(
                    "出生年月",
                    value=(
                        roster.birth_date.strftime("%Y-%m-%d")
                        if roster.birth_date
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input("部职别", value=roster.position or "", disabled=True)
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )
                st.text_input(
                    "文化程度", value=roster.education_level or "", disabled=True
                )

            with col3:
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)
                st.text_input(
                    "联系电话", value=roster.contact_phone or "", disabled=True
                )

            st.markdown("---")

            # 工作信息
            st.markdown("### 📝 工作信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("工作单位", value=roster.work_unit or "", disabled=True)
                st.text_input(
                    "工作职务", value=roster.work_position or "", disabled=True
                )

            with col2:
                st.text_input("家庭住址", value=roster.address or "", disabled=True)
                st.text_input(
                    "所属民兵组织", value=roster.militia_unit or "", disabled=True
                )

            st.markdown("---")

            # 训练信息
            st.markdown("### 🎯 训练信息")
            col1, col2 = st.columns(2)

            with col1:
                st.number_input(
                    "训练年度", value=roster.training_year or 0, disabled=True
                )
                st.text_input(
                    "参训单位", value=roster.training_unit or "", disabled=True
                )
                st.text_input(
                    "组训地点", value=roster.training_location or "", disabled=True
                )
                st.text_input(
                    "训练开始时间",
                    value=(
                        roster.training_start_date.strftime("%Y-%m-%d")
                        if roster.training_start_date
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.number_input(
                    "训练天数", value=roster.training_days or 0, disabled=True
                )
                st.text_input(
                    "训练成绩", value=roster.training_result or "", disabled=True
                )
                st.checkbox(
                    "是否合格", value=roster.is_qualified or False, disabled=True
                )
                st.text_input(
                    "训练结束时间",
                    value=(
                        roster.training_end_date.strftime("%Y-%m-%d")
                        if roster.training_end_date
                        else ""
                    ),
                    disabled=True,
                )

            # 训练内容
            st.text_area(
                "训练内容",
                value=roster.training_content or "",
                disabled=True,
                height=100,
            )

            # 照片显示
            if roster.photo and os.path.exists(roster.photo):
                st.markdown("### 📷 照片")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.image(roster.photo, caption="参训民兵照片", width=300)

            # 系统信息
            st.markdown("---")
            st.markdown("### ℹ️ 系统信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input(
                    "创建时间",
                    value=(
                        roster.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if roster.created_at
                        else ""
                    ),
                    disabled=True,
                )

            with col2:
                st.text_input(
                    "更新时间",
                    value=(
                        roster.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                        if roster.updated_at
                        else ""
                    ),
                    disabled=True,
                )

            # 操作按钮
            st.markdown("---")
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

            with col2:
                if st.button("✏️ 编辑", use_container_width=True):
                    st.rerun()
                    self._show_edit_dialog(roster_id)

            with col4:
                if st.button("❌ 关闭", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载年度参训民兵花名册信息时发生错误: {str(e)}")

    @st.dialog("编辑年度参训民兵花名册", width="large")
    def _show_edit_dialog(self, roster_id: int):
        """显示编辑对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 每次打开编辑对话框都重置表单数据，确保显示最新的数据库数据
            edit_form_key = f"edit_annual_training_roster_form_data_{roster_id}"
            # 检查是否是新打开的对话框
            dialog_open_key = f"edit_annual_training_roster_dialog_open_{roster_id}"
            if dialog_open_key not in st.session_state:
                st.session_state[dialog_open_key] = True
                # 清除旧的表单数据
                if edit_form_key in st.session_state:
                    del st.session_state[edit_form_key]

            # 初始化session state
            if edit_form_key not in st.session_state:
                st.session_state[edit_form_key] = {}

            with st.form(f"{self.key_prefix}_edit_form_{roster_id}"):
                st.subheader(f"编辑年度参训民兵花名册 - {roster.name}")

                # 基本信息
                st.subheader("📋 基本信息")
                col1, col2, col3 = st.columns(3)

                with col1:
                    name = st.text_input(
                        "姓名*", value=roster.name or "", placeholder="请输入姓名"
                    )
                    name_error_placeholder = st.empty()

                    birth_date = st.date_input(
                        "出生年月",
                        value=roster.birth_date,
                        min_value=date(1900, 1, 1),
                    )

                    gender_options = ["", "男", "女"]
                    gender_index = 0
                    if roster.gender in gender_options:
                        gender_index = gender_options.index(roster.gender)
                    gender = st.selectbox("性别", gender_options, index=gender_index)

                with col2:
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
                    if roster.political_status in political_options:
                        political_index = political_options.index(
                            roster.political_status
                        )
                    political_status = st.selectbox(
                        "政治面貌", political_options, index=political_index
                    )

                    education_options = [
                        "",
                        "小学",
                        "初中",
                        "高中",
                        "中专",
                        "大专",
                        "本科",
                        "硕士",
                        "博士",
                    ]
                    education_index = 0
                    if roster.education_level in education_options:
                        education_index = education_options.index(
                            roster.education_level
                        )
                    education_level = st.selectbox(
                        "文化程度", education_options, index=education_index
                    )

                with col3:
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
                    ]
                    ethnicity_index = 0
                    if roster.ethnicity in ethnicity_options:
                        ethnicity_index = ethnicity_options.index(roster.ethnicity)
                    ethnicity = st.selectbox(
                        "民族", ethnicity_options, index=ethnicity_index
                    )

                    position = st.text_input(
                        "部职别*",
                        value=roster.position or "",
                        placeholder="如：民兵连长、民兵排长等",
                    )
                    position_error_placeholder = st.empty()

                # 身份信息
                st.markdown("---")
                st.subheader("🆔 身份信息")
                col1, col2 = st.columns(2)

                with col1:
                    id_number = st.text_input(
                        "身份证号",
                        value=roster.id_number or "",
                        placeholder="请输入18位身份证号",
                        max_chars=18,
                    )

                with col2:
                    contact_phone = st.text_input(
                        "联系电话",
                        value=roster.contact_phone or "",
                        placeholder="请输入联系电话",
                    )

                # 工作信息
                st.markdown("---")
                st.subheader("📝 工作信息")
                col1, col2 = st.columns(2)

                with col1:
                    work_unit = st.text_input(
                        "工作单位",
                        value=roster.work_unit or "",
                        placeholder="请输入工作单位",
                    )

                    work_position = st.text_input(
                        "工作职务",
                        value=roster.work_position or "",
                        placeholder="请输入在工作单位的职务",
                    )

                with col2:
                    address = st.text_input(
                        "家庭住址",
                        value=roster.address or "",
                        placeholder="请输入家庭住址",
                    )

                    militia_unit = st.text_input(
                        "所属民兵组织",
                        value=roster.militia_unit or "",
                        placeholder="请输入所属民兵组织",
                    )

                # 训练信息
                st.markdown("---")
                st.subheader("🎯 训练信息")
                col1, col2 = st.columns(2)

                with col1:
                    training_year = st.number_input(
                        "训练年度*",
                        min_value=2000,
                        max_value=2100,
                        value=roster.training_year or datetime.now().year,
                        step=1,
                    )
                    training_year_error_placeholder = st.empty()

                    training_unit = st.text_input(
                        "参训单位*",
                        value=roster.training_unit or "",
                        placeholder="请输入参训单位",
                    )
                    training_unit_error_placeholder = st.empty()

                    training_start_date = st.date_input(
                        "训练开始时间",
                        value=roster.training_start_date,
                    )

                with col2:
                    training_location = st.text_input(
                        "组训地点",
                        value=roster.training_location or "",
                        placeholder="请输入组训地点",
                    )

                    training_end_date = st.date_input(
                        "训练结束时间",
                        value=roster.training_end_date,
                    )

                    # 自动计算训练天数
                    training_days = 0
                    if training_start_date and training_end_date:
                        training_days = (
                            training_end_date - training_start_date
                        ).days + 1

                    st.number_input(
                        "训练天数",
                        value=training_days,
                        disabled=True,
                        help="根据训练开始和结束时间自动计算",
                    )

                # 训练详情
                col1, col2 = st.columns(2)

                with col1:
                    training_content = st.text_area(
                        "训练内容",
                        value=roster.training_content or "",
                        placeholder="请输入训练内容",
                        height=100,
                    )

                with col2:
                    training_result_options = ["", "优秀", "良好", "合格", "不合格"]
                    training_result_index = 0
                    if roster.training_result in training_result_options:
                        training_result_index = training_result_options.index(
                            roster.training_result
                        )
                    training_result = st.selectbox(
                        "训练成绩",
                        training_result_options,
                        index=training_result_index,
                    )

                    is_qualified = st.checkbox(
                        "是否合格",
                        value=roster.is_qualified or False,
                    )

                # 其他信息
                col1, col2 = st.columns(2)
                with col1:
                    unit = st.text_input(
                        "所属单位",
                        value=roster.unit_filter or "",
                        placeholder="请输入所属单位",
                    )

                with col2:
                    year = st.number_input(
                        "年度",
                        min_value=2000,
                        max_value=2100,
                        value=roster.year or datetime.now().year,
                        step=1,
                    )

                # 照片上传
                st.subheader("📷 照片上传")
                uploaded_file = st.file_uploader(
                    "选择照片",
                    type=["jpg", "jpeg", "png"],
                    help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
                )

                # 显示当前照片
                if roster.photo and os.path.exists(roster.photo):
                    st.image(roster.photo, caption="当前照片", width=150)

                # 提交按钮
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
                with col2:
                    submitted = st.form_submit_button(
                        "✅ 确认保存", type="primary", use_container_width=True
                    )

                with col4:
                    cancelled = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                if cancelled:
                    # 清理会话状态
                    if dialog_open_key in st.session_state:
                        del st.session_state[dialog_open_key]
                    if edit_form_key in st.session_state:
                        del st.session_state[edit_form_key]
                    st.rerun()

                if submitted:
                    # 验证必填字段
                    errors = []

                    if not name or not name.strip():
                        errors.append("姓名不能为空")
                        name_error_placeholder.error("请输入姓名")

                    if not position or not position.strip():
                        errors.append("部职别不能为空")
                        position_error_placeholder.error("请输入部职别")

                    if not training_unit or not training_unit.strip():
                        errors.append("参训单位不能为空")
                        training_unit_error_placeholder.error("请输入参训单位")

                    if not errors:
                        try:
                            # 构建更新数据
                            update_data = {
                                "name": name.strip(),
                                "position": position.strip(),
                                "id_number": id_number.strip() if id_number else None,
                                "gender": gender if gender else None,
                                "birth_date": birth_date,
                                "ethnicity": ethnicity if ethnicity else None,
                                "political_status": (
                                    political_status if political_status else None
                                ),
                                "education_level": (
                                    education_level if education_level else None
                                ),
                                "work_unit": work_unit.strip() if work_unit else None,
                                "work_position": (
                                    work_position.strip() if work_position else None
                                ),
                                "address": address.strip() if address else None,
                                "contact_phone": (
                                    contact_phone.strip() if contact_phone else None
                                ),
                                "training_year": training_year,
                                "training_unit": training_unit.strip(),
                                "training_start_date": training_start_date,
                                "training_end_date": training_end_date,
                                "training_days": training_days,
                                "training_location": (
                                    training_location.strip()
                                    if training_location
                                    else None
                                ),
                                "training_content": (
                                    training_content.strip()
                                    if training_content
                                    else None
                                ),
                                "training_result": (
                                    training_result if training_result else None
                                ),
                                "is_qualified": is_qualified,
                                "militia_unit": (
                                    militia_unit.strip() if militia_unit else None
                                ),
                                "unit_filter": unit.strip() if unit else None,
                                "year": year,
                            }

                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_uploaded_photo(
                                    uploaded_file, roster.id
                                )
                                if photo_path:
                                    update_data["photo"] = photo_path

                            # 更新记录
                            self.roster_service.update_roster(roster.id, update_data)

                            st.success(f"成功更新年度参训民兵: {name}")
                            st.toast(f"🎉 {name} 更新成功", icon="✅")

                            # 清理会话状态
                            if dialog_open_key in st.session_state:
                                del st.session_state[dialog_open_key]
                            if edit_form_key in st.session_state:
                                del st.session_state[edit_form_key]
                            st.rerun()

                        except Exception as e:
                            st.error(f"更新时发生错误: {str(e)}")
                            st.toast(f"更新失败: {str(e)}", icon="❌")
                    else:
                        st.toast(
                            f"⚠️ 发现 {len(errors)} 个验证错误，请检查表单", icon="⚠️"
                        )

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")


# 创建页面实例
annual_training_roster_page = AnnualTrainingRosterPage()
