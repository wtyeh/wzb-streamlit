#!/usr/bin/env python3
"""
民兵军事训练统计表测试版 - 不使用pandas
"""

import streamlit as st
from datetime import datetime, timedelta
import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.models.training_record import TrainingRecord
from app.services.training_record_service import TrainingRecordService

st.set_page_config(
    page_title="民兵军事训练统计表测试版",
    page_icon="🎯",
    layout="wide"
)

def main():
    st.title("🎯 民兵军事训练统计表")
    st.markdown("---")
    
    # 简单的表格显示
    st.subheader("📊 训练记录管理")
    
    try:
        service = TrainingRecordService()
        
        # 添加新记录
        with st.expander("➕ 添加新的训练记录", expanded=False):
            with st.form("add_record_form"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    date = st.date_input("训练日期", datetime.now().date())
                    hour = st.number_input("小时", min_value=1, max_value=24, value=1)
                    unit = st.text_input("参训分队")
                
                with col2:
                    total_personnel = st.number_input("编制人数", min_value=0, value=0)
                    participating_personnel = st.number_input("参训人数", min_value=0, value=0)
                    training_content = st.text_input("训练内容")
                
                with col3:
                    training_location = st.text_input("训练地点")
                    instructor = st.text_input("组训者")
                
                submitted = st.form_submit_button("添加记录")
                
                if submitted:
                    try:
                        new_record = TrainingRecord(
                            training_date=date,
                            hour=hour,
                            unit=unit,
                            total_personnel=total_personnel,
                            participating_personnel=participating_personnel,
                            training_content=training_content,
                            training_location=training_location,
                            instructor=instructor
                        )
                        service.create_record(new_record)
                        st.success("✅ 训练记录添加成功！")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ 添加失败: {str(e)}")
        
        # 日期范围过滤
        st.subheader("📅 过滤条件")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_date = st.date_input("开始日期", datetime.now().date() - timedelta(days=7))
        with col2:
            end_date = st.date_input("结束日期", datetime.now().date())
        with col3:
            if st.button("🔍 查询记录"):
                st.rerun()
        
        # 获取记录
        try:
            records = service.get_records_by_date_range(start_date, end_date)
            
            if not records:
                st.info("📭 指定日期范围内没有训练记录")
                return
            
            st.subheader(f"📋 训练记录 (共 {len(records)} 条)")
            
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
                                service.delete_record(record.id)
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
            
            # 统计信息
            st.subheader("📊 统计信息")
            total_records = len(records)
            total_personnel = sum(r.total_personnel or 0 for r in records)
            total_participating = sum(r.participating_personnel or 0 for r in records)
            avg_participation_rate = (total_participating / total_personnel * 100) if total_personnel > 0 else 0
            
            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
            with metric_col1:
                st.metric("总记录数", total_records)
            with metric_col2:
                st.metric("总编制人数", total_personnel)
            with metric_col3:
                st.metric("总参训人数", total_participating)
            with metric_col4:
                st.metric("平均参训率", f"{avg_participation_rate:.1f}%")
                
        except Exception as e:
            st.error(f"❌ 获取记录失败: {str(e)}")
            
    except Exception as e:
        st.error(f"❌ 服务初始化失败: {str(e)}")
        st.write("请检查数据库连接是否正常")

if __name__ == "__main__":
    main()
