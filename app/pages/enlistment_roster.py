"""
应征入伍人员花名册页面 - 严格参考ordinary_militia_roster.py样式
"""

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

from ..models.enlistment_roster import EnlistmentRoster
from ..services.enlistment_roster_service import enlistment_roster_service
from ..utils.chinese_quill_editor import ChineseQuillEditor
from ..utils.key_helpers import mk


class EnlistmentRosterPage:
    """应征入伍人员花名册页面类"""

    def __init__(self):
        self.roster_service = enlistment_roster_service
        # 页面级组件 key 前缀，避免不同标签页冲突
        self.key_prefix = "enlistment_roster"
        # 初始化session state
        if "selected_enlistment_rosters" not in st.session_state:
            st.session_state.selected_enlistment_rosters = []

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
            # 先获取所有数据
            all_rosters = self.roster_service.get_all_rosters()

            # 根据筛选条件生成标题
            county = st.session_state.get("enlistment_roster_county_filter", "")
            town = st.session_state.get("enlistment_roster_town_filter", "")
            village = st.session_state.get("enlistment_roster_village_filter", "")

            title = self.roster_service.get_roster_title(county, town, village)
            st.subheader(f"{title}")  # 添加填写说明
            with st.expander("填写说明", expanded=False):
                st.markdown(
                    """
                **各栏目填写要求：**
                
                * **"民族"栏**填写"汉族""回族"等。
                * **"政治面貌"栏**填写"党员""团员""群众"。
                * **"文化程度"栏**填写"大学""高中""初中"等。
                * **"家庭住址"栏**填写"XX市XX县（区）XX乡镇（街道）XX村（社区）XX号（小区名称）X栋X单元X-X"。
                """
                )

            # 数据表格
            if all_rosters:
                # 应用筛选条件
                filtered_rosters = self._apply_filters(all_rosters)
                self._render_rosters_table(filtered_rosters, len(all_rosters))
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _apply_filters(self, rosters: List[EnlistmentRoster]) -> List[EnlistmentRoster]:
        """应用筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 3, 1.5])

            with col1:
                # 县（区）筛选
                available_counties = [""] + self.roster_service.get_counties()
                selected_county = st.selectbox(
                    "县（区）",
                    options=available_counties,
                    index=0 if reset_filters else None,
                    key=f"{self.key_prefix}_county_filter",
                )

            with col2:
                # 镇（街道）筛选
                if selected_county:
                    available_towns = [""] + self.roster_service.get_towns(
                        selected_county
                    )
                else:
                    available_towns = [""] + self.roster_service.get_towns()

                selected_town = st.selectbox(
                    "镇（街道）",
                    options=available_towns,
                    index=0 if reset_filters else None,
                    key=f"{self.key_prefix}_town_filter",
                )

            with col3:
                # 村（社区）筛选
                if selected_county and selected_town:
                    available_villages = [""] + self.roster_service.get_villages(
                        selected_county, selected_town
                    )
                elif selected_county:
                    available_villages = [""] + self.roster_service.get_villages(
                        selected_county
                    )
                else:
                    available_villages = [""] + self.roster_service.get_villages()

                selected_village = st.selectbox(
                    "村（社区）",
                    options=available_villages,
                    index=0 if reset_filters else None,
                    key=f"{self.key_prefix}_village_filter",
                )

            with col4:
                # 填报时间区间筛选
                fill_col1, fill_col2 = st.columns(2)

                with fill_col1:
                    fill_date_start = st.date_input(
                        "填报时间 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get(
                                "enlistment_roster_fill_date_start"
                            )
                        ),
                        help="选择填报时间起始日期",
                        key=f"{self.key_prefix}_fill_date_start",
                    )

                with fill_col2:
                    fill_date_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("enlistment_roster_fill_date_end")
                        ),
                        help="选择填报时间结束日期",
                        key=f"{self.key_prefix}_fill_date_end",
                    )

            with col5:
                # 重置按钮
                if st.button("🔄 清空筛选", help="清空所有筛选条件"):
                    st.session_state.reset_filters = True
                    st.session_state.selected_enlistment_rosters = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()

        # 应用筛选逻辑
        filtered_rosters = rosters.copy()

        # 地区筛选
        if selected_county and selected_county.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.county == selected_county.strip()
            ]

        if selected_town and selected_town.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.town == selected_town.strip()
            ]

        if selected_village and selected_village.strip():
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.village == selected_village.strip()
            ]

        # 填报时间筛选
        if fill_date_start:
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.fill_date and roster.fill_date >= fill_date_start
            ]

        if fill_date_end:
            filtered_rosters = [
                roster
                for roster in filtered_rosters
                if roster.fill_date and roster.fill_date <= fill_date_end
            ]

        # 显示筛选结果统计
        total_count = len(rosters)
        filtered_count = len(filtered_rosters)

        return filtered_rosters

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
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        with col5:
            if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_empty")):
                st.session_state.reset_filters = True
                st.session_state.selected_enlistment_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总数量", 0)

        st.info('暂无数据，点击"新增"开始录入信息')

    def _render_rosters_table(
        self, rosters: List[EnlistmentRoster], total_count: int = None
    ):
        """渲染花名册表格"""
        if not rosters:
            st.info('暂无数据，点击"新增"开始录入信息')
            return

        if PANDAS_AVAILABLE:
            self._render_pandas_table(rosters)
        else:
            self._render_simple_table(rosters)

        st.markdown("---")

        # 构建操作按钮区域 - 6列统一风格
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])
        with col1:
            if st.button(
                "➕ 新增", type="primary", key=mk(self.key_prefix, "add_btn_table")
            ):
                self._show_add_roster_dialog()

        # 检查是否有选中项
        selected_count = len(st.session_state.selected_enlistment_rosters)

        with col2:
            if st.button(
                "👁️ 查看",
                disabled=selected_count != 1,
                key=mk(self.key_prefix, "view_btn_table"),
            ):
                if selected_count == 1:
                    self._show_view_roster_dialog(
                        st.session_state.selected_enlistment_rosters[0]
                    )

        with col3:
            if st.button(
                "✏️ 编辑",
                disabled=selected_count != 1,
                key=mk(self.key_prefix, "edit_btn_table"),
            ):
                if selected_count == 1:
                    self._show_edit_roster_dialog(
                        st.session_state.selected_enlistment_rosters[0]
                    )

        with col4:
            if st.button(
                "🗑️ 删除",
                disabled=selected_count == 0,
                key=mk(self.key_prefix, "delete_btn_table"),
            ):
                if selected_count > 0:
                    self._show_delete_confirmation()

        with col5:
            if st.button("🔄 重置", key=mk(self.key_prefix, "reset_btn_table")):
                st.session_state.selected_enlistment_rosters = []
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            col6_1, col6_2 = st.columns([1, 1])
            with col6_1:
                filtered_count = len(rosters)
                # total_count 由 _render_rosters_table 传入
                if total_count is not None and total_count != filtered_count:
                    st.metric("筛选", filtered_count, delta=f"共{total_count}")
                else:
                    st.metric("总共", filtered_count)
            with col6_2:
                st.metric("已选中", selected_count)

    def _render_pandas_table(self, rosters: List[EnlistmentRoster]):
        """使用pandas渲染表格"""
        # 构建表格数据
        table_data = []
        for idx, roster in enumerate(rosters):
            # 序号、姓名、性别、民族、身份证号、政治面貌、文化程度、家庭地址、家庭电话、入党年月、备注
            party_join_str = ""
            if roster.party_join_date:
                party_join_str = roster.party_join_date.strftime("%Y年%m月")

            table_data.append(
                {
                    "选择": False,
                    "序号": idx + 1,
                    "姓名": roster.name or "",
                    "性别": roster.gender or "",
                    "民族": roster.ethnicity or "",
                    "身份证号": roster.id_number or "",
                    "政治面貌": roster.political_status or "",
                    "文化程度": roster.education_level or "",
                    "家庭地址": roster.home_address or "",
                    "家庭电话": roster.home_phone or "",
                    "入党年月": party_join_str,
                    "备注": self._clean_html_for_display(roster.remarks, 50),
                    "ID": roster.id,  # 隐藏列，用于选择操作
                }
            )

        df = pd.DataFrame(table_data)

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            disabled=[
                "序号",
                "姓名",
                "性别",
                "民族",
                "身份证号",
                "政治面貌",
                "文化程度",
                "家庭地址",
                "家庭电话",
                "入党年月",
                "备注",
                "ID",
            ],
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择要操作的记录",
                    default=False,
                ),
                "序号": st.column_config.NumberColumn("序号", width="small"),
                "姓名": st.column_config.TextColumn("姓名"),
                "性别": st.column_config.TextColumn("性别", width="small"),
                "民族": st.column_config.TextColumn("民族"),
                "身份证号": st.column_config.TextColumn("身份证号"),
                "政治面貌": st.column_config.TextColumn("政治面貌"),
                "文化程度": st.column_config.TextColumn("文化程度"),
                "家庭地址": st.column_config.TextColumn("家庭地址"),
                "家庭电话": st.column_config.TextColumn("家庭电话"),
                "入党年月": st.column_config.TextColumn("入党年月"),
                "备注": st.column_config.TextColumn("备注"),
                "ID": None,  # 隐藏ID列
            },
            key=f"{self.key_prefix}_table_{st.session_state.get('table_reset_counter', 0)}",
        )

        # 处理选中状态变化
        if edited_df is not None:
            # 获取选中的记录ID
            selected_ids = []
            for idx, row in edited_df.iterrows():
                if row["选择"]:
                    selected_ids.append(row["ID"])

            # 更新session state中的选中记录
            st.session_state.selected_enlistment_rosters = selected_ids

        # 显示选择状态
        if st.session_state.selected_enlistment_rosters:
            selected_count = len(st.session_state.selected_enlistment_rosters)
            selected_names = []
            for roster_id in st.session_state.selected_enlistment_rosters:
                roster = next((r for r in rosters if r.id == roster_id), None)
                if roster:
                    selected_names.append(f"{roster.name}-{roster.village}")
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}")

    def _render_simple_table(self, rosters: List[EnlistmentRoster]):
        """简单表格渲染（无pandas）"""
        st.write("注意：当前环境未安装pandas，使用简单表格显示")

        for idx, roster in enumerate(rosters):
            party_join_str = ""
            if roster.party_join_date:
                party_join_str = roster.party_join_date.strftime("%Y年%m月")

            with st.expander(
                f"{roster.serial_number or idx+1}. {roster.name} - {roster.gender or '未知性别'}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**民族**: {roster.ethnicity or '未填写'}")
                    st.write(f"**身份证号**: {roster.id_number or '未填写'}")
                    st.write(f"**政治面貌**: {roster.political_status or '未填写'}")
                    st.write(f"**文化程度**: {roster.education_level or '未填写'}")
                    st.write(f"**家庭电话**: {roster.home_phone or '未填写'}")
                with col2:
                    st.write(f"**家庭地址**: {roster.home_address or '未填写'}")
                    st.write(f"**入党年月**: {party_join_str or '未填写'}")
                    if roster.remarks:
                        clean_remarks = self._clean_html_for_display(
                            roster.remarks, 100
                        )
                        st.write(f"**备注**: {clean_remarks}")

                # 操作按钮
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                with col_btn1:
                    if st.button(f"查看_{roster.id}", key=f"view_{roster.id}"):
                        self._show_view_roster_dialog(roster.id)
                with col_btn2:
                    if st.button(f"编辑_{roster.id}", key=f"edit_{roster.id}"):
                        self._show_edit_roster_dialog(roster.id)
                with col_btn3:
                    if st.button(f"删除_{roster.id}", key=f"delete_{roster.id}"):
                        self._show_single_delete_confirmation(roster.id)

    @st.dialog("新增应征入伍人员", width="large")
    def _show_add_roster_dialog(self):
        """显示新增花名册对话框"""
        try:
            # 应用中文富文本编辑器样式
            ChineseQuillEditor.apply_chinese_styles()

            with st.form(f"{self.key_prefix}_add_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input("姓名 *", placeholder="请输入姓名")
                    name_error_placeholder = st.empty()  # 错误占位符

                    gender = st.selectbox("性别", ["", "男", "女"])
                    ethnicity = st.selectbox(
                        "民族",
                        [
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
                        ],
                    )
                    id_number = st.text_input(
                        "身份证号 *", placeholder="请输入18位身份证号"
                    )
                    id_number_error_placeholder = st.empty()  # 错误占位符

                with col2:
                    political_status = st.selectbox(
                        "政治面貌",
                        [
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
                        ],
                    )
                    education_level = st.selectbox(
                        "文化程度",
                        [
                            "",
                            "小学",
                            "初中",
                            "高中",
                            "中专",
                            "大专",
                            "本科",
                            "硕士",
                            "博士",
                        ],
                    )
                    birth_date = st.date_input(
                        "出生年月", value=None, help="请选择出生日期"
                    )
                    party_join_date = st.date_input(
                        "入党年月", value=None, help="请选择入党日期（非党员可不填）"
                    )

                # 联系信息
                st.subheader("联系信息")
                col3, col4 = st.columns(2)

                with col3:
                    home_address = st.text_area(
                        "家庭地址", placeholder="请输入家庭地址"
                    )
                    home_phone = st.text_input("家庭电话", placeholder="请输入家庭电话")

                with col4:
                    contact_phone = st.text_input(
                        "联系电话", placeholder="请输入联系电话"
                    )
                    email = st.text_input("电子邮箱", placeholder="请输入电子邮箱")

                # 工作信息
                st.subheader("工作信息")
                col5, col6 = st.columns(2)

                with col5:
                    work_unit = st.text_input("工作单位", placeholder="请输入工作单位")
                    work_position = st.text_input(
                        "工作职务", placeholder="请输入工作职务"
                    )

                with col6:
                    emergency_contact = st.text_input(
                        "紧急联系人", placeholder="请输入紧急联系人"
                    )
                    emergency_phone = st.text_input(
                        "紧急联系电话", placeholder="请输入紧急联系电话"
                    )

                # 应征信息
                st.subheader("应征信息")
                col7, col8 = st.columns(2)

                with col7:
                    enlistment_intention = st.selectbox(
                        "入伍意愿",
                        ["", "非常愿意", "愿意", "一般", "不太愿意", "不愿意"],
                    )
                    preferred_service = st.selectbox(
                        "意向兵种",
                        [
                            "",
                            "陆军",
                            "海军",
                            "空军",
                            "火箭军",
                            "战略支援部队",
                            "武警部队",
                        ],
                    )

                with col8:
                    physical_condition = st.selectbox(
                        "身体状况", ["", "优秀", "良好", "一般", "较差"]
                    )
                    uploaded_file = st.file_uploader(
                        "上传照片", type=["jpg", "jpeg", "png"]
                    )

                # 特长技能
                st.subheader("特长技能")
                special_skills = st.text_area("特长技能", placeholder="请输入特长技能")

                # 管理信息
                st.subheader("管理信息")
                col9, col10 = st.columns(2)

                with col9:
                    county = st.text_input("县（区） *", placeholder="请输入县（区）")
                    county_error_placeholder = st.empty()  # 错误占位符
                    town = st.text_input("镇（街道） *", placeholder="请输入镇（街道）")
                    town_error_placeholder = st.empty()  # 错误占位符

                with col10:
                    village = st.text_input(
                        "村（社区） *", placeholder="请输入村（社区）"
                    )
                    village_error_placeholder = st.empty()  # 错误占位符
                    fill_date = st.date_input("填报时间", value=datetime.now().date())

                # 备注（富文本编辑器）
                st.subheader("备注")
                remarks = ChineseQuillEditor.render_editor(
                    key=f"{self.key_prefix}_add_remarks",
                    placeholder="请输入备注信息",
                    value="",
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    submit_clicked = st.form_submit_button(
                        "保存", type="primary", use_container_width=True
                    )
                with col_submit2:
                    cancel_clicked = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                # 处理表单提交
                if submit_clicked:
                    # 验证数据
                    roster_data = {
                        "name": name,
                        "gender": gender,
                        "ethnicity": ethnicity,
                        "id_number": id_number,
                        "political_status": political_status,
                        "education_level": education_level,
                        "birth_date": birth_date,
                        "party_join_date": party_join_date,
                        "home_address": home_address,
                        "home_phone": home_phone,
                        "contact_phone": contact_phone,
                        "email": email,
                        "work_unit": work_unit,
                        "work_position": work_position,
                        "emergency_contact": emergency_contact,
                        "emergency_phone": emergency_phone,
                        "enlistment_intention": enlistment_intention,
                        "preferred_service": preferred_service,
                        "physical_condition": physical_condition,
                        "special_skills": special_skills,
                        "county": county,
                        "town": town,
                        "village": village,
                        "fill_date": fill_date,
                        "remarks": remarks,
                    }

                    # 验证数据
                    errors = self.roster_service.validate_roster_data(roster_data)

                    if errors:
                        # 显示错误信息
                        error_count = len(errors)
                        st.toast(f"❌ 数据验证失败，共 {error_count} 个错误", icon="❌")

                        # 显示具体错误
                        if "姓名不能为空" in errors:
                            name_error_placeholder.error("姓名不能为空")
                        if any("身份证号" in error for error in errors):
                            id_error = next((e for e in errors if "身份证号" in e), "")
                            id_number_error_placeholder.error(id_error)
                        if "县（区）不能为空" in errors:
                            county_error_placeholder.error("县（区）不能为空")
                        if "镇（街道）不能为空" in errors:
                            town_error_placeholder.error("镇（街道）不能为空")
                        if "村（社区）不能为空" in errors:
                            village_error_placeholder.error("村（社区）不能为空")
                    else:
                        try:
                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_photo(
                                    uploaded_file, name
                                )
                                roster_data["photo"] = photo_path

                            # 保存数据
                            self.roster_service.create_roster(roster_data)
                            st.toast("✅ 应征入伍人员添加成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 保存失败：{str(e)}", icon="❌")

                elif cancel_clicked:
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("查看应征入伍人员信息", width="large")
    def _show_view_roster_dialog(self, roster_id: int):
        """显示查看花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("姓名", value=roster.name or "", disabled=True)
                st.text_input("性别", value=roster.gender or "", disabled=True)
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)

            with col2:
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )
                st.text_input(
                    "文化程度", value=roster.education_level or "", disabled=True
                )
                if roster.birth_date:
                    st.date_input("出生年月", value=roster.birth_date, disabled=True)
                else:
                    st.text_input("出生年月", value="", disabled=True)
                if roster.party_join_date:
                    st.date_input(
                        "入党年月", value=roster.party_join_date, disabled=True
                    )
                else:
                    st.text_input("入党年月", value="", disabled=True)

            # 联系信息
            st.subheader("联系信息")
            col3, col4 = st.columns(2)

            with col3:
                st.text_area("家庭地址", value=roster.home_address or "", disabled=True)
                st.text_input("家庭电话", value=roster.home_phone or "", disabled=True)

            with col4:
                st.text_input(
                    "联系电话", value=roster.contact_phone or "", disabled=True
                )
                st.text_input("电子邮箱", value=roster.email or "", disabled=True)

            # 工作信息
            st.subheader("工作信息")
            col5, col6 = st.columns(2)

            with col5:
                st.text_input("工作单位", value=roster.work_unit or "", disabled=True)
                st.text_input(
                    "工作职务", value=roster.work_position or "", disabled=True
                )

            with col6:
                st.text_input(
                    "紧急联系人", value=roster.emergency_contact or "", disabled=True
                )
                st.text_input(
                    "紧急联系电话", value=roster.emergency_phone or "", disabled=True
                )

            # 应征信息
            st.subheader("应征信息")
            col7, col8 = st.columns(2)

            with col7:
                st.text_input(
                    "入伍意愿", value=roster.enlistment_intention or "", disabled=True
                )
                st.text_input(
                    "意向兵种", value=roster.preferred_service or "", disabled=True
                )

            with col8:
                st.text_input(
                    "身体状况", value=roster.physical_condition or "", disabled=True
                )
                # 显示照片
                if roster.photo and os.path.exists(roster.photo):
                    st.image(roster.photo, caption="个人照片", width=200)
                else:
                    st.text("暂无照片")

            # 特长技能
            st.subheader("特长技能")
            st.text_area("特长技能", value=roster.special_skills or "", disabled=True)

            # 管理信息
            st.subheader("管理信息")
            col9, col10 = st.columns(2)

            with col9:
                st.text_input("县（区）", value=roster.county or "", disabled=True)
                st.text_input("镇（街道）", value=roster.town or "", disabled=True)

            with col10:
                st.text_input("村（社区）", value=roster.village or "", disabled=True)
                if roster.fill_date:
                    st.date_input("填报时间", value=roster.fill_date, disabled=True)
                else:
                    st.text_input("填报时间", value="", disabled=True)

            # 备注
            st.subheader("备注")
            if roster.remarks:
                st.markdown(roster.remarks, unsafe_allow_html=True)
            else:
                st.text("无备注")

            if st.button("❌ 取消", use_container_width=True):
                st.rerun()

        except Exception as e:
            st.error(f"查看时发生错误: {str(e)}")

    @st.dialog("编辑应征入伍人员信息", width="large")
    def _show_edit_roster_dialog(self, roster_id: int):
        """显示编辑花名册对话框"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("记录不存在")
                return

            # 应用中文富文本编辑器样式
            ChineseQuillEditor.apply_chinese_styles()

            with st.form("edit_enlistment_roster_form"):
                # 基本信息
                st.subheader("基本信息")
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "姓名 *", value=roster.name or "", placeholder="请输入姓名"
                    )
                    name_error_placeholder = st.empty()

                    gender = st.selectbox(
                        "性别",
                        ["", "男", "女"],
                        index=(
                            ["", "男", "女"].index(roster.gender)
                            if roster.gender in ["", "男", "女"]
                            else 0
                        ),
                    )

                    ethnicities = [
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
                    ethnicity = st.selectbox(
                        "民族",
                        ethnicities,
                        index=(
                            ethnicities.index(roster.ethnicity)
                            if roster.ethnicity in ethnicities
                            else 0
                        ),
                    )

                    id_number = st.text_input(
                        "身份证号 *",
                        value=roster.id_number or "",
                        placeholder="请输入18位身份证号",
                    )
                    id_number_error_placeholder = st.empty()

                with col2:
                    political_statuses = [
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
                    political_status = st.selectbox(
                        "政治面貌",
                        political_statuses,
                        index=(
                            political_statuses.index(roster.political_status)
                            if roster.political_status in political_statuses
                            else 0
                        ),
                    )

                    education_levels = [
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
                    education_level = st.selectbox(
                        "文化程度",
                        education_levels,
                        index=(
                            education_levels.index(roster.education_level)
                            if roster.education_level in education_levels
                            else 0
                        ),
                    )

                    birth_date = st.date_input(
                        "出生年月", value=roster.birth_date, help="请选择出生日期"
                    )
                    party_join_date = st.date_input(
                        "入党年月",
                        value=roster.party_join_date,
                        help="请选择入党日期（非党员可不填）",
                    )

                # 联系信息
                st.subheader("联系信息")
                col3, col4 = st.columns(2)

                with col3:
                    home_address = st.text_area(
                        "家庭地址",
                        value=roster.home_address or "",
                        placeholder="请输入家庭地址",
                    )
                    home_phone = st.text_input(
                        "家庭电话",
                        value=roster.home_phone or "",
                        placeholder="请输入家庭电话",
                    )

                with col4:
                    contact_phone = st.text_input(
                        "联系电话",
                        value=roster.contact_phone or "",
                        placeholder="请输入联系电话",
                    )
                    email = st.text_input(
                        "电子邮箱",
                        value=roster.email or "",
                        placeholder="请输入电子邮箱",
                    )

                # 工作信息
                st.subheader("工作信息")
                col5, col6 = st.columns(2)

                with col5:
                    work_unit = st.text_input(
                        "工作单位",
                        value=roster.work_unit or "",
                        placeholder="请输入工作单位",
                    )
                    work_position = st.text_input(
                        "工作职务",
                        value=roster.work_position or "",
                        placeholder="请输入工作职务",
                    )

                with col6:
                    emergency_contact = st.text_input(
                        "紧急联系人",
                        value=roster.emergency_contact or "",
                        placeholder="请输入紧急联系人",
                    )
                    emergency_phone = st.text_input(
                        "紧急联系电话",
                        value=roster.emergency_phone or "",
                        placeholder="请输入紧急联系电话",
                    )

                # 应征信息
                st.subheader("应征信息")
                col7, col8 = st.columns(2)

                with col7:
                    intentions = ["", "非常愿意", "愿意", "一般", "不太愿意", "不愿意"]
                    enlistment_intention = st.selectbox(
                        "入伍意愿",
                        intentions,
                        index=(
                            intentions.index(roster.enlistment_intention)
                            if roster.enlistment_intention in intentions
                            else 0
                        ),
                    )

                    services = [
                        "",
                        "陆军",
                        "海军",
                        "空军",
                        "火箭军",
                        "战略支援部队",
                        "武警部队",
                    ]
                    preferred_service = st.selectbox(
                        "意向兵种",
                        services,
                        index=(
                            services.index(roster.preferred_service)
                            if roster.preferred_service in services
                            else 0
                        ),
                    )

                with col8:
                    conditions = ["", "优秀", "良好", "一般", "较差"]
                    physical_condition = st.selectbox(
                        "身体状况",
                        conditions,
                        index=(
                            conditions.index(roster.physical_condition)
                            if roster.physical_condition in conditions
                            else 0
                        ),
                    )

                    uploaded_file = st.file_uploader(
                        "上传照片", type=["jpg", "jpeg", "png"]
                    )
                    if roster.photo and os.path.exists(roster.photo):
                        st.image(roster.photo, caption="当前照片", width=150)

                # 特长技能
                st.subheader("特长技能")
                special_skills = st.text_area(
                    "特长技能",
                    value=roster.special_skills or "",
                    placeholder="请输入特长技能",
                )

                # 管理信息
                st.subheader("管理信息")
                col9, col10 = st.columns(2)

                with col9:
                    county = st.text_input(
                        "县（区） *",
                        value=roster.county or "",
                        placeholder="请输入县（区）",
                    )
                    county_error_placeholder = st.empty()
                    town = st.text_input(
                        "镇（街道） *",
                        value=roster.town or "",
                        placeholder="请输入镇（街道）",
                    )
                    town_error_placeholder = st.empty()

                with col10:
                    village = st.text_input(
                        "村（社区） *",
                        value=roster.village or "",
                        placeholder="请输入村（社区）",
                    )
                    village_error_placeholder = st.empty()
                    fill_date = st.date_input(
                        "填报时间", value=roster.fill_date or datetime.now().date()
                    )

                # 备注（富文本编辑器）
                st.subheader("备注")
                remarks = ChineseQuillEditor.render_editor(
                    key="edit_enlistment_remarks",
                    placeholder="请输入备注信息",
                    value=roster.remarks or "",
                )

                # 提交按钮
                col_submit1, col_submit2 = st.columns([1, 1])
                with col_submit1:
                    submit_clicked = st.form_submit_button(
                        "✅ 保存", type="primary", use_container_width=True
                    )
                with col_submit2:
                    cancel_clicked = st.form_submit_button(
                        "❌ 取消", use_container_width=True
                    )

                # 处理表单提交
                if submit_clicked:
                    # 验证数据
                    roster_data = {
                        "name": name,
                        "gender": gender,
                        "ethnicity": ethnicity,
                        "id_number": id_number,
                        "political_status": political_status,
                        "education_level": education_level,
                        "birth_date": birth_date,
                        "party_join_date": party_join_date,
                        "home_address": home_address,
                        "home_phone": home_phone,
                        "contact_phone": contact_phone,
                        "email": email,
                        "work_unit": work_unit,
                        "work_position": work_position,
                        "emergency_contact": emergency_contact,
                        "emergency_phone": emergency_phone,
                        "enlistment_intention": enlistment_intention,
                        "preferred_service": preferred_service,
                        "physical_condition": physical_condition,
                        "special_skills": special_skills,
                        "county": county,
                        "town": town,
                        "village": village,
                        "fill_date": fill_date,
                        "remarks": remarks,
                    }

                    # 验证数据
                    errors = self.roster_service.validate_roster_data(
                        roster_data, exclude_id=roster_id
                    )

                    if errors:
                        # 显示错误信息
                        error_count = len(errors)
                        st.toast(f"❌ 数据验证失败，共 {error_count} 个错误", icon="❌")

                        # 显示具体错误
                        if "姓名不能为空" in errors:
                            name_error_placeholder.error("姓名不能为空")
                        if any("身份证号" in error for error in errors):
                            id_error = next((e for e in errors if "身份证号" in e), "")
                            id_number_error_placeholder.error(id_error)
                        if "县（区）不能为空" in errors:
                            county_error_placeholder.error("县（区）不能为空")
                        if "镇（街道）不能为空" in errors:
                            town_error_placeholder.error("镇（街道）不能为空")
                        if "村（社区）不能为空" in errors:
                            village_error_placeholder.error("村（社区）不能为空")
                    else:
                        try:
                            # 处理照片上传
                            if uploaded_file:
                                photo_path = self.roster_service.save_photo(
                                    uploaded_file, name
                                )
                                roster_data["photo"] = photo_path

                            # 更新数据
                            self.roster_service.update_roster(roster_id, roster_data)
                            st.toast("✅ 应征入伍人员信息更新成功！", icon="✅")
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()

                        except Exception as e:
                            st.toast(f"❌ 更新失败：{str(e)}", icon="❌")

                elif cancel_clicked:
                    st.rerun()

        except Exception as e:
            st.error(f"显示对话框时发生错误: {str(e)}")

    @st.dialog("确认删除")
    def _show_delete_confirmation(self):
        """显示删除确认对话框"""
        selected_count = len(st.session_state.selected_enlistment_rosters)
        st.warning(f"确定要删除选中的 {selected_count} 条记录吗？此操作不可撤销！")

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("确认删除", type="primary"):
                try:
                    deleted_count = self.roster_service.delete_rosters(
                        st.session_state.selected_enlistment_rosters
                    )
                    st.toast(f"✅ 已成功删除 {deleted_count} 条记录", icon="✅")
                    st.session_state.selected_enlistment_rosters = []
                    st.session_state.table_reset_counter = (
                        st.session_state.get("table_reset_counter", 0) + 1
                    )
                    st.rerun()
                except Exception as e:
                    st.toast(f"❌ 删除失败：{str(e)}", icon="❌")

        with col2:
            if st.button("❌ 取消"):
                st.rerun()

    @st.dialog("确认删除")
    def _show_single_delete_confirmation(self, roster_id: int):
        """显示单条记录删除确认对话框"""
        roster = self.roster_service.get_roster_by_id(roster_id)
        if roster:
            st.warning(f"确定要删除 {roster.name} 的记录吗？此操作不可撤销！")
        else:
            st.error("记录不存在")
            return

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("确认删除", type="primary"):
                try:
                    success = self.roster_service.delete_roster(roster_id)
                    if success:
                        st.toast(f"✅ 已成功删除 {roster.name} 的记录", icon="✅")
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


# 创建页面实例
enlistment_roster_page = EnlistmentRosterPage()
