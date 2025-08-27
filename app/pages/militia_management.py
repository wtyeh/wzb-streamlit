"""
基干民兵管理页面
"""
from datetime import date, datetime
from typing import Optional

import pandas as pd
import streamlit as st

from ..services.militia_service import militia_service


class MilitiaManagementPage:
    """基干民兵管理页面类"""
    
    def __init__(self):
        self.service = militia_service
    
    def render(self):
        """渲染页面"""
        st.header("🎖️ 基干民兵一览表")
        
        # 功能按钮行
        col1, col2, col3, col4 = st.columns([2, 2, 2, 6])
        
        with col1:
            if st.button("➕ 添加民兵", use_container_width=True):
                st.session_state.show_add_dialog = True
        
        with col2:
            if st.button("🔄 刷新数据", use_container_width=True):
                st.rerun()
        
        with col3:
            selected_position = st.selectbox(
                "筛选部职别",
                ["全部", "连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"],
                key="position_filter"
            )
        
        # 获取基干民兵数据
        try:
            if selected_position == "全部":
                militias = self.service.get_all_militias()
            else:
                militias = self.service.get_militias_by_position(selected_position)
            
            if militias:
                self._render_militia_table(militias)
            else:
                st.info("📋 暂无基干民兵数据，请点击上方按钮添加")
                
        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")
        
        # 渲染对话框
        self._render_dialogs()
    
    def _render_militia_table(self, militias):
        """渲染基干民兵表格"""
        st.subheader(f"📊 共 {len(militias)} 名基干民兵")
        
        # 准备表格数据
        table_data = []
        for militia in militias:
            table_data.append({
                "序号": militia.id,
                "照片": "📷" if militia.photo else "🚫",
                "姓名": militia.name,
                "部职别": militia.position or "未设置",
                "所在单位": militia.unit or "未设置",
                "联系方式": militia.contact or "未设置",
                "入伍时间": militia.enlist_date.strftime('%Y-%m-%d') if militia.enlist_date else "未设置",
                "专业特长": militia.specialty or "未设置"
            })
        
        # 显示表格
        df = pd.DataFrame(table_data)
        
        # 使用dataframe显示，支持排序
        event = st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row"
        )
        
        # 处理选中的行
        if len(event.selection.rows) > 0:
            selected_index = event.selection.rows[0]
            selected_militia = militias[selected_index]
            self._render_militia_detail(selected_militia)
    
    def _render_militia_detail(self, militia):
        """渲染基干民兵详细信息"""
        st.subheader(f"👤 {militia.name} - 详细信息")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # 显示照片
            if militia.photo:
                try:
                    st.image(militia.photo, caption=f"{militia.name}的照片", width=200)
                except:
                    st.warning("照片加载失败")
            else:
                st.info("暂无照片")
        
        with col2:
            # 基本信息
            st.write("**基本信息**")
            info_col1, info_col2 = st.columns(2)
            
            with info_col1:
                st.write(f"**姓名:** {militia.name}")
                st.write(f"**部职别:** {militia.position or '未设置'}")
                st.write(f"**所在单位:** {militia.unit or '未设置'}")
                st.write(f"**联系方式:** {militia.contact or '未设置'}")
            
            with info_col2:
                st.write(f"**出生年月:** {militia.birth_date.strftime('%Y-%m-%d') if militia.birth_date else '未设置'}")
                st.write(f"**身份证号:** {militia.id_number or '未设置'}")
                st.write(f"**入伍时间:** {militia.enlist_date.strftime('%Y-%m-%d') if militia.enlist_date else '未设置'}")
                st.write(f"**服役年限:** {militia.service_years or '未设置'}年")
        
        # 详细信息
        if militia.address:
            st.write(f"**家庭住址:** {militia.address}")
        
        if militia.specialty:
            st.write(f"**专业特长:** {militia.specialty}")
        
        if militia.training_record:
            st.write("**训练记录:**")
            st.text_area("", militia.training_record, height=100, disabled=True, key=f"training_{militia.id}")
        
        # 操作按钮
        button_col1, button_col2, button_col3 = st.columns(3)
        
        with button_col1:
            if st.button("✏️ 编辑", key=f"edit_{militia.id}"):
                st.session_state.edit_militia = militia
                st.session_state.show_edit_dialog = True
                st.rerun()
        
        with button_col2:
            if st.button("📷 更换照片", key=f"photo_{militia.id}"):
                st.session_state.photo_militia = militia
                st.session_state.show_photo_dialog = True
                st.rerun()
        
        with button_col3:
            if st.button("🗑️ 删除", key=f"delete_{militia.id}"):
                st.session_state.delete_militia = militia
                st.session_state.show_delete_dialog = True
                st.rerun()
    
    def _render_dialogs(self):
        """渲染各种对话框"""
        # 添加基干民兵对话框
        if st.session_state.get("show_add_dialog", False):
            self._render_add_dialog()
        
        # 编辑基干民兵对话框
        if st.session_state.get("show_edit_dialog", False):
            self._render_edit_dialog()
        
        # 照片上传对话框
        if st.session_state.get("show_photo_dialog", False):
            self._render_photo_dialog()
        
        # 删除确认对话框
        if st.session_state.get("show_delete_dialog", False):
            self._render_delete_dialog()
    
    @st.dialog("添加基干民兵", width="large")
    def _render_add_dialog(self):
        """渲染添加基干民兵对话框"""
        with st.form("add_militia_form", clear_on_submit=True):
            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名 *", placeholder="请输入姓名")
                birth_date = st.date_input("出生年月", value=None)
                position = st.selectbox("部职别", 
                    ["", "连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"])
                contact = st.text_input("联系方式", placeholder="手机号码或其他联系方式")
            
            with col2:
                id_number = st.text_input("身份证号", placeholder="18位身份证号")
                unit = st.text_input("所在单位", placeholder="请输入所在单位")
                enlist_date = st.date_input("入伍时间", value=None)
                service_years = st.number_input("服役年限", min_value=0, max_value=50, step=1)
            
            # 详细信息
            st.subheader("详细信息")
            address = st.text_area("家庭住址", placeholder="请输入家庭住址")
            specialty = st.text_area("专业特长", placeholder="请输入专业特长")
            training_record = st.text_area("训练记录", placeholder="请输入训练记录")
            
            # 照片上传
            st.subheader("照片上传")
            uploaded_file = st.file_uploader(
                "选择照片", 
                type=['png', 'jpg', 'jpeg'],
                help="请选择PNG、JPG或JPEG格式的图片文件，建议大小不超过5MB"
            )
            
            # 提交按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("✅ 保存", use_container_width=True):
                    self._handle_add_militia(
                        name, birth_date, id_number, position, unit, contact, 
                        address, enlist_date, service_years, specialty, 
                        training_record, uploaded_file
                    )
            
            with col2:
                if st.form_submit_button("❌ 取消", use_container_width=True):
                    st.session_state.show_add_dialog = False
                    st.rerun()

    @st.dialog("编辑基干民兵", width="large")
    def _render_edit_dialog(self):
        """渲染编辑基干民兵对话框"""
        militia = st.session_state.get("edit_militia")
        if not militia:
            st.session_state.show_edit_dialog = False
            st.rerun()
            return
        
        with st.form("edit_militia_form"):
            # 基本信息
            st.subheader("基本信息")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名 *", value=militia.name)
                birth_date = st.date_input("出生年月", value=militia.birth_date)
                position = st.selectbox("部职别", 
                    ["", "连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"],
                    index=0 if not militia.position else ["", "连长", "副连长", "排长", "副排长", "班长", "副班长", "战士", "炊事员", "卫生员", "通讯员", "驾驶员"].index(militia.position))
                contact = st.text_input("联系方式", value=militia.contact or "")
            
            with col2:
                id_number = st.text_input("身份证号", value=militia.id_number or "")
                unit = st.text_input("所在单位", value=militia.unit or "")
                enlist_date = st.date_input("入伍时间", value=militia.enlist_date)
                service_years = st.number_input("服役年限", min_value=0, max_value=50, step=1, value=militia.service_years or 0)
            
            # 详细信息
            st.subheader("详细信息")
            address = st.text_area("家庭住址", value=militia.address or "")
            specialty = st.text_area("专业特长", value=militia.specialty or "")
            training_record = st.text_area("训练记录", value=militia.training_record or "")
            
            # 提交按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("✅ 保存", use_container_width=True):
                    self._handle_edit_militia(
                        militia.id, name, birth_date, id_number, position, unit, contact, 
                        address, enlist_date, service_years, specialty, training_record
                    )
            
            with col2:
                if st.form_submit_button("❌ 取消", use_container_width=True):
                    st.session_state.show_edit_dialog = False
                    st.session_state.pop("edit_militia", None)
                    st.rerun()
    
    @st.dialog("上传照片")
    def _render_photo_dialog(self):
        """渲染照片上传对话框"""
        militia = st.session_state.get("photo_militia")
        if not militia:
            st.session_state.show_photo_dialog = False
            st.rerun()
            return
        
        st.write(f"为 **{militia.name}** 上传照片")
        
        # 当前照片
        if militia.photo:
            st.write("当前照片:")
            try:
                st.image(militia.photo, width=200)
            except:
                st.warning("当前照片加载失败")
        
        # 文件上传
        uploaded_file = st.file_uploader(
            "选择新照片", 
            type=['png', 'jpg', 'jpeg'],
            help="选择新照片替换当前照片，支持PNG、JPG、JPEG格式"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ 上传", disabled=not uploaded_file, use_container_width=True):
                self._handle_upload_photo(militia.id, uploaded_file)
        
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.session_state.show_photo_dialog = False
                st.session_state.pop("photo_militia", None)
                st.rerun()
    
    @st.dialog("确认删除")
    def _render_delete_dialog(self):
        """渲染删除确认对话框"""
        militia = st.session_state.get("delete_militia")
        if not militia:
            st.session_state.show_delete_dialog = False
            st.rerun()
            return
        
        st.warning(f"确定要删除基干民兵 **{militia.name}** 吗？")
        st.write("此操作不可恢复！")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ 确认删除", use_container_width=True):
                self._handle_delete_militia(militia.id)
        
        with col2:
            if st.button("❌ 取消", use_container_width=True):
                st.session_state.show_delete_dialog = False
                st.session_state.pop("delete_militia", None)
                st.rerun()
    
    def _handle_add_militia(self, name, birth_date, id_number, position, unit, contact, 
                           address, enlist_date, service_years, specialty, training_record, uploaded_file):
        """处理添加基干民兵"""
        try:
            # 验证必填字段
            if not name or not name.strip():
                st.error("请输入姓名")
                return
            
            # 准备数据
            militia_data = {
                "name": name.strip(),
                "birth_date": birth_date,
                "id_number": id_number.strip() if id_number else None,
                "position": position if position else None,
                "unit": unit.strip() if unit else None,
                "contact": contact.strip() if contact else None,
                "address": address.strip() if address else None,
                "enlist_date": enlist_date,
                "service_years": service_years if service_years > 0 else None,
                "specialty": specialty.strip() if specialty else None,
                "training_record": training_record.strip() if training_record else None
            }
            
            # 保存照片
            if uploaded_file:
                try:
                    photo_path = self.service.save_uploaded_photo(uploaded_file)
                    militia_data["photo"] = photo_path
                except Exception as e:
                    st.error(f"照片上传失败: {str(e)}")
                    return
            
            # 创建基干民兵
            self.service.create_militia(militia_data)
            
            st.success(f"成功添加基干民兵: {name}")
            st.session_state.show_add_dialog = False
            st.rerun()
            
        except Exception as e:
            st.error(f"添加失败: {str(e)}")
    
    def _handle_edit_militia(self, militia_id, name, birth_date, id_number, position, unit, contact, 
                            address, enlist_date, service_years, specialty, training_record):
        """处理编辑基干民兵"""
        try:
            # 验证必填字段
            if not name or not name.strip():
                st.error("请输入姓名")
                return
            
            # 准备数据
            militia_data = {
                "name": name.strip(),
                "birth_date": birth_date,
                "id_number": id_number.strip() if id_number else None,
                "position": position if position else None,
                "unit": unit.strip() if unit else None,
                "contact": contact.strip() if contact else None,
                "address": address.strip() if address else None,
                "enlist_date": enlist_date,
                "service_years": service_years if service_years > 0 else None,
                "specialty": specialty.strip() if specialty else None,
                "training_record": training_record.strip() if training_record else None
            }
            
            # 更新基干民兵
            self.service.update_militia(militia_id, militia_data)
            
            st.success(f"成功更新基干民兵: {name}")
            st.session_state.show_edit_dialog = False
            st.session_state.pop("edit_militia", None)
            st.rerun()
            
        except Exception as e:
            st.error(f"更新失败: {str(e)}")
    
    def _handle_upload_photo(self, militia_id, uploaded_file):
        """处理照片上传"""
        try:
            # 保存照片
            photo_path = self.service.save_uploaded_photo(uploaded_file, militia_id)
            
            # 更新基干民兵照片
            militia = self.service.get_militia_by_id(militia_id)
            militia_data = militia.to_dict()
            militia_data["photo"] = photo_path
            
            self.service.update_militia(militia_id, militia_data)
            
            st.success("照片上传成功！")
            st.session_state.show_photo_dialog = False
            st.session_state.pop("photo_militia", None)
            st.rerun()
            
        except Exception as e:
            st.error(f"照片上传失败: {str(e)}")
    
    def _handle_delete_militia(self, militia_id):
        """处理删除基干民兵"""
        try:
            self.service.delete_militia(militia_id)
            st.success("基干民兵删除成功！")
            st.session_state.show_delete_dialog = False
            st.session_state.pop("delete_militia", None)
            st.rerun()
            
        except Exception as e:
            st.error(f"删除失败: {str(e)}")
