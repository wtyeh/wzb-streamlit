#!/usr/bin/env python3
"""
测试完整的表单验证交互
"""

import sys
from pathlib import Path

import streamlit as st

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.militia_service import militia_service

st.set_page_config(page_title="表单验证测试", page_icon="🧪", layout="wide")

st.title("🧪 完整表单验证测试")

st.markdown(
    """
这个页面测试了我们改进的验证交互方式：
- ✅ 动态错误占位符
- ✅ 字段级错误显示
- ✅ Toast通知
- ✅ 表单数据持久化
"""
)

# 初始化session state
if "test_form_data" not in st.session_state:
    st.session_state.test_form_data = {}

st.subheader("📋 模拟添加民兵表单")

with st.form("test_militia_form", clear_on_submit=False):
    col1, col2, col3 = st.columns(3)

    with col1:
        # 姓名字段
        name = st.text_input(
            "姓名*",
            value=st.session_state.test_form_data.get("name", ""),
            placeholder="请输入姓名",
        )
        name_error_placeholder = st.empty()  # 错误占位符

        # 性别
        gender_options = ["", "男", "女"]
        gender_index = 0
        if st.session_state.test_form_data.get("gender") in gender_options:
            gender_index = gender_options.index(
                st.session_state.test_form_data.get("gender")
            )
        gender = st.selectbox(
            "性别",
            gender_options,
            index=gender_index,
        )

    with col2:
        # 身份证号字段
        id_number = st.text_input(
            "身份证号",
            value=st.session_state.test_form_data.get("id_number", ""),
            placeholder="请输入身份证号",
        )
        id_number_error_placeholder = st.empty()  # 错误占位符

        # 政治面貌
        political_options = ["", "中共党员", "共青团员", "群众"]
        political_index = 0
        if st.session_state.test_form_data.get("political_status") in political_options:
            political_index = political_options.index(
                st.session_state.test_form_data.get("political_status")
            )
        political_status = st.selectbox(
            "政治面貌",
            political_options,
            index=political_index,
        )

    with col3:
        # 联系方式字段
        contact = st.text_input(
            "联系方式",
            value=st.session_state.test_form_data.get("contact", ""),
            placeholder="请输入联系方式",
        )
        contact_error_placeholder = st.empty()  # 错误占位符

        # 服役年限字段
        service_years = st.number_input(
            "服役年限",
            value=st.session_state.test_form_data.get("service_years", 0),
            min_value=0,
            max_value=50,
            step=1,
        )
        service_years_error_placeholder = st.empty()  # 错误占位符

    # 提交按钮
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
    with col2:
        submit_button = st.form_submit_button(
            "💾 验证表单", type="primary", use_container_width=True
        )
    with col4:
        clear_button = st.form_submit_button("🗑️ 清除数据", use_container_width=True)

    # 表单提交处理
    if submit_button:
        # 准备数据进行验证
        militia_data = {
            "name": name,
            "id_number": id_number if id_number.strip() else None,
            "gender": gender if gender else None,
            "political_status": political_status if political_status else None,
            "contact": contact if contact.strip() else None,
            "service_years": service_years if service_years > 0 else None,
        }

        # 验证数据
        validation_errors = militia_service.validate_militia_data(militia_data)

        # 清除之前的错误信息
        name_error_placeholder.empty()
        id_number_error_placeholder.empty()
        contact_error_placeholder.empty()
        service_years_error_placeholder.empty()

        if validation_errors:
            # 显示字段级错误信息
            if "name" in validation_errors:
                name_error_placeholder.error(f"❌ {validation_errors['name']}")
            if "id_number" in validation_errors:
                id_number_error_placeholder.error(
                    f"❌ {validation_errors['id_number']}"
                )
            if "contact" in validation_errors:
                contact_error_placeholder.error(f"❌ {validation_errors['contact']}")
            if "service_years" in validation_errors:
                service_years_error_placeholder.error(
                    f"❌ {validation_errors['service_years']}"
                )

            # 使用toast显示总体提示
            error_count = len(validation_errors)
            st.toast(f"⚠️ 发现 {error_count} 个验证错误，请检查表单", icon="⚠️")

            # 保存当前表单数据到session state
            st.session_state.test_form_data = {
                "name": name,
                "id_number": id_number,
                "gender": gender,
                "political_status": political_status,
                "contact": contact,
                "service_years": service_years,
            }
        else:
            st.success("🎉 表单验证通过！")
            st.toast("✅ 所有字段验证成功", icon="✅")

            # 显示提交的数据
            st.subheader("📊 提交的数据")
            st.json(militia_data)

            # 清除表单数据
            st.session_state.test_form_data = {}

    elif clear_button:
        # 清除表单数据
        st.session_state.test_form_data = {}
        st.toast("🗑️ 表单数据已清除", icon="ℹ️")
        st.rerun()

# 测试用例
st.markdown("---")
st.subheader("🔧 快速测试用例")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📝 填入有效数据", use_container_width=True):
        st.session_state.test_form_data = {
            "name": "张三",
            "id_number": "123456789012345678",
            "gender": "男",
            "political_status": "中共党员",
            "contact": "13800138000",
            "service_years": 5,
        }
        st.rerun()

with col2:
    if st.button("❌ 填入无效数据", use_container_width=True):
        st.session_state.test_form_data = {
            "name": "",  # 无效：名称为空
            "id_number": "123",  # 无效：身份证号长度不对
            "gender": "男",
            "political_status": "群众",
            "contact": "abc123",  # 无效：联系方式格式不正确
            "service_years": 0,
        }
        st.rerun()

with col3:
    if st.button("🔄 清空所有数据", use_container_width=True):
        st.session_state.test_form_data = {}
        st.rerun()

# 显示当前表单数据状态
if st.session_state.test_form_data:
    st.subheader("💾 当前表单数据状态")
    st.json(st.session_state.test_form_data)

st.markdown("---")
st.caption("这个测试页面演示了改进的验证交互方式，包括动态错误显示和用户友好的反馈。")
st.caption("这个测试页面演示了改进的验证交互方式，包括动态错误显示和用户友好的反馈。")
