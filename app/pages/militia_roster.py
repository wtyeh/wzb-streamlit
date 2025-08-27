"""
基干民兵花名册页面
"""
import csv
import io
from datetime import datetime
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.militia_roster import MilitiaRoster
from ..services.militia_roster_service import militia_roster_service
from ..services.militia_service import militia_service


class MilitiaRosterPage:
    """基干民兵花名册页面类"""
    
    def __init__(self):
        self.roster_service = militia_roster_service
        self.militia_service = militia_service
    
    def render(self):
        """渲染页面"""
        st.header("📋 基干民兵花名册")
        st.caption("基干民兵详细信息管理和统计")
        
        # 筛选器
        self._render_filters()
        
        # 统计信息
        self._render_statistics()
        
        # 操作按钮
        self._render_actions()
        
        # 表格
        self._render_table()
        
        # 基干民兵列表
        self._render_militia_list()
    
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
                key="roster_year_filter"
            )
        
        with col2:
            # 单位筛选
            available_units = self.roster_service.get_available_units()
            selected_unit = st.selectbox(
                "单位",
                options=available_units,
                index=0 if available_units else None,
                key="roster_unit_filter"
            )
        
        with col3:
            st.write("")  # 占位
            if st.button("🔄 刷新数据", use_container_width=True):
                st.rerun()
    
    def _render_statistics(self):
        """渲染统计信息"""
        year = st.session_state.get('roster_year_filter')
        unit = st.session_state.get('roster_unit_filter')
        
        stats = self.roster_service.get_statistics(year, unit)
        
        st.subheader("📊 统计信息")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("花名册总数", stats['total_rosters'])
        
        with col2:
            st.metric("退伍军人", stats['veteran_count'])
        
        with col3:
            st.metric("参加军训", stats['training_count'])
        
        with col4:
            st.metric("专业对口", stats['professional_count'])
        
        # 详细统计
        if stats['total_rosters'] > 0:
            col1, col2, col3 = st.columns(3)
            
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
    
    def _render_actions(self):
        """渲染操作按钮"""
        st.subheader("⚡ 快速操作")
        
        # 第一行操作按钮
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("➕ 从民兵基本信息生成", use_container_width=True):
                self._batch_create_rosters()
        
        with col2:
            if st.button("📊 生成统计报告", use_container_width=True):
                self._generate_statistics_report()
        
        with col3:
            if st.button("📤 导出Excel", use_container_width=True):
                self._export_to_excel()
        
        with col4:
            if st.button("🗑️ 清空筛选结果", use_container_width=True):
                self._clear_filtered_data()
        
        # 第二行操作按钮 - 基干民兵管理
        st.subheader("👥 基干民兵管理")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("➕ 添加基干民兵", use_container_width=True):
                self._show_add_militia_form()
        
        with col2:
            if st.button("✏️ 编辑基干民兵", use_container_width=True):
                self._show_edit_militia_form()
        
        with col3:
            if st.button("🗑️ 删除基干民兵", use_container_width=True):
                self._show_delete_militia_form()
        
        with col4:
            if st.button("🔄 刷新民兵列表", use_container_width=True):
                st.rerun()
    
    def _render_table(self):
        """渲染表格"""
        year = st.session_state.get('roster_year_filter')
        unit = st.session_state.get('roster_unit_filter')
        
        rosters = self.roster_service.get_rosters_by_filters(year, unit)
        
        if not rosters:
            st.info("暂无花名册数据。请先从民兵基本信息生成花名册记录。")
            return
        
        st.subheader(f"📋 花名册表格 ({len(rosters)}条记录)")
        
        if PANDAS_AVAILABLE:
            self._render_table_with_pandas(rosters)
        else:
            self._render_simple_table(rosters)
    
    def _render_table_with_pandas(self, rosters: List[MilitiaRoster]):
        """使用pandas实现可编辑表格"""
        # 转换数据为DataFrame
        data = []
        for i, roster in enumerate(rosters, 1):
            # 获取关联的民兵信息
            militia_name = roster.militia.name if roster.militia else ""
            militia_position = roster.militia.position if roster.militia else ""
            
            data.append({
                '序号': roster.serial_number or i,
                '姓名': militia_name,
                '部职别': militia_position,
                '身份证号': roster.militia_id_number or '',
                '性别': roster.gender or '',
                '政治面貌': roster.political_status or '',
                '文化程度': roster.education_level or '',
                '是否退伍军人': '是' if roster.is_veteran else '否',
                '是否参加军事训练': '是' if roster.has_military_training else '否',
                '是否专业对口': '是' if roster.is_professional_match else '否',
                '工作单位': roster.work_unit or '',
                '联系电话': roster.contact_phone or '',
                'ID': roster.id  # 隐藏列，用于更新
            })
        
        if not data:
            st.warning("暂无数据")
            return
        
        df = pd.DataFrame(data)
        
        # 配置列类型
        column_config = {
            '序号': st.column_config.NumberColumn('序号'),
            '姓名': st.column_config.TextColumn('姓名', disabled=True, help="从民兵基本信息获取"),
            '部职别': st.column_config.TextColumn('部职别', disabled=True, help="从民兵基本信息获取"),
            '身份证号': st.column_config.TextColumn('身份证号', disabled=True),
            '性别': st.column_config.SelectboxColumn('性别', options=['男', '女']),
            '政治面貌': st.column_config.SelectboxColumn(
                '政治面貌',
                options=['党员', '团员', '群众', '民主党派']
            ),
            '文化程度': st.column_config.SelectboxColumn(
                '文化程度',
                options=['小学', '初中', '高中', '中专', '大专', '本科', '研究生']
            ),
            '是否退伍军人': st.column_config.SelectboxColumn('是否退伍军人', options=['是', '否']),
            '是否参加军事训练': st.column_config.SelectboxColumn('是否参加军事训练', options=['是', '否']),
            '是否专业对口': st.column_config.SelectboxColumn('是否专业对口', options=['是', '否']),
            '工作单位': st.column_config.TextColumn('工作单位'),
            '联系电话': st.column_config.TextColumn('联系电话'),
            'ID': None  # 隐藏ID列
        }
        
        # 显示可编辑表格
        edited_df = st.data_editor(
            df,
            column_config=column_config,
            hide_index=True,
            use_container_width=True,
            num_rows="dynamic",
            key="militia_roster_editor"
        )
        
        # 处理数据变更
        if not edited_df.equals(df):
            self._handle_data_changes(df, edited_df)
        
        # 导出功能
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("💾 保存更改", use_container_width=True):
                st.success("数据已保存！")
                st.rerun()
        
        with col2:
            # 导出Excel
            if st.button("📤 导出Excel", use_container_width=True):
                self._export_to_excel(edited_df)
    
    def _render_simple_table(self, rosters: List[MilitiaRoster]):
        """简单表格显示（不支持pandas时的备选方案）"""
        st.warning("💡 安装pandas可获得更好的编辑体验")
        
        # 表头
        cols = st.columns([1, 2, 2, 3, 1, 2, 2, 1, 1, 1, 2, 2])
        headers = ["序号", "姓名", "部职别", "身份证号", "性别", "政治面貌", "文化程度", 
                  "退伍军人", "军事训练", "专业对口", "工作单位", "联系电话"]
        
        for i, header in enumerate(headers):
            cols[i].write(f"**{header}**")
        
        st.divider()
        
        # 显示表格数据
        for i, roster in enumerate(rosters, 1):
            with st.container():
                cols = st.columns([1, 2, 2, 3, 1, 2, 2, 1, 1, 1, 2, 2])
                
                militia_name = roster.militia.name if roster.militia else ""
                militia_position = roster.militia.position if roster.militia else ""
                
                cols[0].write(f"**{roster.serial_number or i}**")
                cols[1].write(militia_name)
                cols[2].write(militia_position)
                cols[3].write(roster.militia_id_number or '')
                cols[4].write(roster.gender or '')
                cols[5].write(roster.political_status or '')
                cols[6].write(roster.education_level or '')
                cols[7].write('是' if roster.is_veteran else '否')
                cols[8].write('是' if roster.has_military_training else '否')
                cols[9].write('是' if roster.is_professional_match else '否')
                cols[10].write(roster.work_unit or '')
                cols[11].write(roster.contact_phone or '')
                
                st.divider()
        
        st.info("💡 提示：此模式下表格为只读。要启用编辑功能，请安装pandas库。")
    
    def _render_militia_list(self):
        """渲染基干民兵列表"""
        st.subheader("👥 基干民兵列表")
        
        militias = self.militia_service.get_all_militias()
        
        if not militias:
            st.info("暂无基干民兵数据。请使用上方的添加功能创建民兵信息。")
            return
        
        st.write(f"共有 **{len(militias)}** 名基干民兵")
        
        # 使用expander显示民兵列表
        with st.expander("📋 点击查看民兵详细列表", expanded=False):
            for i, militia in enumerate(militias, 1):
                with st.container():
                    col1, col2, col3, col4 = st.columns([1, 3, 2, 2])
                    
                    with col1:
                        st.write(f"**{i}**")
                    
                    with col2:
                        st.write(f"**{militia.name}**")
                        st.caption(f"身份证号: {militia.id_number}")
                    
                    with col3:
                        st.write(f"部职别: {militia.position or '未设置'}")
                        st.caption(f"单位: {militia.unit or '未设置'}")
                    
                    with col4:
                        st.write(f"联系方式: {militia.contact or '未填写'}")
                        st.caption(f"专业特长: {militia.specialty or '未填写'}")
                    
                    st.divider()
    
    
    def _handle_data_changes(self, original_df, edited_df):
        """处理数据变更"""
        try:
            # 找出变更的行
            for idx in edited_df.index:
                if idx < len(original_df):
                    # 检查是否有变更
                    original_row = original_df.iloc[idx]
                    edited_row = edited_df.iloc[idx]
                    
                    if not original_row.equals(edited_row):
                        roster_id = edited_row['ID']
                        
                        # 更新花名册信息
                        roster_data = {
                            'serial_number': edited_row['序号'],
                            'gender': edited_row['性别'],
                            'political_status': edited_row['政治面貌'],
                            'education_level': edited_row['文化程度'],
                            'is_veteran': edited_row['是否退伍军人'] == '是',
                            'has_military_training': edited_row['是否参加军事训练'] == '是',
                            'is_professional_match': edited_row['是否专业对口'] == '是',
                            'work_unit': edited_row['工作单位'],
                            'contact_phone': edited_row['联系电话']
                        }
                        
                        self.roster_service.update_roster(roster_id, roster_data)
                        st.success(f"已更新花名册信息")
                
                elif idx >= len(original_df):
                    # 新增行 - 花名册不支持新增，因为需要先有民兵基本信息
                    st.error("请先在民兵基本信息中添加人员，然后在花名册中完善信息")
        
        except Exception as e:
            st.error(f"更新数据时出错：{str(e)}")
    
    def _batch_create_rosters(self):
        """批量从民兵基本信息生成花名册"""
        year = st.session_state.get('roster_year_filter', datetime.now().year)
        
        with st.spinner("正在生成花名册记录..."):
            # 获取所有民兵信息
            militias = self.militia_service.get_all_militias()
            
            if not militias:
                st.warning("暂无民兵基本信息，请先添加民兵人员。")
                return
            
            # 批量创建花名册记录
            militia_id_numbers = [m.id_number for m in militias if m.id_number]
            
            if not militia_id_numbers:
                st.warning("民兵信息中缺少身份证号，无法生成花名册。")
                return
            
            results = self.roster_service.batch_create_rosters_for_year(year, militia_id_numbers)
            
            if results['success_count'] > 0:
                st.success(f"成功生成{results['success_count']}条花名册记录")
            
            if results['error_count'] > 0:
                st.warning(f"生成失败{results['error_count']}条记录")
                for error in results['errors']:
                    st.write(f"• {error}")
            
            st.rerun()
    
    def _generate_statistics_report(self):
        """生成统计报告"""
        year = st.session_state.get('roster_year_filter')
        unit = st.session_state.get('roster_unit_filter')
        
        stats = self.roster_service.get_statistics(year, unit)
        
        st.subheader("📋 花名册统计报告")
        
        report_data = {
            "统计项目": [
                "花名册总数", "退伍军人数", "参加军训人数", "专业对口人数",
                "男性人数", "女性人数", "党员人数", "团员人数", "群众人数"
            ],
            "数量": [
                stats['total_rosters'],
                stats['veteran_count'],
                stats['training_count'],
                stats['professional_count'],
                stats['gender_stats'].get('男', 0),
                stats['gender_stats'].get('女', 0),
                stats['political_stats'].get('党员', 0),
                stats['political_stats'].get('团员', 0),
                stats['political_stats'].get('群众', 0)
            ]
        }
        
        if PANDAS_AVAILABLE:
            report_df = pd.DataFrame(report_data)
            st.dataframe(report_df, use_container_width=True)
        else:
            for i, item in enumerate(report_data["统计项目"]):
                st.write(f"• {item}: {report_data['数量'][i]}")
    
    def _export_to_excel(self, df=None):
        """导出Excel文件"""
        if df is None:
            year = st.session_state.get('roster_year_filter')
            unit = st.session_state.get('roster_unit_filter')
            rosters = self.roster_service.get_rosters_by_filters(year, unit)
            
            if not rosters:
                st.warning("暂无数据可导出")
                return
            
            # 转换为DataFrame
            data = []
            for roster in rosters:
                militia_name = roster.militia.name if roster.militia else ""
                militia_position = roster.militia.position if roster.militia else ""
                
                data.append({
                    '序号': roster.serial_number,
                    '姓名': militia_name,
                    '部职别': militia_position,
                    '身份证号': roster.militia_id_number,
                    '性别': roster.gender,
                    '政治面貌': roster.political_status,
                    '文化程度': roster.education_level,
                    '是否退伍军人': '是' if roster.is_veteran else '否',
                    '是否参加军事训练': '是' if roster.has_military_training else '否',
                    '是否专业对口': '是' if roster.is_professional_match else '否',
                    '工作单位': roster.work_unit,
                    '联系电话': roster.contact_phone
                })
            
            if PANDAS_AVAILABLE:
                df = pd.DataFrame(data)
            else:
                # 生成CSV内容
                output = io.StringIO()
                writer = csv.writer(output)
                
                # 写入表头
                headers = list(data[0].keys()) if data else []
                writer.writerow(headers)
                
                # 写入数据
                for row in data:
                    writer.writerow([row.get(h, '') for h in headers])
                
                csv_content = output.getvalue()
                output.close()
                
                st.download_button(
                    label="💾 下载CSV文件",
                    data=csv_content.encode('utf-8-sig'),
                    file_name=f"基干民兵花名册_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                return
        
        if PANDAS_AVAILABLE and df is not None:
            # 导出为Excel
            output = io.BytesIO()
            
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # 移除ID列
                export_df = df.drop('ID', axis=1) if 'ID' in df.columns else df
                export_df.to_excel(writer, sheet_name='基干民兵花名册', index=False)
            
            output.seek(0)
            
            st.download_button(
                label="💾 下载Excel文件",
                data=output.getvalue(),
                file_name=f"基干民兵花名册_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    def _clear_filtered_data(self):
        """清空筛选结果的数据"""
        year = st.session_state.get('roster_year_filter')
        unit = st.session_state.get('roster_unit_filter')
        
        if not year and (not unit or unit == "全部"):
            st.warning("请先设置筛选条件")
            return
        
        if st.button("⚠️ 确认删除", type="primary"):
            rosters = self.roster_service.get_rosters_by_filters(year, unit)
            
            deleted_count = 0
            for roster in rosters:
                if self.roster_service.delete_roster(roster.id):
                    deleted_count += 1
            
            st.success(f"已删除{deleted_count}条花名册记录")
            st.rerun()
        else:
            st.warning(f"将删除当前筛选条件下的所有花名册记录，请确认操作")
    
    def _show_add_militia_form(self):
        """显示添加基干民兵表单"""
        st.subheader("➕ 添加基干民兵")
        
        with st.form("add_militia_form"):
            st.write("### 基本信息")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名 *", placeholder="请输入姓名")
                birth_date = st.date_input("出生年月")
                position = st.selectbox(
                    "部职别", 
                    options=["连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"]
                )
                contact = st.text_input("联系方式", placeholder="手机号码或其他联系方式")
            
            with col2:
                id_number = st.text_input("身份证号 *", placeholder="18位身份证号码")
                unit = st.text_input("所在单位", placeholder="所属单位名称")
                address = st.text_area("家庭住址", placeholder="详细地址")
            
            st.write("### 民兵信息")
            col1, col2 = st.columns(2)
            
            with col1:
                enlist_date = st.date_input("入伍时间")
                service_years = st.number_input("服役年限", min_value=0, max_value=50, value=0)
            
            with col2:
                specialty = st.text_input("专业特长", placeholder="如：驾驶、通讯、医疗等")
                training_record = st.text_area("训练记录", placeholder="参与的训练项目和时间")
            
            submitted = st.form_submit_button("✅ 添加民兵", use_container_width=True)
            
            if submitted:
                if not name or not id_number:
                    st.error("姓名和身份证号为必填项")
                elif len(id_number) not in [15, 18]:
                    st.error("身份证号长度必须为15位或18位")
                else:
                    try:
                        militia_data = {
                            'name': name.strip(),
                            'birth_date': birth_date,
                            'id_number': id_number.strip(),
                            'position': position,
                            'unit': unit.strip() if unit else None,
                            'contact': contact.strip() if contact else None,
                            'address': address.strip() if address else None,
                            'enlist_date': enlist_date,
                            'service_years': service_years if service_years > 0 else None,
                            'specialty': specialty.strip() if specialty else None,
                            'training_record': training_record.strip() if training_record else None
                        }
                        
                        result = self.militia_service.create_militia(militia_data)
                        if result:
                            st.success(f"成功添加基干民兵：{name}")
                            st.rerun()
                        else:
                            st.error("添加失败，可能身份证号已存在")
                    except Exception as e:
                        st.error(f"添加失败：{str(e)}")
    
    def _show_edit_militia_form(self):
        """显示编辑基干民兵表单"""
        st.subheader("✏️ 编辑基干民兵")
        
        # 选择要编辑的民兵
        militias = self.militia_service.get_all_militias()
        if not militias:
            st.warning("暂无基干民兵数据")
            return
        
        militia_options = {f"{m.name} ({m.id_number})": m for m in militias}
        selected_militia_key = st.selectbox(
            "选择要编辑的民兵",
            options=list(militia_options.keys()),
            key="edit_militia_select"
        )
        
        if selected_militia_key:
            selected_militia = militia_options[selected_militia_key]
            
            with st.form("edit_militia_form"):
                st.write("### 基本信息")
                col1, col2 = st.columns(2)
                
                with col1:
                    name = st.text_input("姓名 *", value=selected_militia.name or "")
                    birth_date = st.date_input("出生年月", value=selected_militia.birth_date)
                    position = st.selectbox(
                        "部职别", 
                        options=["连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"],
                        index=["连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"].index(selected_militia.position) if selected_militia.position in ["连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"] else 0
                    )
                    contact = st.text_input("联系方式", value=selected_militia.contact or "")
                
                with col2:
                    id_number = st.text_input("身份证号 *", value=selected_militia.id_number or "")
                    unit = st.text_input("所在单位", value=selected_militia.unit or "")
                    address = st.text_area("家庭住址", value=selected_militia.address or "")
                
                st.write("### 民兵信息")
                col1, col2 = st.columns(2)
                
                with col1:
                    enlist_date = st.date_input("入伍时间", value=selected_militia.enlist_date)
                    service_years = st.number_input("服役年限", min_value=0, max_value=50, value=selected_militia.service_years or 0)
                
                with col2:
                    specialty = st.text_input("专业特长", value=selected_militia.specialty or "")
                    training_record = st.text_area("训练记录", value=selected_militia.training_record or "")
                
                submitted = st.form_submit_button("✅ 更新信息", use_container_width=True)
                
                if submitted:
                    if not name or not id_number:
                        st.error("姓名和身份证号为必填项")
                    elif len(id_number) not in [15, 18]:
                        st.error("身份证号长度必须为15位或18位")
                    else:
                        try:
                            update_data = {
                                'name': name.strip(),
                                'birth_date': birth_date,
                                'id_number': id_number.strip(),
                                'position': position,
                                'unit': unit.strip() if unit else None,
                                'contact': contact.strip() if contact else None,
                                'address': address.strip() if address else None,
                                'enlist_date': enlist_date,
                                'service_years': service_years if service_years > 0 else None,
                                'specialty': specialty.strip() if specialty else None,
                                'training_record': training_record.strip() if training_record else None
                            }
                            
                            result = self.militia_service.update_militia(selected_militia.id, update_data)
                            if result:
                                st.success(f"成功更新基干民兵信息：{name}")
                                st.rerun()
                            else:
                                st.error("更新失败")
                        except Exception as e:
                            st.error(f"更新失败：{str(e)}")
    
    def _show_delete_militia_form(self):
        """显示删除基干民兵表单"""
        st.subheader("🗑️ 删除基干民兵")
        
        # 选择要删除的民兵
        militias = self.militia_service.get_all_militias()
        if not militias:
            st.warning("暂无基干民兵数据")
            return
        
        militia_options = {f"{m.name} ({m.id_number})": m for m in militias}
        selected_militia_key = st.selectbox(
            "选择要删除的民兵",
            options=list(militia_options.keys()),
            key="delete_militia_select"
        )
        
        if selected_militia_key:
            selected_militia = militia_options[selected_militia_key]
            
            # 显示民兵详细信息
            st.write("### 民兵详细信息")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**姓名**: {selected_militia.name}")
                st.write(f"**身份证号**: {selected_militia.id_number}")
                st.write(f"**部职别**: {selected_militia.position or '未填写'}")
                st.write(f"**联系方式**: {selected_militia.contact or '未填写'}")
            
            with col2:
                st.write(f"**出生年月**: {selected_militia.birth_date or '未填写'}")
                st.write(f"**所在单位**: {selected_militia.unit or '未填写'}")
                st.write(f"**专业特长**: {selected_militia.specialty or '未填写'}")
                st.write(f"**服役年限**: {selected_militia.service_years or '未填写'}年")
            
            st.warning("⚠️ 删除操作不可恢复，请确认要删除此民兵的所有信息（包括关联的花名册记录）")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("❌ 确认删除", type="primary", use_container_width=True):
                    try:
                        # 先删除关联的花名册记录
                        rosters = self.roster_service.get_rosters_by_filters()
                        deleted_rosters = 0
                        for roster in rosters:
                            if roster.militia_id_number == selected_militia.id_number:
                                if self.roster_service.delete_roster(roster.id):
                                    deleted_rosters += 1
                        
                        # 删除民兵基本信息
                        result = self.militia_service.delete_militia(selected_militia.id)
                        if result:
                            st.success(f"成功删除基干民兵：{selected_militia.name}")
                            if deleted_rosters > 0:
                                st.info(f"同时删除了{deleted_rosters}条关联的花名册记录")
                            st.rerun()
                        else:
                            st.error("删除失败")
                    except Exception as e:
                        st.error(f"删除失败：{str(e)}")
            
            with col2:
                if st.button("↩️ 取消", use_container_width=True):
                    st.rerun()


# 创建全局实例
militia_roster_page = MilitiaRosterPage()
