"""
民兵军事训练统计表页面
"""
from datetime import date, datetime, timedelta
from typing import Optional

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError as e:
    PANDAS_AVAILABLE = False
    print(f"⚠️ Pandas导入失败: {str(e)}，将使用简化版本")

import streamlit as st

from app.services.training_record_service import training_record_service


class TrainingStatisticsPage:
    """民兵军事训练统计表页面类"""
    
    def __init__(self):
        self.service = training_record_service
    
    def render(self):
        """渲染页面"""
        st.header("📊 民兵军事训练统计表")
        st.markdown("**管理和统计民兵军事训练数据，支持多选删除和实时编辑**")
        
        # 日期筛选和操作按钮
        self._render_filters_and_controls()
        
        # 获取并显示训练记录
        self._render_training_records()
        
        # 显示统计信息
        self._render_statistics()
        
        # 处理添加新记录
        self._handle_add_record()
    
    def _render_filters_and_controls(self):
        """渲染筛选器和控制按钮"""
        col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
        
        with col1:
            # 日期范围筛选
            date_range = st.selectbox(
                "选择时间范围",
                ["最近7天", "最近30天", "本月", "自定义范围"],
                index=0,
                key="date_range_select"
            )
        
        with col2:
            if date_range == "自定义范围":
                start_date = st.date_input(
                    "开始日期",
                    value=date.today() - timedelta(days=7),
                    key="start_date"
                )
        
        with col3:
            if date_range == "自定义范围":
                end_date = st.date_input(
                    "结束日期",
                    value=date.today(),
                    key="end_date"
                )
        
        with col4:
            col4_1, col4_2 = st.columns(2)
            with col4_1:
                if st.button("➕ 添加训练记录", use_container_width=True):
                    st.session_state.show_add_dialog = True
            
            with col4_2:
                if st.button("📝 创建示例数据", use_container_width=True):
                    self._create_sample_data()
        
        # 计算实际的日期范围
        if date_range == "最近7天":
            st.session_state.filter_start_date = date.today() - timedelta(days=7)
            st.session_state.filter_end_date = date.today()
        elif date_range == "最近30天":
            st.session_state.filter_start_date = date.today() - timedelta(days=30)
            st.session_state.filter_end_date = date.today()
        elif date_range == "本月":
            today = date.today()
            st.session_state.filter_start_date = date(today.year, today.month, 1)
            st.session_state.filter_end_date = today
        elif date_range == "自定义范围":
            st.session_state.filter_start_date = st.session_state.get("start_date", date.today() - timedelta(days=7))
            st.session_state.filter_end_date = st.session_state.get("end_date", date.today())
    
    def _render_training_records(self):
        """渲染训练记录表格"""
        try:
            # 获取数据
            start_date = st.session_state.get("filter_start_date", date.today() - timedelta(days=7))
            end_date = st.session_state.get("filter_end_date", date.today())
            
            records = self.service.get_training_records(start_date, end_date)
            
            if not records:
                st.info("📋 当前时间范围内暂无训练记录")
                return
            
            st.subheader(f"📅 训练记录 ({start_date} 至 {end_date})")
            
            if PANDAS_AVAILABLE:
                self._render_table_with_pandas(records)
            else:
                self._render_simple_table(records)
        except Exception as e:
            st.error(f"加载训练记录时发生错误: {str(e)}")
    
    def _handle_data_changes(self, original_df, edited_df):
        """处理数据变更"""
        try:
            # 找出有变更的行
            changes_made = False
            
            for idx in range(len(edited_df)):
                if idx < len(original_df):
                    original_row = original_df.iloc[idx]
                    edited_row = edited_df.iloc[idx]
                    
                    # 检查是否有变更
                    if not original_row.equals(edited_row):
                        record_id = int(edited_row['ID'])
                        
                        # 准备更新数据
                        update_data = {}
                        
                        if original_row['小时'] != edited_row['小时'] and edited_row['小时']:
                            update_data['hour'] = int(edited_row['小时'])
                        
                        if original_row['参训分队'] != edited_row['参训分队']:
                            update_data['unit'] = str(edited_row['参训分队'])
                        
                        if original_row['编制人数'] != edited_row['编制人数'] and edited_row['编制人数']:
                            update_data['total_personnel'] = int(edited_row['编制人数'])
                        
                        if original_row['参训人数'] != edited_row['参训人数'] and edited_row['参训人数']:
                            update_data['participating_personnel'] = int(edited_row['参训人数'])
                        
                        if original_row['训练内容'] != edited_row['训练内容']:
                            update_data['training_content'] = str(edited_row['训练内容'])
                        
                        if original_row['训练地点'] != edited_row['训练地点']:
                            update_data['training_location'] = str(edited_row['训练地点'])
                        
                        if original_row['组训者'] != edited_row['组训者']:
                            update_data['instructor'] = str(edited_row['组训者'])
                        
                        # 如果有数据需要更新
                        if update_data:
                            self.service.update_training_record(record_id, update_data)
                            changes_made = True
            
            if changes_made:
                st.success("✅ 数据更新成功！")
                st.rerun()
                
        except Exception as e:
            st.error(f"更新数据时发生错误: {str(e)}")
    
    def _handle_delete_record(self, record_id: int):
        """处理删除记录"""
        try:
            self.service.delete_training_record(record_id)
            st.success("✅ 记录删除成功！")
            st.rerun()
        except Exception as e:
            st.error(f"删除记录时发生错误: {str(e)}")
    
    def _handle_delete_multiple_records(self, selected_rows, records):
        """处理多行删除"""
        try:
            # 获取要删除的记录ID列表和记录信息
            record_ids = []
            record_info = []
            
            for row_idx in selected_rows:
                if row_idx < len(records):
                    record = records[row_idx]
                    record_ids.append(record.id)
                    record_info.append(f"{record.training_date} 第{record.hour}小时 - {record.unit or '未指定分队'}")
            
            if not record_ids:
                st.warning("没有找到要删除的记录")
                return
            
            # 使用对话框进行确认
            if "show_delete_confirmation" not in st.session_state:
                st.session_state.show_delete_confirmation = True
                
            if st.session_state.get("show_delete_confirmation", False):
                self._render_delete_confirmation_dialog(record_ids, record_info)
        
        except Exception as e:
            st.error(f"批量删除操作时发生错误: {str(e)}")
    
    @st.dialog("确认删除训练记录")
    def _render_delete_confirmation_dialog(self, record_ids, record_info):
        """渲染删除确认对话框"""
        st.warning(f"⚠️ 确定要删除选中的 {len(record_ids)} 条记录吗？")
        st.write("**将要删除的记录：**")
        
        for i, info in enumerate(record_info, 1):
            st.write(f"{i}. {info}")
        
        st.error("此操作不可恢复！")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ 确认删除", key="confirm_batch_delete", use_container_width=True):
                # 执行批量删除
                deleted_count = 0
                failed_count = 0
                
                for record_id in record_ids:
                    try:
                        self.service.delete_training_record(record_id)
                        deleted_count += 1
                    except Exception as e:
                        failed_count += 1
                        st.error(f"删除记录 ID {record_id} 失败: {str(e)}")
                
                if deleted_count > 0:
                    st.success(f"✅ 成功删除 {deleted_count} 条记录！")
                
                if failed_count > 0:
                    st.error(f"❌ {failed_count} 条记录删除失败")
                
                # 清除状态并刷新
                st.session_state.show_delete_confirmation = False
                if "training_records_editor" in st.session_state:
                    del st.session_state["training_records_editor"]
                st.rerun()
        
        with col2:
            if st.button("❌ 取消", key="cancel_batch_delete", use_container_width=True):
                st.session_state.show_delete_confirmation = False
                st.rerun()
    
    def _render_statistics(self):
        """渲染统计信息"""
        try:
            start_date = st.session_state.get("filter_start_date", date.today() - timedelta(days=7))
            end_date = st.session_state.get("filter_end_date", date.today())
            
            stats = self.service.get_statistics(start_date, end_date)
            
            st.markdown("---")
            st.subheader("📊 统计信息")
            
            # 基础统计
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("训练记录数", stats['total_records'])
            
            with col2:
                st.metric("训练小时数", stats['total_training_hours'])
            
            with col3:
                st.metric("参训总人次", stats['total_participants'])
            
            with col4:
                st.metric("平均参训率", f"{stats['average_participation_rate']:.1f}%")
            
            # 详细统计
            if stats['units_stats'] or stats['instructors_stats']:
                col1, col2 = st.columns(2)
                
                with col1:
                    if stats['units_stats']:
                        st.write("**参训分队统计**")
                        for unit, count in stats['units_stats'].items():
                            st.write(f"• {unit}: {count}次")
                
                with col2:
                    if stats['instructors_stats']:
                        st.write("**组训者统计**")
                        for instructor, count in stats['instructors_stats'].items():
                            st.write(f"• {instructor}: {count}次")
                            
        except Exception as e:
            st.error(f"获取统计信息时发生错误: {str(e)}")
    
    def _handle_add_record(self):
        """处理添加新记录"""
        if st.session_state.get("show_add_dialog", False):
            self._render_add_dialog()
    
    @st.dialog("添加训练记录")
    def _render_add_dialog(self):
        """渲染添加记录对话框"""
        with st.form("add_training_record", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                training_date = st.date_input("训练日期", value=date.today())
                hour = st.number_input("训练小时", min_value=1, max_value=24, value=1, step=1)
                unit = st.text_input("参训分队")
                total_personnel = st.number_input("编制人数", min_value=0, step=1)
                participating_personnel = st.number_input("参训人数", min_value=0, step=1)
            
            with col2:
                training_content = st.text_area("训练内容", height=100)
                training_location = st.text_input("训练地点")
                instructor = st.text_input("组训者")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("✅ 保存", use_container_width=True):
                    try:
                        record_data = {
                            'training_date': training_date,
                            'hour': hour,
                            'unit': unit,
                            'total_personnel': total_personnel if total_personnel > 0 else None,
                            'participating_personnel': participating_personnel if participating_personnel > 0 else None,
                            'training_content': training_content,
                            'training_location': training_location,
                            'instructor': instructor
                        }
                        
                        self.service.create_training_record(record_data)
                        st.success("✅ 训练记录添加成功！")
                        st.session_state.show_add_dialog = False
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"添加记录失败: {str(e)}")
            
                with col2:
                    if st.form_submit_button("❌ 取消", use_container_width=True):
                        st.session_state.show_add_dialog = False
                        st.rerun()
    
    def _create_sample_data(self):
        """创建示例训练数据"""
        try:
            sample_records = [
                {
                    'training_date': date.today(),
                    'hour': 1,
                    'unit': '一连',
                    'total_personnel': 30,
                    'participating_personnel': 28,
                    'training_content': '队列训练',
                    'training_location': '操场',
                    'instructor': '张连长'
                },
                {
                    'training_date': date.today(),
                    'hour': 2,
                    'unit': '一连',
                    'total_personnel': 30,
                    'participating_personnel': 30,
                    'training_content': '体能训练',
                    'training_location': '操场',
                    'instructor': '李排长'
                },
                {
                    'training_date': date.today() - timedelta(days=1),
                    'hour': 1,
                    'unit': '二连',
                    'total_personnel': 25,
                    'participating_personnel': 24,
                    'training_content': '射击训练',
                    'training_location': '射击场',
                    'instructor': '王班长'
                },
                {
                    'training_date': date.today() - timedelta(days=1),
                    'hour': 2,
                    'unit': '三连',
                    'total_personnel': 35,
                    'participating_personnel': 32,
                    'training_content': '战术训练',
                    'training_location': '训练场',
                    'instructor': '陈指导员'
                }
            ]
            
            created_count = 0
            for record_data in sample_records:
                try:
                    self.service.create_training_record(record_data)
                    created_count += 1
                except:
                    pass  # 忽略重复数据错误
            
            if created_count > 0:
                st.success(f"✅ 成功创建 {created_count} 条示例数据！")
            else:
                st.info("示例数据可能已存在")
            
            st.rerun()
        except Exception as e:
            st.error(f"创建示例数据失败: {str(e)}")
    
    def _render_table_with_pandas(self, records):
        """使用pandas渲染表格（高级版本）"""
        # 准备表格数据，添加选择列
        table_data = []
        current_date = None
        
        for record in records:
            # 如果是新的日期，显示日期；否则显示空字符串
            # date_display = record.training_date.strftime('%m月%d日') if record.training_date != current_date else ''
            date_display = record.training_date.strftime('%m月%d日') 
            current_date = record.training_date
            
            table_data.append({
                '选择': False,  # 添加选择列
                'ID': record.id,
                '日期': date_display,
                '小时': record.hour or '',
                '参训分队': record.unit or '',
                '编制人数': record.total_personnel or '',
                '参训人数': record.participating_personnel or '',
                '参训率(%)': f"{record.participation_rate:.1f}" if record.participation_rate else '',
                '训练内容': record.training_content or '',
                '训练地点': record.training_location or '',
                '组训者': record.instructor or ''
            })
        
        # 创建DataFrame
        df = pd.DataFrame(table_data)
        
        # 使用data_editor进行inline编辑，支持复选框选择
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                '选择': st.column_config.CheckboxColumn("选择", width="small"),
                'ID': st.column_config.NumberColumn("ID", disabled=True, width="small"),
                '日期': st.column_config.TextColumn("日期", disabled=True, width="small"),
                '小时': st.column_config.NumberColumn("小时", min_value=1, max_value=24, step=1, width="small"),
                '参训分队': st.column_config.TextColumn("参训分队", width="medium"),
                '编制人数': st.column_config.NumberColumn("编制人数", min_value=0, step=1, width="small"),
                '参训人数': st.column_config.NumberColumn("参训人数", min_value=0, step=1, width="small"),
                '参训率(%)': st.column_config.TextColumn("参训率(%)", disabled=True, width="small"),
                '训练内容': st.column_config.TextColumn("训练内容", width="large"),
                '训练地点': st.column_config.TextColumn("训练地点", width="medium"),
                '组训者': st.column_config.TextColumn("组训者", width="medium")
            },
            key="training_records_editor"
        )
        
        # 检查是否有数据变更
        if not df.equals(edited_df):
            self._handle_data_changes(df, edited_df)
        
        # 获取选中的行（基于复选框）
        selected_records = []
        selected_indices = []
        for idx, row in edited_df.iterrows():
            if row['选择']:  # 如果复选框被选中
                selected_records.append(records[idx])
                selected_indices.append(idx)
        
        # 操作按钮区域
        st.markdown("### 🛠️ 操作")
        
        # 添加使用提示
        with st.expander("💡 使用提示", expanded=False):
            st.markdown("""
            **如何选择和删除记录：**
            1. 在表格中勾选"选择"列的复选框来选择记录
            2. 可以选择一行或多行记录
            3. 选择完成后点击"删除选中行"按钮
            4. 确认删除操作后记录将被永久删除
            
            **编辑记录：**
            - 直接点击表格中的单元格即可编辑数据
            - 修改后系统会自动保存更改
            - 参训率会根据编制人数和参训人数自动计算
            """)
        
        col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
        
        with col1:
            delete_button_disabled = len(selected_records) == 0
            delete_button_text = f"🗑️ 删除选中行 ({len(selected_records)})" if selected_records else "🗑️ 删除选中行"
            
            if st.button(delete_button_text, disabled=delete_button_disabled, use_container_width=True):
                if selected_records:
                    self._handle_delete_multiple_records(selected_indices, records)
        
        with col2:
            if st.button("🔄 刷新数据", use_container_width=True):
                # 清除编辑器状态
                if "training_records_editor" in st.session_state:
                    del st.session_state["training_records_editor"]
                st.rerun()
        
        with col3:
            if selected_records:
                st.success(f"✅ 已选择 {len(selected_records)} 行")
            else:
                st.info("💡 勾选复选框选择记录")
        
        # 处理删除确认对话框
        if st.session_state.get("show_delete_confirmation", False):
            # 对话框会在 _handle_delete_multiple_records 中渲染
            pass
        
        # 显示选中记录的详细信息
        if selected_records:
            st.markdown("### 📋 选中的记录")
            
            for idx, record in enumerate(selected_records):
                with st.expander(f"记录 {idx + 1}: {record.training_date} 第{record.hour}小时 - {record.unit or '未指定分队'}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**ID**: {record.id}")
                        st.write(f"**日期**: {record.training_date}")
                        st.write(f"**小时**: {record.hour}")
                        st.write(f"**参训分队**: {record.unit or '未设置'}")
                        st.write(f"**编制人数**: {record.total_personnel or '未设置'}")
                    with col2:
                        st.write(f"**参训人数**: {record.participating_personnel or '未设置'}")
                        st.write(f"**参训率**: {record.participation_rate:.1f}%" if record.participation_rate else "未计算")
                        st.write(f"**训练内容**: {record.training_content or '未设置'}")
                        st.write(f"**训练地点**: {record.training_location or '未设置'}")
                        st.write(f"**组训者**: {record.instructor or '未设置'}")
    
    def _render_simple_table(self, records):
        """使用简单表格渲染（无pandas版本）"""
        st.info("🔧 当前使用简化版本（无pandas支持）")
        
        # 简单表格显示
        for i, record in enumerate(records):
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 1, 2, 2, 1])
                
                with col1:
                    st.write(f"**{record.training_date}** 第{record.hour}小时")
                with col2:
                    st.write(f"**{record.unit or '未设置'}**")
                with col3:
                    participation_rate = (record.participating_personnel / record.total_personnel * 100) if record.total_personnel and record.total_personnel > 0 else 0
                    st.write(f"参训: {record.participating_personnel or 0}/{record.total_personnel or 0} ({participation_rate:.1f}%)")
                with col4:
                    st.write(f"内容: {record.training_content or '未设置'}")
                with col5:
                    if st.button("🗑️", key=f"delete_{record.id}"):
                        try:
                            self.service.delete_training_record(record.id)
                            st.success("✅ 删除成功！")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ 删除失败: {str(e)}")
                
                # 显示更多详细信息
                with st.expander(f"详细信息 - 记录 {i+1}"):
                    info_col1, info_col2 = st.columns(2)
                    with info_col1:
                        st.write(f"**ID**: {record.id}")
                        st.write(f"**训练地点**: {record.training_location or '未设置'}")
                    with info_col2:
                        st.write(f"**组训者**: {record.instructor or '未设置'}")
                        st.write(f"**创建时间**: {record.created_at}")
                
                st.markdown("---")