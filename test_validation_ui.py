#!/usr/bin/env python3
"""
测试验证UI改进
"""

import streamlit as st
from app.services.militia_service import militia_service

st.title("🧪 验证功能测试")

st.subheader("测试验证服务")

# 测试有效数据
st.write("**测试有效数据:**")
test_data_valid = {
    "name": "张三",
    "id_number": "123456789012345678",
    "service_years": 5,
    "contact": "13800138000",
}

errors_valid = militia_service.validate_militia_data(test_data_valid)
st.write(f"错误数量: {len(errors_valid)}")
if errors_valid:
    for field, message in errors_valid.items():
        st.error(f"- {field}: {message}")
else:
    st.success("✅ 验证通过")

st.markdown("---")

# 测试无效数据
st.write("**测试无效数据:**")
test_data_invalid = {
    "name": "",  # 无效：名称为空
    "id_number": "123",  # 无效：身份证号长度不对
    "service_years": -1,  # 无效：负数
    "contact": "abc123",  # 无效：联系方式格式不正确
}

errors_invalid = militia_service.validate_militia_data(test_data_invalid)
st.write(f"错误数量: {len(errors_invalid)}")
if errors_invalid:
    for field, message in errors_invalid.items():
        st.error(f"- {field}: {message}")

st.markdown("---")

# 测试表单验证
st.subheader("表单验证演示")

with st.form("test_form"):
    name = st.text_input("姓名*", placeholder="请输入姓名")
    name_error = st.empty()

    id_number = st.text_input("身份证号", placeholder="请输入身份证号")
    id_error = st.empty()

    contact = st.text_input("联系方式", placeholder="请输入联系方式")
    contact_error = st.empty()

    service_years = st.number_input("服役年限", min_value=0, max_value=50)
    service_error = st.empty()

    submitted = st.form_submit_button("验证", type="primary")

    if submitted:
        # 清除之前的错误
        name_error.empty()
        id_error.empty()
        contact_error.empty()
        service_error.empty()

        # 验证数据
        form_data = {
            "name": name,
            "id_number": id_number if id_number.strip() else None,
            "contact": contact if contact.strip() else None,
            "service_years": service_years if service_years > 0 else None,
        }

        validation_errors = militia_service.validate_militia_data(form_data)

        if validation_errors:
            # 显示字段级错误
            if "name" in validation_errors:
                name_error.error(f"❌ {validation_errors['name']}")
            if "id_number" in validation_errors:
                id_error.error(f"❌ {validation_errors['id_number']}")
            if "contact" in validation_errors:
                contact_error.error(f"❌ {validation_errors['contact']}")
            if "service_years" in validation_errors:
                service_error.error(f"❌ {validation_errors['service_years']}")

            error_count = len(validation_errors)
            st.toast(f"⚠️ 发现 {error_count} 个验证错误", icon="⚠️")
        else:
            st.success("🎉 验证通过！")
            st.toast("✅ 表单验证成功", icon="✅")

st.markdown("---")
st.caption("此页面用于测试验证功能的UI改进效果")
