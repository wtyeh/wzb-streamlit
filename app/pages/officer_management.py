"""
专武干部管理页面 - 使用分层架构
"""
import os
from datetime import date, datetime
from typing import List

import streamlit as st

from ..models.officer import Officer
from ..services.officer_service import officer_service


class OfficerManagementPage:
    """专武干部管理页面"""
    
    def __init__(self):
        self.service = officer_service
        # 初始化session state
        if "selected_officers" not in st.session_state:
            st.session_state.selected_officers = []
    
    def render(self):
        """渲染页面"""
        st.header("👥 专武干部管理")

        try:
            # 加载数据
            officers = self.service.get_all_officers()
            
            # 数据表格
            if officers:
                self._render_officers_table(officers)
            else:
                # 仍在顶部显示操作按钮区域，但没有数据时
                col1, col2, col3, col4, col5 = st.columns([1.2, 1, 1, 1, 1.5])
                
                with col1:
                    if st.button("➕ 添加", type="primary"):
                        self._show_add_dialog()
                
                with col2:
                    st.button("✏️ 编辑", disabled=True, help="无数据可编辑")
                
                with col3:
                    st.button("🗑️ 删除", disabled=True, help="无数据可删除")
                
                with col4:
                    if st.button("🔄 刷新"):
                        st.rerun()
                
                with col5:
                    st.metric("总人数", 0)
                
                st.info("暂无数据，点击\"添加\"开始录入信息")
                
        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")
    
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
        
        # 统一的操作按钮行
        col1, col2, col3, col4, col5 = st.columns([1.2, 1, 1, 1, 1.5])
        
        with col1:
            if st.button("➕ 添加", type="primary", key="add_btn_table"):
                self._show_add_dialog()
        
        with col2:
            # 显示可编辑的提示或编辑按钮
            selected_count = len(st.session_state.selected_officers)
            if selected_count == 1:
                officer_id = st.session_state.selected_officers[0]
                if st.button("✏️ 编辑", key="edit_btn_table", help="编辑选中的干部信息"):
                    self._show_edit_dialog(officer_id)
            else:
                edit_disabled = selected_count != 1
                help_text = "请选择一个干部进行编辑" if selected_count == 0 else "只能编辑一个干部" if selected_count > 1 else "编辑选中的干部信息"
                st.button("✏️ 编辑", disabled=edit_disabled, key="edit_btn_table_disabled", help=help_text)
        
        with col3:
            has_selection = bool(st.session_state.selected_officers)
            if st.button("🗑️ 删除", disabled=not has_selection, key="delete_btn_table"):
                if has_selection:
                    self._show_delete_dialog()
        
        with col4:
            if st.button("🔄 刷新", key="refresh_btn_table"):
                st.rerun()
        
        with col5:
            st.metric("总人数", len(officers))
            
        # 选择状态提示
        if st.session_state.selected_officers:
            selected_count = len(st.session_state.selected_officers)
            st.info(f"已选择 {selected_count} 条数据")
    
    @st.dialog("添加专武干部", width="large")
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
            uploaded_file = st.file_uploader(
                "选择照片", 
                type=["jpg", "jpeg", "png"],
                help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB"
            )
            
            # 提交按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 保存", type="primary"):
                    try:
                        # 准备数据
                        officer_data = {
                            "name": name,
                            "birth_date": birth_date,
                            "position": position if position else None,
                            "contact": contact if contact.strip() else None,
                            "start_date": start_date,
                            "service_experience": service_experience if service_experience.strip() else None,
                            "training": training if training.strip() else None,
                            "qualification": qualification if qualification.strip() else None
                        }
                        
                        # 处理照片上传
                        if uploaded_file:
                            photo_path = self.service.save_uploaded_photo(uploaded_file)
                            officer_data["photo"] = photo_path
                            st.image(photo_path, caption="照片预览", width=200)
                            st.success("照片上传成功")
                        
                        # 验证数据
                        errors = self.service.validate_officer_data(officer_data)
                        if errors:
                            for error in errors:
                                st.error(error)
                            return
                        
                        # 保存数据
                        new_officer = self.service.create_officer(officer_data)
                        st.success(f"✅ 专武干部 {new_officer.name} 添加成功！")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ 添加失败: {str(e)}")
            
            with col2:
                if st.form_submit_button("❌ 取消"):
                    st.rerun()
    
    @st.dialog("编辑专武干部", width="large")
    def _show_edit_dialog(self, officer_id: int):
        """显示编辑对话框"""
        try:
            officer = self.service.get_officer_by_id(officer_id)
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
                    uploaded_file = st.file_uploader(
                        "更换照片", 
                        type=["jpg", "jpeg", "png"],
                        help="选择新照片替换当前照片，支持JPG、JPEG、PNG格式"
                    )
                    new_photo_path = officer.photo
                    
                    if uploaded_file:
                        try:
                            new_photo_path = self.service.save_uploaded_photo(uploaded_file, officer.id)
                            st.image(new_photo_path, caption="新照片预览", width=200)
                            st.success("新照片已准备保存")
                        except Exception as e:
                            st.error(f"照片上传失败: {str(e)}")
                
                # 操作按钮
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.form_submit_button("💾 保存", type="primary"):
                        try:
                            # 准备更新数据
                            officer_data = {
                                "name": name,
                                "photo": new_photo_path,
                                "birth_date": birth_date,
                                "position": position if position else None,
                                "contact": contact if contact.strip() else None,
                                "start_date": start_date,
                                "service_experience": service_experience if service_experience.strip() else None,
                                "training": training if training.strip() else None,
                                "qualification": qualification if qualification.strip() else None
                            }
                            
                            # 验证数据
                            errors = self.service.validate_officer_data(officer_data)
                            if errors:
                                for error in errors:
                                    st.error(error)
                                return
                            
                            # 更新数据
                            updated_officer = self.service.update_officer(officer.id, officer_data)
                            st.success(f"✅ {updated_officer.name} 信息更新成功！")
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"❌ 更新失败: {str(e)}")
                
                with col2:
                    if st.form_submit_button("🗑️ 删除"):
                        if st.checkbox("确认删除"):
                            try:
                                success = self.service.delete_officer(officer.id)
                                if success:
                                    st.success("✅ 删除成功！")
                                    st.rerun()
                                else:
                                    st.error("❌ 删除失败")
                            except Exception as e:
                                st.error(f"❌ 删除失败: {str(e)}")
                
                with col3:
                    if st.form_submit_button("❌ 取消"):
                        st.rerun()
                        
        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")
    
    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_officers
        
        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return
        
        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")
        
        try:
            # 显示将要删除的记录
            officers_to_delete = []
            for officer_id in selected_ids:
                officer = self.service.get_officer_by_id(officer_id)
                if officer:
                    officers_to_delete.append(officer)
            
            for officer in officers_to_delete:
                st.write(f"• {officer.name} ({officer.position or '未设置职务'})")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🗑️ 确认删除", type="primary"):
                    try:
                        deleted_count = self.service.delete_officers_batch(selected_ids)
                        if deleted_count > 0:
                            st.success(f"✅ 已删除 {deleted_count} 条记录")
                            st.session_state.selected_officers = []
                            st.rerun()
                        else:
                            st.error("❌ 删除失败，请重试")
                    except Exception as e:
                        st.error(f"❌ 批量删除失败: {str(e)}")
            
            with col2:
                if st.button("❌ 取消"):
                    st.rerun()
                    
        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")
