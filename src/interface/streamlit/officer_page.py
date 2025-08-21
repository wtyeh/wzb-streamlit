import asyncio
import os
from datetime import date, datetime
from typing import List

import pandas as pd
import streamlit as st

from ...domain.entities.officer import Officer
from ...infrastructure.database.officer_repository_orm import OfficerRepository


class OfficerPage:
    """专武干部管理页面"""

    def __init__(self):
        pass

    async def render(self):
        """渲染页面"""
        st.title("专武干部情况管理")
        
        # 显示数据列表和操作
        await self._render_officer_data_table()

    async def _get_repository(self) -> OfficerRepository:
        """获取仓库实例"""
        return OfficerRepository()

    async def _render_officer_data_table(self):
        """渲染专武干部数据表格，支持分页、批量删除、编辑等功能"""
        st.header("专武干部数据管理")
        
        repo = await self._get_repository()
        officers = await repo.get_all()
        
        # 分页设置
        page_size = st.selectbox("每页显示条数", [10, 20, 50, 100], index=1)
        
        if not officers:
            st.info("暂无专武干部数据")
            if st.button("➕ 添加第一个专武干部", type="primary"):
                self._show_add_dialog()
            return
            
        total_pages = (len(officers) - 1) // page_size + 1
        
        col1, col2, col3 = st.columns([2, 2, 2])
        with col1:
            page_num = st.number_input("页码", min_value=1, max_value=total_pages, value=1)
        with col2:
            st.metric("总记录数", len(officers))
        with col3:
            st.metric("总页数", total_pages)
        
        # 计算分页数据
        start_idx = (page_num - 1) * page_size
        end_idx = min(start_idx + page_size, len(officers))
        page_officers = officers[start_idx:end_idx]
        
        # 转换为DataFrame
        data = []
        for officer in page_officers:
            # 确保日期字段类型正确，避免前端JavaScript错误
            birth_date = None
            if officer.birth_date:
                if isinstance(officer.birth_date, date):
                    birth_date = officer.birth_date
                elif isinstance(officer.birth_date, str):
                    try:
                        birth_date = datetime.strptime(officer.birth_date, '%Y-%m-%d').date()
                    except:
                        birth_date = None
            
            start_date = None
            if officer.start_date:
                if isinstance(officer.start_date, date):
                    start_date = officer.start_date
                elif isinstance(officer.start_date, str):
                    try:
                        start_date = datetime.strptime(officer.start_date, '%Y-%m-%d').date()
                    except:
                        start_date = None
            
            data.append({
                "选择": False,  # 用于批量选择
                "ID": officer.id,
                "照片": officer.photo or "",
                "姓名": officer.name or "",
                "出生年月": birth_date.strftime('%Y-%m-%d') if birth_date else "",
                "职务": officer.position or "",
                "联系方式": officer.contact or "",
                "任职时间": start_date.strftime('%Y-%m-%d') if start_date else "",
                "服役经历": officer.service_experience or "",
                "培训情况": officer.training or "",
                "资格认证情况": officer.qualification or ""
            })
        
        # 操作按钮区域
        col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
        with col1:
            if st.button("➕ 添加", type="primary"):
                self._show_add_dialog()
        
        with col2:
            if st.button("🗑️ 删除选中"):
                if "selected_for_deletion" in st.session_state and st.session_state.selected_for_deletion:
                    self._show_batch_delete_dialog()
        
        with col3:
            if st.button("� 刷新"):
                st.rerun()
        
        # 数据表格
        edited_df = st.data_editor(
            data,
            column_config={
                "选择": st.column_config.CheckboxColumn("选择", width="small"),
                "ID": st.column_config.LinkColumn(
                    "ID",
                    help="点击查看详细信息",
                    width="small"
                ),
                "照片": st.column_config.ImageColumn(
                    "照片",
                    help="点击查看大图",
                    width="small"
                ),
                "姓名": st.column_config.TextColumn("姓名", width="small"),
                "出生年月": st.column_config.DateColumn("出生年月", width="small"),
                "姓名": st.column_config.TextColumn("姓名", width="small"),
                "出生年月": st.column_config.TextColumn("出生年月", width="small"),
                "职务": st.column_config.TextColumn("职务", width="small"),
                "联系方式": st.column_config.TextColumn("联系方式", width="medium"),
                "任职时间": st.column_config.TextColumn("任职时间", width="small"),
                "资格认证情况": st.column_config.TextColumn("资格认证情况", width="large")
            },
            disabled=["ID", "照片", "姓名", "出生年月", "职务", "联系方式", "任职时间", "服役经历", "培训情况", "资格认证情况"],
            use_container_width=True,
            key="officer_table",
            on_change=self._handle_table_selection
        )
        
        # 存储选中的行用于删除
        if edited_df is not None and isinstance(edited_df, pd.DataFrame):
            selected_rows = edited_df[edited_df["选择"] == True]
            if not selected_rows.empty:
                st.session_state.selected_for_deletion = selected_rows["ID"].tolist()
            else:
                st.session_state.selected_for_deletion = []
        else:
            st.session_state.selected_for_deletion = []
        
        # 处理行点击事件（编辑）
        if "officer_table" in st.session_state:
            table_state = st.session_state.officer_table
            if "edited_rows" in table_state and table_state["edited_rows"]:
                # 检查是否有行被双击或选中进行编辑
                for row_idx, changes in table_state["edited_rows"].items():
                    if "选择" not in changes:  # 不是勾选框的变化
                        officer_id = page_officers[row_idx].id
                        self._show_edit_dialog(officer_id)
        
        # 处理ID链接点击
        self._handle_id_link_clicks(page_officers)
    
    def _handle_table_selection(self):
        """处理表格选择变化"""
        pass
    
    def _handle_id_link_clicks(self, officers):
        """处理ID链接点击事件"""
        for officer in officers:
            if st.session_state.get(f"id_link_{officer.id}"):
                self._show_detail_dialog(officer.id)
                st.session_state[f"id_link_{officer.id}"] = False
    
    @st.dialog("添加专武干部")
    def _show_add_dialog(self):
        """显示添加对话框"""
        st.write("### 新增专武干部信息")
        
        with st.form("add_officer_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名*", placeholder="请输入姓名")
                birth_date = st.date_input("出生年月")
                position = st.selectbox("职务", ["", "武装部教导员", "武装部部长", "武装部干事"])
                contact = st.text_input("联系方式", placeholder="请输入联系方式")
            
            with col2:
                start_date = st.date_input("任职时间")
                service_experience = st.text_area("服役经历", placeholder="请输入服役经历")
                training = st.text_area("培训情况", placeholder="请输入培训情况")
                qualification = st.text_area("资格认证情况", placeholder="请输入资格认证情况")
            
            # 图片上传
            st.subheader("照片上传")
            uploaded_file = st.file_uploader("选择照片", type=["jpg", "jpeg", "png"])
            photo_path = ""
            
            if uploaded_file:
                import os
                save_dir = "officer_photos"
                os.makedirs(save_dir, exist_ok=True)
                photo_path = os.path.join(save_dir, uploaded_file.name)
                
                with open(photo_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                st.image(photo_path, caption="预览", width=150)
                st.success(f"图片已保存: {photo_path}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 保存", type="primary"):
                    if name:
                        asyncio.run(self._save_new_officer({
                            "name": name,
                            "photo": photo_path or None,
                            "birth_date": birth_date,
                            "position": position or None,
                            "contact": contact or None,
                            "start_date": start_date,
                            "service_experience": service_experience or None,
                            "training": training or None,
                            "qualification": qualification or None
                        }))
                        st.success("添加成功！")
                        st.rerun()
                    else:
                        st.error("姓名为必填项")
            
            with col2:
                if st.form_submit_button("❌ 取消"):
                    st.rerun()
    
    @st.dialog("编辑专武干部")
    def _show_edit_dialog(self, officer_id: int):
        """显示编辑对话框"""
        officer = asyncio.run(self._get_officer_by_id(officer_id))
        if not officer:
            st.error("未找到该干部信息")
            return
        
        st.write(f"### 编辑专武干部信息 - {officer.name}")
        
        with st.form("edit_officer_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("姓名*", value=officer.name)
                # 确保日期输入的默认值是正确的类型
                birth_date_value = officer.birth_date
                if isinstance(officer.birth_date, str):
                    try:
                        birth_date_value = datetime.strptime(officer.birth_date, '%Y-%m-%d').date()
                    except:
                        birth_date_value = None
                birth_date = st.date_input("出生年月", value=birth_date_value)
                position = st.selectbox("职务", ["", "武装部教导员", "武装部部长", "武装部干事"], 
                                      index=["", "武装部教导员", "武装部部长", "武装部干事"].index(officer.position or ""))
                contact = st.text_input("联系方式", value=officer.contact or "")
            
            with col2:
                # 确保日期输入的默认值是正确的类型
                start_date_value = officer.start_date
                if isinstance(officer.start_date, str):
                    try:
                        start_date_value = datetime.strptime(officer.start_date, '%Y-%m-%d').date()
                    except:
                        start_date_value = None
                start_date = st.date_input("任职时间", value=start_date_value)
                service_experience = st.text_area("服役经历", value=officer.service_experience or "")
                training = st.text_area("培训情况", value=officer.training or "")
                qualification = st.text_area("资格认证情况", value=officer.qualification or "")
            
            # 当前照片显示
            st.subheader("照片管理")
            col1, col2 = st.columns(2)
            
            with col1:
                if officer.photo and os.path.exists(officer.photo):
                    st.image(officer.photo, caption="当前照片", width=150)
                else:
                    st.info("暂无照片")
            
            with col2:
                uploaded_file = st.file_uploader("更换照片", type=["jpg", "jpeg", "png"])
                photo_path = officer.photo
                
                if uploaded_file:
                    import os
                    save_dir = "officer_photos"
                    os.makedirs(save_dir, exist_ok=True)
                    photo_path = os.path.join(save_dir, uploaded_file.name)
                    
                    with open(photo_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    st.image(photo_path, caption="新照片预览", width=150)
                    st.success("新照片已准备保存")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.form_submit_button("💾 保存", type="primary"):
                    if name:
                        asyncio.run(self._update_officer(officer_id, {
                            "name": name,
                            "photo": photo_path,
                            "birth_date": birth_date,
                            "position": position or None,
                            "contact": contact or None,
                            "start_date": start_date,
                            "service_experience": service_experience or None,
                            "training": training or None,
                            "qualification": qualification or None
                        }))
                        st.success("更新成功！")
                        st.rerun()
                    else:
                        st.error("姓名为必填项")
            
            with col2:
                if st.form_submit_button("🗑️ 删除"):
                    if st.checkbox("确认删除"):
                        asyncio.run(self._delete_officer(officer_id))
                        st.success("删除成功！")
                        st.rerun()
            
            with col3:
                if st.form_submit_button("❌ 取消"):
                    st.rerun()
    
    @st.dialog("详细信息")
    def _show_detail_dialog(self, officer_id: int):
        """显示详细信息对话框"""
        officer = asyncio.run(self._get_officer_by_id(officer_id))
        if not officer:
            st.error("未找到该干部信息")
            return
        
        st.write(f"### {officer.name} - 详细信息")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if officer.photo and os.path.exists(officer.photo):
                st.image(officer.photo, caption="照片", width=200)
            else:
                st.info("暂无照片")
        
        with col2:
            st.write(f"**ID:** {officer.id}")
            st.write(f"**姓名:** {officer.name}")
            st.write(f"**出生年月:** {officer.birth_date or '未填写'}")
            st.write(f"**职务:** {officer.position or '未填写'}")
            st.write(f"**联系方式:** {officer.contact or '未填写'}")
            st.write(f"**任职时间:** {officer.start_date or '未填写'}")
        
        st.write("**服役经历:**")
        st.write(officer.service_experience or "未填写")
        
        st.write("**培训情况:**")
        st.write(officer.training or "未填写")
        
        st.write("**资格认证情况:**")
        st.write(officer.qualification or "未填写")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✏️ 编辑", type="primary"):
                st.rerun()
                self._show_edit_dialog(officer_id)
        
        with col2:
            if st.button("❌ 关闭"):
                st.rerun()
    
    @st.dialog("批量删除确认")
    def _show_batch_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.get("selected_for_deletion", [])
        
        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return
        
        st.write(f"### 确认删除 {len(selected_ids)} 条记录？")
        st.warning("此操作不可恢复！")
        
        # 显示将要删除的记录
        officers_to_delete = asyncio.run(self._get_officers_by_ids(selected_ids))
        for officer in officers_to_delete:
            st.write(f"- {officer.name} ({officer.position or '未设置职务'})")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ 确认删除", type="primary"):
                for officer_id in selected_ids:
                    asyncio.run(self._delete_officer(officer_id))
                st.success(f"已删除 {len(selected_ids)} 条记录")
                st.session_state.selected_for_deletion = []
                st.rerun()
        
        with col2:
            if st.button("❌ 取消"):
                st.rerun()
    
    async def _save_new_officer(self, officer_data):
        """保存新的专武干部"""
        repo = await self._get_repository()
        officer = Officer(**officer_data)
        await repo.add(officer)
    
    async def _update_officer(self, officer_id: int, officer_data):
        """更新专武干部信息"""
        repo = await self._get_repository()
        officer_data["id"] = officer_id
        officer = Officer(**officer_data)
        await repo.update(officer)
    
    async def _delete_officer(self, officer_id: int):
        """删除专武干部"""
        repo = await self._get_repository()
        await repo.delete(officer_id)
    
    async def _get_officer_by_id(self, officer_id: int) -> Officer:
        """根据ID获取专武干部"""
        repo = await self._get_repository()
        return await repo.get_by_id(officer_id)
    
    async def _get_officers_by_ids(self, officer_ids: List[int]) -> List[Officer]:
        """根据ID列表获取专武干部列表"""
        repo = await self._get_repository()
        officers = []
        for officer_id in officer_ids:
            officer = await repo.get_by_id(officer_id)
            if officer:
                officers.append(officer)
        return officers
