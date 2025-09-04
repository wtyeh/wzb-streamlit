"""
民兵干部花名册页面
"""
import csv
import io
import os
from datetime import datetime, date
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.militia_officer_roster import MilitiaOfficerRoster
from ..services.militia_officer_roster_service import militia_officer_roster_service


class MilitiaOfficerRosterPage:
    """民兵干部花名册页面类"""
    
    def __init__(self):
        self.roster_service = militia_officer_roster_service
    
    def render(self):
        """渲染页面"""
        st.header("📋 民兵干部花名册")
        st.caption("民兵干部详细信息管理和统计")
        
        # 筛选器
        self._render_filters()
        
        # 统计信息
        self._render_statistics()
        
        # 操作按钮
        self._render_actions()
        
        # 表格
        self._render_table()
    
    def _render_filters(self):
        """渲染筛选器"""
        st.subheader("🔍 筛选条件")
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            # 年度筛选
            available_years = self.roster_service.get_available_years()
            selected_year = st.selectbox(
                "年度",
                options=available_years,
                index=0 if available_years else None,
                key="militia_officer_roster_year_filter"
            )
        
        with col2:
            # 单位筛选
            available_units = self.roster_service.get_available_units()
            selected_unit = st.selectbox(
                "单位",
                options=available_units,
                index=0 if available_units else None,
                key="militia_officer_roster_unit_filter"
            )
        
        with col3:
            st.write("")  # 占位
            if st.button("🔄 刷新数据", use_container_width=True):
                st.rerun()
    
    def _render_statistics(self):
        """渲染统计信息"""
        year = st.session_state.get('militia_officer_roster_year_filter')
        unit = st.session_state.get('militia_officer_roster_unit_filter')
        
        stats = self.roster_service.get_statistics(year, unit)
        
        st.subheader("📊 统计信息")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("花名册总数", stats['total_rosters'])
        
        with col2:
            gender_count = len([k for k, v in stats['gender_stats'].items() if k != '未知'])
            st.metric("性别类别", gender_count)
        
        with col3:
            political_count = len([k for k, v in stats['political_stats'].items() if k != '未知'])
            st.metric("政治面貌类别", political_count)
        
        with col4:
            education_count = len([k for k, v in stats['education_stats'].items() if k != '未知'])
            st.metric("文化程度类别", education_count)
        
        # 详细统计
        if stats['total_rosters'] > 0:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if stats['gender_stats']:
                    st.write("**性别分布：**")
                    for gender, count in stats['gender_stats'].items():
                        st.write(f"• {gender}: {count}人")
            
            with col2:
                if stats['political_stats']:
                    st.write("**政治面貌：**")
                    for status, count in stats['political_stats'].items():
                        st.write(f"• {status}: {count}人")
            
            with col3:
                if stats['education_stats']:
                    st.write("**文化程度：**")
                    for level, count in stats['education_stats'].items():
                        st.write(f"• {level}: {count}人")
            
            with col4:
                if stats['ethnicity_stats']:
                    st.write("**民族分布：**")
                    for ethnicity, count in stats['ethnicity_stats'].items():
                        st.write(f"• {ethnicity}: {count}人")
    
    def _render_actions(self):
        """渲染操作按钮"""
        st.subheader("⚡ 快速操作")
        
        # 第一行操作按钮
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("➕ 新增干部花名册", use_container_width=True):
                self._show_add_roster_dialog()
        
        with col2:
            if st.button("📊 生成统计报告", use_container_width=True):
                self._generate_statistics_report()
        
        with col3:
            if st.button("📤 导出Excel", use_container_width=True):
                self._export_to_excel()
        
        with col4:
            if st.button("🗑️ 清空筛选结果", use_container_width=True):
                self._clear_filtered_data()
    
    def _render_table(self):
        """渲染表格"""
        year = st.session_state.get('militia_officer_roster_year_filter')
        unit = st.session_state.get('militia_officer_roster_unit_filter')
        
        rosters = self.roster_service.get_rosters_by_filters(year, unit)
        
        if not rosters:
            st.info("暂无民兵干部花名册数据。请点击'新增干部花名册'添加记录。")
            return
        
        st.subheader(f"📋 民兵干部花名册表格 ({len(rosters)}条记录)")
        
        if PANDAS_AVAILABLE:
            self._render_table_with_pandas(rosters)
        else:
            self._render_simple_table(rosters)
    
    def _render_table_with_pandas(self, rosters: List[MilitiaOfficerRoster]):
        """使用pandas实现可编辑表格（严格参考基干民兵花名册）"""
        # 转换数据为DataFrame
        df_data = []
        for i, roster in enumerate(rosters, 1):
            df_data.append({
                '选择': False,  # 添加选择列
                '序号': roster.serial_number or i,
                '姓名': roster.name or '',
                '担任民兵干部职别': roster.position or '',
                '性别': roster.gender or '',
                '出生年月': roster.birth_date.strftime('%Y-%m-%d') if roster.birth_date else '',
                '民族': roster.ethnicity or '',
                '政治面貌': roster.political_status or '',
                '文化程度': roster.education_level or '',
                '工作单位及职别': f"{roster.work_unit or ''} {roster.work_position or ''}".strip(),
                '家庭住址': roster.address or '',
                '联系电话': roster.contact_phone or '',
                'ID': roster.id  # 隐藏列，用于操作
            })
        
        if not df_data:
            st.warning("暂无数据")
            return
        
        df = pd.DataFrame(df_data)
        
        # 为data_editor创建一个唯一的key
        editor_key = f"militia_officer_roster_table_{st.session_state.get('table_reset_counter', 0)}"

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df[
                [
                    "选择",
                    "序号", 
                    "姓名",
                    "担任民兵干部职别",
                    "性别",
                    "出生年月",
                    "民族",
                    "政治面貌", 
                    "文化程度",
                    "工作单位及职别",
                    "家庭住址",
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
                    help="民兵干部姓名",
                    disabled=True,
                ),
                "担任民兵干部职别": st.column_config.TextColumn(
                    "担任民兵干部职别",
                    help="担任民兵干部职别",
                    disabled=True,
                ),
                "性别": st.column_config.TextColumn(
                    "性别",
                    help="性别",
                    disabled=True,
                ),
                "出生年月": st.column_config.TextColumn(
                    "出生年月",
                    help="出生年月",
                    disabled=True,
                ),
                "民族": st.column_config.TextColumn(
                    "民族",
                    help="民族",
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
                "工作单位及职别": st.column_config.TextColumn(
                    "工作单位及职别",
                    help="工作单位及职别",
                    disabled=True,
                ),
                "家庭住址": st.column_config.TextColumn(
                    "家庭住址",
                    help="家庭住址",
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
                "担任民兵干部职别",
                "性别",
                "出生年月",
                "民族",
                "政治面貌",
                "文化程度", 
                "工作单位及职别",
                "家庭住址",
                "联系电话",
            ],
        )

        # 获取选中的行
        selected_indices = [
            i for i, selected in enumerate(edited_df["选择"]) if selected
        ]
        selected_rosters = [rosters[i] for i in selected_indices if i < len(rosters)]

        # 操作按钮
        if selected_rosters:
            st.subheader("🔧 选中记录操作")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("�️ 查看详情", use_container_width=True):
                    if len(selected_rosters) == 1:
                        self._show_view_dialog(selected_rosters[0].id)
                    else:
                        st.warning("请选择一条记录进行查看")
            
            with col2:
                if st.button("✏️ 编辑", use_container_width=True):
                    if len(selected_rosters) == 1:
                        self._show_edit_dialog(selected_rosters[0].id)
                    else:
                        st.warning("请选择一条记录进行编辑")
            
            with col3:
                if st.button("🗑️ 删除", use_container_width=True, type="primary"):
                    if selected_rosters:
                        st.session_state.delete_selected_rosters = selected_rosters
                        self._show_delete_selected_dialog()
                    else:
                        st.warning("请选择要删除的记录")
            
            with col4:
                if st.button("� 重置选择", use_container_width=True):
                    # 重置表格选择
                    st.session_state.table_reset_counter = st.session_state.get('table_reset_counter', 0) + 1
                    st.rerun()
        else:
            st.info("💡 勾选表格左侧复选框可以进行批量操作")
    
    def _render_simple_table(self, rosters: List[MilitiaOfficerRoster]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")
        
        # 表头
        cols = st.columns([1, 2, 3, 1, 2, 1, 2, 2, 3, 3, 2])
        headers = ["序号", "姓名", "担任民兵干部职别", "性别", "出生年月", "民族", 
                  "政治面貌", "文化程度", "工作单位及职别", "家庭住址", "联系电话"]
        
        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")
        
        st.divider()
        
        # 显示表格数据
        for i, roster in enumerate(rosters, 1):
            with st.container():
                cols = st.columns([1, 2, 3, 1, 2, 1, 2, 2, 3, 3, 2])
                
                cols[0].write(f"**{roster.serial_number or i}**")
                cols[1].write(roster.name or '')
                cols[2].write(roster.position or '')
                cols[3].write(roster.gender or '')
                cols[4].write(roster.birth_date.strftime('%Y-%m-%d') if roster.birth_date else '')
                cols[5].write(roster.ethnicity or '')
                cols[6].write(roster.political_status or '')
                cols[7].write(roster.education_level or '')
                cols[8].write(f"{roster.work_unit or ''} {roster.work_position or ''}".strip())
                cols[9].write(roster.address or '')
                cols[10].write(roster.contact_phone or '')
                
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
                            st.session_state.delete_selected_rosters = [roster]
                            self._show_delete_selected_dialog()
        
        st.divider()
    
    @st.dialog("新增民兵干部花名册", width="large")
    def _show_add_roster_dialog(self):
        """显示新增花名册对话框（严格参考基干民兵花名册）"""
        # 初始化表单数据
        if "add_militia_officer_roster_form_data" not in st.session_state:
            st.session_state.add_militia_officer_roster_form_data = {}

        with st.form("add_militia_officer_roster_form", clear_on_submit=False):
            st.subheader("新增民兵干部花名册")
            
            # 基本信息
            st.subheader("📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                # 姓名字段
                name = st.text_input(
                    "姓名*",
                    value=st.session_state.add_militia_officer_roster_form_data.get("name", ""),
                    placeholder="请输入姓名",
                )
                name_error_placeholder = st.empty()  # 错误占位符

                birth_date = st.date_input(
                    "出生年月",
                    value=st.session_state.add_militia_officer_roster_form_data.get("birth_date", None),
                    min_value=date(1900, 1, 1),
                )
                
                gender_options = ["", "男", "女"]
                gender_index = 0
                if st.session_state.add_militia_officer_roster_form_data.get("gender") in gender_options:
                    gender_index = gender_options.index(
                        st.session_state.add_militia_officer_roster_form_data.get("gender")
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
                    st.session_state.add_militia_officer_roster_form_data.get("political_status")
                    in political_options
                ):
                    political_index = political_options.index(
                        st.session_state.add_militia_officer_roster_form_data.get("political_status")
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
                    st.session_state.add_militia_officer_roster_form_data.get("education_level")
                    in education_options
                ):
                    education_index = education_options.index(
                        st.session_state.add_militia_officer_roster_form_data.get("education_level")
                    )
                education_level = st.selectbox(
                    "文化程度",
                    education_options,
                    index=education_index,
                )
                
                # 身份证号字段
                id_number = st.text_input(
                    "身份证号",
                    value=st.session_state.add_militia_officer_roster_form_data.get("id_number", ""),
                    placeholder="请输入身份证号",
                )
                id_number_error_placeholder = st.empty()  # 错误占位符

            with col3:
                # 民族字段
                ethnicity = st.text_input(
                    "民族",
                    value=st.session_state.add_militia_officer_roster_form_data.get("ethnicity", ""),
                    placeholder="请输入民族",
                )
                
                # 联系方式字段
                contact_phone = st.text_input(
                    "联系电话",
                    value=st.session_state.add_militia_officer_roster_form_data.get("contact_phone", ""),
                    placeholder="请输入联系电话",
                )
                contact_phone_error_placeholder = st.empty()  # 错误占位符

                address = st.text_area(
                    "家庭住址",
                    value=st.session_state.add_militia_officer_roster_form_data.get("address", ""),
                    placeholder="请输入家庭住址",
                    height=100,
                )

            # 干部职务信息
            st.subheader("🎖️ 干部职务信息")
            col4, col5, col6 = st.columns(3)

            with col4:
                position_options = [
                    "",
                    "民兵连长",
                    "民兵副连长", 
                    "民兵排长",
                    "民兵副排长",
                    "民兵班长",
                    "民兵副班长",
                    "民兵政治指导员",
                    "民兵政治教导员",
                ]
                position_index = 0
                if st.session_state.add_militia_officer_roster_form_data.get("position") in position_options:
                    position_index = position_options.index(
                        st.session_state.add_militia_officer_roster_form_data.get("position")
                    )
                position = st.selectbox(
                    "担任民兵干部职别",
                    position_options,
                    index=position_index,
                )
                
                work_unit = st.text_input(
                    "工作单位",
                    value=st.session_state.add_militia_officer_roster_form_data.get("work_unit", ""),
                    placeholder="请输入工作单位",
                )

            with col5:
                work_position = st.text_input(
                    "工作职别",
                    value=st.session_state.add_militia_officer_roster_form_data.get("work_position", ""),
                    placeholder="请输入工作职别",
                )
                
                year = st.number_input(
                    "年度",
                    value=st.session_state.add_militia_officer_roster_form_data.get("year", datetime.now().year),
                    min_value=2000,
                    max_value=2100,
                    step=1,
                )

            with col6:
                unit_filter = st.text_input(
                    "单位",
                    value=st.session_state.add_militia_officer_roster_form_data.get("unit_filter", ""),
                    placeholder="请输入单位",
                )
                
                email = st.text_input(
                    "电子邮箱",
                    value=st.session_state.add_militia_officer_roster_form_data.get("email", ""),
                    placeholder="请输入电子邮箱",
                )

            # 详细信息
            st.subheader("📝 详细信息")
            col7, col8 = st.columns(2)
            
            with col7:
                emergency_contact = st.text_input(
                    "紧急联系人",
                    value=st.session_state.add_militia_officer_roster_form_data.get("emergency_contact", ""),
                    placeholder="请输入紧急联系人",
                )
            
            with col8:
                emergency_phone = st.text_input(
                    "紧急联系电话",
                    value=st.session_state.add_militia_officer_roster_form_data.get("emergency_phone", ""),
                    placeholder="请输入紧急联系电话",
                )

            remarks = st.text_area(
                "备注",
                value=st.session_state.add_militia_officer_roster_form_data.get("remarks", ""),
                placeholder="请输入备注信息",
                height=80,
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
            with col3:
                submitted = st.form_submit_button("✅ 确认添加", use_container_width=True)
            
            if submitted:
                # 保存表单数据到session state
                st.session_state.add_militia_officer_roster_form_data = {
                    "name": name,
                    "birth_date": birth_date,
                    "gender": gender,
                    "political_status": political_status,
                    "education_level": education_level,
                    "id_number": id_number,
                    "ethnicity": ethnicity,
                    "contact_phone": contact_phone,
                    "address": address,
                    "position": position,
                    "work_unit": work_unit,
                    "work_position": work_position,
                    "year": year,
                    "unit_filter": unit_filter,
                    "email": email,
                    "emergency_contact": emergency_contact,
                    "emergency_phone": emergency_phone,
                    "remarks": remarks,
                }

                # 验证和处理错误
                errors = {}
                
                # 姓名验证
                if not name or not name.strip():
                    errors["name"] = "请填写姓名"
                elif len(name.strip()) < 2:
                    errors["name"] = "姓名长度不能少于2个字符"
                
                # 联系电话验证
                if contact_phone and not contact_phone.replace('-', '').replace(' ', '').isdigit():
                    errors["contact_phone"] = "联系电话格式不正确"
                
                # 身份证号验证
                if id_number and len(id_number) != 18:
                    errors["id_number"] = "身份证号必须是18位"

                # 显示错误信息
                if errors.get("name"):
                    name_error_placeholder.error(f"❌ {errors['name']}")
                if errors.get("contact_phone"):
                    contact_phone_error_placeholder.error(f"❌ {errors['contact_phone']}")
                if errors.get("id_number"):
                    id_number_error_placeholder.error(f"❌ {errors['id_number']}")

                if not errors:
                    try:
                        roster_data = {
                            'name': name.strip(),
                            'position': position if position else None,
                            'gender': gender if gender else None,
                            'birth_date': birth_date,
                            'ethnicity': ethnicity.strip() if ethnicity else None,
                            'political_status': political_status if political_status else None,
                            'education_level': education_level if education_level else None,
                            'work_unit': work_unit.strip() if work_unit else None,
                            'work_position': work_position.strip() if work_position else None,
                            'address': address.strip() if address else None,
                            'contact_phone': contact_phone.strip() if contact_phone else None,
                            'id_number': id_number.strip() if id_number else None,
                            'email': email.strip() if email else None,
                            'emergency_contact': emergency_contact.strip() if emergency_contact else None,
                            'emergency_phone': emergency_phone.strip() if emergency_phone else None,
                            'year': year,
                            'unit_filter': unit_filter.strip() if unit_filter else None,
                            'remarks': remarks.strip() if remarks else None
                        }
                        
                        roster = self.roster_service.create_roster(roster_data)
                        
                        # 保存照片
                        if uploaded_file:
                            photo_path = self.roster_service.save_photo(uploaded_file, roster.id)
                            self.roster_service.update_roster(roster.id, {'photo': photo_path})
                        
                        st.success(f"✅ 成功添加民兵干部花名册记录：{name}")
                        # 清空表单数据
                        st.session_state.add_militia_officer_roster_form_data = {}
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"❌ 添加失败：{str(e)}")
    
    @st.dialog("查看民兵干部详情", width="large")
    def _show_view_dialog(self, roster_id: int):
        """显示查看花名册详情对话框（严格参考基干民兵花名册）"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("未找到该民兵干部信息")
                return

            st.subheader(f"查看民兵干部信息 - {roster.name}")

            # 基本信息
            st.markdown("### 📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input("姓名", value=roster.name, disabled=True)
                birth_str = (
                    roster.birth_date.strftime("%Y年%m月%d日")
                    if roster.birth_date
                    else ""
                )
                st.text_input("出生年月", value=birth_str, disabled=True)
                st.text_input("性别", value=roster.gender or "", disabled=True)

            with col2:
                st.text_input(
                    "政治面貌", value=roster.political_status or "", disabled=True
                )
                st.text_input(
                    "文化程度", value=roster.education_level or "", disabled=True
                )
                st.text_input("身份证号", value=roster.id_number or "", disabled=True)

            with col3:
                st.text_input("民族", value=roster.ethnicity or "", disabled=True)
                st.text_input("联系电话", value=roster.contact_phone or "", disabled=True)
                st.text_area(
                    "家庭住址",
                    value=roster.address or "",
                    disabled=True,
                    height=100,
                )

            st.markdown("---")

            # 干部职务信息
            st.markdown("### 🎖️ 干部职务信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input("担任民兵干部职别", value=roster.position or "", disabled=True)
                st.text_input("工作单位", value=roster.work_unit or "", disabled=True)

            with col2:
                st.text_input("工作职别", value=roster.work_position or "", disabled=True)
                st.text_input("年度", value=str(roster.year), disabled=True)

            with col3:
                st.text_input("单位", value=roster.unit_filter or "", disabled=True)
                st.text_input("电子邮箱", value=roster.email or "", disabled=True)

            st.markdown("---")

            # 详细信息
            st.markdown("### � 详细信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input(
                    "紧急联系人",
                    value=roster.emergency_contact or "",
                    disabled=True,
                )

            with col2:
                st.text_input(
                    "紧急联系电话",
                    value=roster.emergency_phone or "",
                    disabled=True,
                )

            if roster.remarks:
                st.text_area(
                    "备注",
                    value=roster.remarks or "",
                    disabled=True,
                    height=80,
                )

            # 照片显示
            if roster.photo:
                st.markdown("---")
                st.markdown("### 📷 照片信息")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    try:
                        st.image(
                            roster.photo, caption=f"{roster.name}的照片", width=300
                        )
                    except Exception:
                        st.warning("照片文件不存在或已被移动")

            # 时间信息
            st.markdown("---")
            st.markdown("### 🕐 时间信息")
            col1, col2 = st.columns(2)
            with col1:
                create_time = roster.created_at.strftime("%Y年%m月%d日 %H:%M:%S") if roster.created_at else "未知"
                st.text_input("创建时间", value=create_time, disabled=True)
            with col2:
                update_time = roster.updated_at.strftime("%Y年%m月%d日 %H:%M:%S") if roster.updated_at else "未知"
                st.text_input("更新时间", value=update_time, disabled=True)

            # 操作按钮
            st.markdown("---")
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

            with col2:
                if st.button("✏️ 编辑", use_container_width=True, type="primary"):
                    st.rerun()
                    self._show_edit_dialog(roster_id)

            with col4:
                if st.button("❌ 关闭", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"❌ 查看失败：{str(e)}")
    
    @st.dialog("删除选中的民兵干部记录")
    def _show_delete_selected_dialog(self):
        """显示删除选中记录的对话框"""
        selected_rosters = st.session_state.get("delete_selected_rosters", [])
        
        if not selected_rosters:
            st.error("没有选中的记录")
            return
        
        st.warning(f"⚠️ 确认要删除以下 {len(selected_rosters)} 条记录吗？")
        
        # 显示将要删除的记录
        for roster in selected_rosters:
            st.write(f"• {roster.name} - {roster.position or '无职别'}")
        
        st.write("**此操作不可撤销！**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✅ 确认删除", type="primary", use_container_width=True):
                try:
                    deleted_count = 0
                    for roster in selected_rosters:
                        if self.roster_service.delete_roster(roster.id):
                            deleted_count += 1
                    
                    st.success(f"✅ 成功删除 {deleted_count} 条记录")
                    # 清空选中的记录
                    if "delete_selected_rosters" in st.session_state:
                        del st.session_state.delete_selected_rosters
                    # 重置表格选择
                    st.session_state.table_reset_counter = st.session_state.get('table_reset_counter', 0) + 1
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ 删除失败：{str(e)}")
        
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                # 清空选中的记录
                if "delete_selected_rosters" in st.session_state:
                    del st.session_state.delete_selected_rosters
                st.rerun()
    
    @st.dialog("编辑民兵干部信息", width="large")
    def _show_edit_dialog(self, roster_id: int):
        """显示编辑花名册对话框（严格参考基干民兵花名册）"""
        try:
            roster = self.roster_service.get_roster_by_id(roster_id)
            if not roster:
                st.error("未找到该民兵干部信息")
                return

            # 初始化表单数据
            form_key = f"edit_militia_officer_roster_form_data_{roster_id}"
            if form_key not in st.session_state:
                st.session_state[form_key] = {
                    "name": roster.name or "",
                    "birth_date": roster.birth_date,
                    "gender": roster.gender or "",
                    "political_status": roster.political_status or "",
                    "education_level": roster.education_level or "",
                    "id_number": roster.id_number or "",
                    "ethnicity": roster.ethnicity or "",
                    "contact_phone": roster.contact_phone or "",
                    "address": roster.address or "",
                    "position": roster.position or "",
                    "work_unit": roster.work_unit or "",
                    "work_position": roster.work_position or "",
                    "year": roster.year,
                    "unit_filter": roster.unit_filter or "",
                    "email": roster.email or "",
                    "emergency_contact": roster.emergency_contact or "",
                    "emergency_phone": roster.emergency_phone or "",
                    "remarks": roster.remarks or "",
                }

            with st.form(f"edit_militia_officer_roster_form_{roster_id}"):
                st.subheader(f"编辑民兵干部信息 - {roster.name}")
                
                # 基本信息
                st.subheader("📋 基本信息")
                col1, col2, col3 = st.columns(3)

                with col1:
                    # 姓名字段
                    name = st.text_input(
                        "姓名*",
                        value=st.session_state[form_key].get("name", ""),
                        placeholder="请输入姓名",
                    )
                    name_error_placeholder = st.empty()  # 错误占位符

                    birth_date = st.date_input(
                        "出生年月",
                        value=st.session_state[form_key].get("birth_date"),
                        min_value=date(1900, 1, 1),
                    )
                    
                    gender_options = ["", "男", "女"]
                    gender_index = 0
                    if st.session_state[form_key].get("gender") in gender_options:
                        gender_index = gender_options.index(
                            st.session_state[form_key].get("gender")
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
                        st.session_state[form_key].get("political_status")
                        in political_options
                    ):
                        political_index = political_options.index(
                            st.session_state[form_key].get("political_status")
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
                        st.session_state[form_key].get("education_level")
                        in education_options
                    ):
                        education_index = education_options.index(
                            st.session_state[form_key].get("education_level")
                        )
                    education_level = st.selectbox(
                        "文化程度",
                        education_options,
                        index=education_index,
                    )
                    
                    # 身份证号字段
                    id_number = st.text_input(
                        "身份证号",
                        value=st.session_state[form_key].get("id_number", ""),
                        placeholder="请输入身份证号",
                    )
                    id_number_error_placeholder = st.empty()  # 错误占位符

                with col3:
                    # 民族字段
                    ethnicity = st.text_input(
                        "民族",
                        value=st.session_state[form_key].get("ethnicity", ""),
                        placeholder="请输入民族",
                    )
                    
                    # 联系方式字段
                    contact_phone = st.text_input(
                        "联系电话",
                        value=st.session_state[form_key].get("contact_phone", ""),
                        placeholder="请输入联系电话",
                    )
                    contact_phone_error_placeholder = st.empty()  # 错误占位符

                    address = st.text_area(
                        "家庭住址",
                        value=st.session_state[form_key].get("address", ""),
                        placeholder="请输入家庭住址",
                        height=100,
                    )

                # 干部职务信息
                st.subheader("🎖️ 干部职务信息")
                col4, col5, col6 = st.columns(3)

                with col4:
                    position_options = [
                        "",
                        "民兵连长",
                        "民兵副连长", 
                        "民兵排长",
                        "民兵副排长",
                        "民兵班长",
                        "民兵副班长",
                        "民兵政治指导员",
                        "民兵政治教导员",
                    ]
                    position_index = 0
                    if st.session_state[form_key].get("position") in position_options:
                        position_index = position_options.index(
                            st.session_state[form_key].get("position")
                        )
                    position = st.selectbox(
                        "担任民兵干部职别",
                        position_options,
                        index=position_index,
                    )
                    
                    work_unit = st.text_input(
                        "工作单位",
                        value=st.session_state[form_key].get("work_unit", ""),
                        placeholder="请输入工作单位",
                    )

                with col5:
                    work_position = st.text_input(
                        "工作职别",
                        value=st.session_state[form_key].get("work_position", ""),
                        placeholder="请输入工作职别",
                    )
                    
                    year = st.number_input(
                        "年度",
                        value=st.session_state[form_key].get("year", datetime.now().year),
                        min_value=2000,
                        max_value=2100,
                        step=1,
                    )

                with col6:
                    unit_filter = st.text_input(
                        "单位",
                        value=st.session_state[form_key].get("unit_filter", ""),
                        placeholder="请输入单位",
                    )
                    
                    email = st.text_input(
                        "电子邮箱",
                        value=st.session_state[form_key].get("email", ""),
                        placeholder="请输入电子邮箱",
                    )

                # 详细信息
                st.subheader("📝 详细信息")
                col7, col8 = st.columns(2)
                
                with col7:
                    emergency_contact = st.text_input(
                        "紧急联系人",
                        value=st.session_state[form_key].get("emergency_contact", ""),
                        placeholder="请输入紧急联系人",
                    )
                
                with col8:
                    emergency_phone = st.text_input(
                        "紧急联系电话",
                        value=st.session_state[form_key].get("emergency_phone", ""),
                        placeholder="请输入紧急联系电话",
                    )

                remarks = st.text_area(
                    "备注",
                    value=st.session_state[form_key].get("remarks", ""),
                    placeholder="请输入备注信息",
                    height=80,
                )

                # 照片上传
                st.subheader("📷 照片上传")
                
                # 显示当前照片
                if roster.photo:
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        try:
                            st.image(roster.photo, caption="当前照片", width=200)
                        except Exception:
                            st.warning("当前照片文件不存在")
                
                uploaded_file = st.file_uploader(
                    "选择新照片（可选）",
                    type=["jpg", "jpeg", "png"],
                    help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
                )

                # 提交按钮
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
                with col3:
                    submitted = st.form_submit_button("✅ 确认修改", use_container_width=True)
                
                if submitted:
                    # 保存表单数据到session state
                    st.session_state[form_key] = {
                        "name": name,
                        "birth_date": birth_date,
                        "gender": gender,
                        "political_status": political_status,
                        "education_level": education_level,
                        "id_number": id_number,
                        "ethnicity": ethnicity,
                        "contact_phone": contact_phone,
                        "address": address,
                        "position": position,
                        "work_unit": work_unit,
                        "work_position": work_position,
                        "year": year,
                        "unit_filter": unit_filter,
                        "email": email,
                        "emergency_contact": emergency_contact,
                        "emergency_phone": emergency_phone,
                        "remarks": remarks,
                    }

                    # 验证和处理错误
                    errors = {}
                    
                    # 姓名验证
                    if not name or not name.strip():
                        errors["name"] = "请填写姓名"
                    elif len(name.strip()) < 2:
                        errors["name"] = "姓名长度不能少于2个字符"
                    
                    # 联系电话验证
                    if contact_phone and not contact_phone.replace('-', '').replace(' ', '').isdigit():
                        errors["contact_phone"] = "联系电话格式不正确"
                    
                    # 身份证号验证
                    if id_number and len(id_number) != 18:
                        errors["id_number"] = "身份证号必须是18位"

                    # 显示错误信息
                    if errors.get("name"):
                        name_error_placeholder.error(f"❌ {errors['name']}")
                    if errors.get("contact_phone"):
                        contact_phone_error_placeholder.error(f"❌ {errors['contact_phone']}")
                    if errors.get("id_number"):
                        id_number_error_placeholder.error(f"❌ {errors['id_number']}")

                    if not errors:
                        try:
                            update_data = {
                                'name': name.strip(),
                                'position': position if position else None,
                                'gender': gender if gender else None,
                                'birth_date': birth_date,
                                'ethnicity': ethnicity.strip() if ethnicity else None,
                                'political_status': political_status if political_status else None,
                                'education_level': education_level if education_level else None,
                                'work_unit': work_unit.strip() if work_unit else None,
                                'work_position': work_position.strip() if work_position else None,
                                'address': address.strip() if address else None,
                                'contact_phone': contact_phone.strip() if contact_phone else None,
                                'id_number': id_number.strip() if id_number else None,
                                'email': email.strip() if email else None,
                                'emergency_contact': emergency_contact.strip() if emergency_contact else None,
                                'emergency_phone': emergency_phone.strip() if emergency_phone else None,
                                'year': year,
                                'unit_filter': unit_filter.strip() if unit_filter else None,
                                'remarks': remarks.strip() if remarks else None
                            }
                            
                            # 保存照片
                            if uploaded_file:
                                photo_path = self.roster_service.save_photo(uploaded_file, roster.id)
                                update_data['photo'] = photo_path
                            
                            self.roster_service.update_roster(roster.id, update_data)
                            st.success(f"✅ 成功修改民兵干部花名册记录：{name}")
                            # 清空表单数据
                            if form_key in st.session_state:
                                del st.session_state[form_key]
                            st.rerun()
                        
                        except Exception as e:
                            st.error(f"❌ 修改失败：{str(e)}")

        except Exception as e:
            st.error(f"❌ 编辑失败：{str(e)}")
    
    def _generate_statistics_report(self):
        """生成统计报告"""
        year = st.session_state.get('militia_officer_roster_year_filter')
        unit = st.session_state.get('militia_officer_roster_unit_filter')
        
        stats = self.roster_service.get_statistics(year, unit)
        
        st.success(f"📊 统计报告已生成（{year}年 - {unit or '全部'}）")
        st.write(f"- 总计：{stats['total_rosters']}人")
        st.write(f"- 性别分布：{dict(stats['gender_stats'])}")
        st.write(f"- 政治面貌：{dict(stats['political_stats'])}")
        st.write(f"- 文化程度：{dict(stats['education_stats'])}")
        st.write(f"- 民族分布：{dict(stats['ethnicity_stats'])}")
    
    def _export_to_excel(self):
        """导出到Excel"""
        year = st.session_state.get('militia_officer_roster_year_filter')
        unit = st.session_state.get('militia_officer_roster_unit_filter')
        
        try:
            data = self.roster_service.export_to_dict_list(year, unit)
            
            if not data:
                st.warning("没有数据可导出")
                return
            
            if PANDAS_AVAILABLE:
                df = pd.DataFrame(data)
                
                # 生成Excel文件
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                    df.to_excel(writer, sheet_name='民兵干部花名册', index=False)
                
                # 下载按钮
                st.download_button(
                    label="📥 下载Excel文件",
                    data=output.getvalue(),
                    file_name=f"民兵干部花名册_{year or '全年度'}_{unit or '全部'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                # 生成CSV文件
                output = io.StringIO()
                writer = csv.DictWriter(output, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
                
                st.download_button(
                    label="📥 下载CSV文件",
                    data=output.getvalue(),
                    file_name=f"民兵干部花名册_{year or '全年度'}_{unit or '全部'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            st.success("✅ 导出文件已准备就绪！")
        
        except Exception as e:
            st.error(f"❌ 导出失败：{str(e)}")
    
    def _clear_filtered_data(self):
        """清空筛选结果"""
        year = st.session_state.get('militia_officer_roster_year_filter')
        unit = st.session_state.get('militia_officer_roster_unit_filter')
        
        if st.button("⚠️ 确认清空", type="primary"):
            try:
                count = self.roster_service.clear_rosters_by_filters(year, unit)
                st.success(f"✅ 成功清空 {count} 条记录")
                st.rerun()
            except Exception as e:
                st.error(f"❌ 清空失败：{str(e)}")


# 创建页面实例
militia_officer_roster_page = MilitiaOfficerRosterPage()
