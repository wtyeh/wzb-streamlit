"""
专武干部管理页面 - 简化版本（无pandas依赖）
"""
import os
from datetime import date, datetime
from typing import List

import streamlit as st

from ..database import get_database
from ..models.officer import Officer


class OfficerManagementPage:
    """专武干部管理页面"""
    
    def __init__(self):
        self.db = get_database()
        # 初始化session state
        if "selected_officers" not in st.session_state:
            st.session_state.selected_officers = []
    
    def render(self):
        """渲染页面"""
        st.header("👥 专武干部管理")
        
        # 加载数据
        officers = self.db.get_all_officers()
        
        # 操作按钮区域
        col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
        
        with col1:
            if st.button("➕ 添加干部", type="primary"):
                self._show_add_dialog()
        
        with col2:
            if st.button("🗑️ 批量删除") and st.session_state.selected_officers:
                self._show_delete_dialog()
        
        with col3:
            if st.button("🔄 刷新"):
                st.rerun()
        
        with col4:
            st.metric("总人数", len(officers))
        
        # 数据表格
        if officers:
            self._render_officers_table(officers)
        else:
            st.info("暂无专武干部数据，点击\"添加干部\"开始录入信息")
    
    def _render_officers_table(self, officers: List[Officer]):
        """渲染干部数据表格"""
        # 创建表格数据
        data = []
        for i, officer in enumerate(officers):
            data.append({
                "选择": False,
                "序号": i + 1,
                "ID": officer.id,
                "照片": officer.photo or "",
                "姓名": officer.name,
                "出生年月": officer.birth_date.strftime('%Y-%m-%d') if officer.birth_date else "",
                "职务": officer.position or "",
                "联系方式": officer.contact or "",
                "任职时间": officer.start_date.strftime('%Y-%m-%d') if officer.start_date else "",
            })
        
        # 配置列
        column_config = {
            "选择": st.column_config.CheckboxColumn("选择", width="small"),
            "序号": st.column_config.NumberColumn("序号", width="small"),
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "照片": st.column_config.ImageColumn("照片", width="small"),
            "姓名": st.column_config.TextColumn("姓名", width="medium"),
            "出生年月": st.column_config.TextColumn("出生年月", width="small"),
            "职务": st.column_config.TextColumn("职务", width="medium"),
            "联系方式": st.column_config.TextColumn("联系方式", width="medium"),
            "任职时间": st.column_config.TextColumn("任职时间", width="small"),
        }
        
        # 数据编辑器
        edited_data = st.data_editor(
            data,
            column_config=column_config,
            disabled=["序号", "ID", "照片", "姓名", "出生年月", "职务", "联系方式", "任职时间"],
            use_container_width=True,
            key="officers_table"
        )
        
        # 处理选择状态
        if edited_data is not None:
            selected_indices = [i for i, row in enumerate(edited_data) if row.get("选择", False)]
            st.session_state.selected_officers = [officers[i].id for i in selected_indices]
        
        # 操作按钮
        for i, officer in enumerate(officers):
            if st.button(f"✏️ 编辑", key=f"edit_{officer.id}", help="编辑干部信息"):
                self._show_edit_dialog(officer.id)
    
    @st.dialog("添加专武干部")
    def _show_add_dialog(self):
        """显示添加对话框"""
        st.subheader("新增专武干部信息")
        
        with st.form("add_officer_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名*", placeholder="请输入姓名")
                birth_date = st.date_input("出生年月", value=None)
                position = st.selectbox("职务", ["", "武装部教导员", "武装部部长", "武装部干事"])
            
            with col2:
                contact = st.text_input("联系方式", placeholder="请输入联系方式")
                start_date = st.date_input("任职时间", value=None)
            
            # 详细信息
            service_experience = st.text_area("服役经历", placeholder="请输入服役经历")
            training = st.text_area("培训情况", placeholder="请输入培训情况")
            qualification = st.text_area("资格认证情况", placeholder="请输入资格认证情况")
            
            # 照片上传
            st.subheader("照片上传")
            uploaded_file = st.file_uploader("选择照片", type=["jpg", "jpeg", "png"])
            
            photo_path = None
            if uploaded_file:
                # 保存上传的文件
                upload_dir = "uploads/officers"
                os.makedirs(upload_dir, exist_ok=True)
                
                file_extension = uploaded_file.name.split(".")[-1]
                filename = f"officer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
                photo_path = os.path.join(upload_dir, filename)
                
                with open(photo_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                st.image(photo_path, caption="照片预览", width=200)
                st.success("照片上传成功")
            
            # 提交按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 保存", type="primary"):
                    if name.strip():
                        officer = Officer(
                            name=name.strip(),
                            photo=photo_path,
                            birth_date=birth_date,
                            position=position if position else None,
                            contact=contact.strip() if contact.strip() else None,
                            start_date=start_date,
                            service_experience=service_experience.strip() if service_experience.strip() else None,
                            training=training.strip() if training.strip() else None,
                            qualification=qualification.strip() if qualification.strip() else None
                        )
                        
                        officer_id = self.db.add_officer(officer)
                        if officer_id:
                            st.success("✅ 专武干部信息添加成功！")
                            st.rerun()
                        else:
                            st.error("❌ 添加失败，请重试")
                    else:
                        st.error("姓名为必填项")
            
            with col2:
                if st.form_submit_button("❌ 取消"):
                    st.rerun()
    
    @st.dialog("编辑专武干部")
    def _show_edit_dialog(self, officer_id: int):
        """显示编辑对话框"""
        officer = self.db.get_officer_by_id(officer_id)
        if not officer:
            st.error("未找到该干部信息")
            return
        
        st.subheader(f"编辑专武干部信息 - {officer.name}")
        
        with st.form("edit_officer_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名*", value=officer.name)
                birth_date = st.date_input("出生年月", value=officer.birth_date)
                position = st.selectbox(
                    "职务", 
                    ["", "武装部教导员", "武装部部长", "武装部干事"],
                    index=["", "武装部教导员", "武装部部长", "武装部干事"].index(officer.position or "")
                )
            
            with col2:
                contact = st.text_input("联系方式", value=officer.contact or "")
                start_date = st.date_input("任职时间", value=officer.start_date)
            
            # 详细信息
            service_experience = st.text_area("服役经历", value=officer.service_experience or "")
            training = st.text_area("培训情况", value=officer.training or "")
            qualification = st.text_area("资格认证情况", value=officer.qualification or "")
            
            # 照片管理
            st.subheader("照片管理")
            col1, col2 = st.columns(2)
            
            with col1:
                if officer.photo and os.path.exists(officer.photo):
                    st.image(officer.photo, caption="当前照片", width=200)
                else:
                    st.info("暂无照片")
            
            with col2:
                uploaded_file = st.file_uploader("更换照片", type=["jpg", "jpeg", "png"])
                new_photo_path = officer.photo
                
                if uploaded_file:
                    upload_dir = "uploads/officers"
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    file_extension = uploaded_file.name.split(".")[-1]
                    filename = f"officer_{officer.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
                    new_photo_path = os.path.join(upload_dir, filename)
                    
                    with open(new_photo_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    st.image(new_photo_path, caption="新照片预览", width=200)
                    st.success("新照片已准备保存")
            
            # 操作按钮
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.form_submit_button("💾 保存", type="primary"):
                    if name.strip():
                        officer.name = name.strip()
                        officer.photo = new_photo_path
                        officer.birth_date = birth_date
                        officer.position = position if position else None
                        officer.contact = contact.strip() if contact.strip() else None
                        officer.start_date = start_date
                        officer.service_experience = service_experience.strip() if service_experience.strip() else None
                        officer.training = training.strip() if training.strip() else None
                        officer.qualification = qualification.strip() if qualification.strip() else None
                        
                        if self.db.update_officer(officer):
                            st.success("✅ 信息更新成功！")
                            st.rerun()
                        else:
                            st.error("❌ 更新失败，请重试")
                    else:
                        st.error("姓名为必填项")
            
            with col2:
                if st.form_submit_button("🗑️ 删除"):
                    if st.checkbox("确认删除"):
                        if self.db.delete_officer(officer.id):
                            st.success("✅ 删除成功！")
                            st.rerun()
                        else:
                            st.error("❌ 删除失败，请重试")
            
            with col3:
                if st.form_submit_button("❌ 取消"):
                    st.rerun()
    
    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_officers
        
        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return
        
        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")
        
        # 显示将要删除的记录
        officers_to_delete = [self.db.get_officer_by_id(oid) for oid in selected_ids]
        officers_to_delete = [o for o in officers_to_delete if o is not None]
        
        for officer in officers_to_delete:
            st.write(f"• {officer.name} ({officer.position or '未设置职务'})")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ 确认删除", type="primary"):
                deleted_count = self.db.delete_officers(selected_ids)
                if deleted_count > 0:
                    st.success(f"✅ 已删除 {deleted_count} 条记录")
                    st.session_state.selected_officers = []
                    st.rerun()
                else:
                    st.error("❌ 删除失败，请重试")
        
        with col2:
            if st.button("❌ 取消"):
                st.rerun()
