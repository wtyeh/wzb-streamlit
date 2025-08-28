"""
基干民兵管理页面 - 使用分层架构
"""

import os
from datetime import date, datetime
from typing import List

import pandas as pd
import streamlit as st

from ..models.militia import Militia
from ..services.militia_service import militia_service


class MilitiaManagementPage:
    """基干民兵管理页面"""

    DATE_MIN_VALUE = datetime(1900, 1, 1).date()

    def __init__(self):
        self.service = militia_service
        # 初始化session state
        if "selected_militias" not in st.session_state:
            st.session_state.selected_militias = []

    def render(self):
        """渲染页面"""
        st.header("🎖️ 基干民兵管理")

        try:
            # 加载数据
            militias = self.service.get_all_militias()

            # 数据表格
            if militias:
                # 应用筛选条件
                filtered_militias = self._apply_filters(militias)
                self._render_militias_table(filtered_militias, len(militias))
            else:
                self._render_empty_state()

        except Exception as e:
            st.error(f"加载数据时发生错误: {str(e)}")

    def _render_empty_state(self):
        """渲染无数据状态"""
        # 仍在顶部显示操作按钮区域，但没有数据时
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button("➕ 添加", type="primary"):
                self._show_add_dialog()

        with col2:
            st.button("👁️ 查看", disabled=True, help="无数据可查看")

        with col3:
            st.button("✏️ 编辑", disabled=True, help="无数据可编辑")

        with col4:
            st.button("🗑️ 删除", disabled=True, help="无数据可删除")

        with col5:
            if st.button("🔄 重置"):
                st.session_state.reset_filters = True
                st.session_state.selected_militias = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            st.metric("总人数", 0)

        st.info('暂无数据，点击"添加"开始录入信息')

    def _apply_filters(self, militias: List[Militia]) -> List[Militia]:
        """应用筛选条件"""
        # 检查是否需要重置筛选条件
        reset_filters = st.session_state.get("reset_filters", False)
        if reset_filters:
            st.session_state.reset_filters = False

        # 创建筛选条件区域
        with st.expander("筛选条件", expanded=False):
            col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 2, 1])

            with col1:
                # 关键字筛选
                keyword = st.text_input(
                    "🔍 关键字搜索",
                    placeholder="输入关键字进行搜索",
                    help="支持模糊匹配姓名、联系方式、身份证号和所在单位",
                    value=(
                        ""
                        if reset_filters
                        else st.session_state.get("keyword_filter", "")
                    ),
                    key="keyword_filter",
                )

            with col2:
                # 部职别筛选
                position_filter = st.selectbox(
                    "🎖️ 部职别筛选",
                    [
                        "全部",
                        "连长",
                        "副连长",
                        "排长",
                        "副排长",
                        "班长",
                        "副班长",
                        "战士",
                        "炊事员",
                        "卫生员",
                        "通讯员",
                        "驾驶员",
                    ],
                    index=(
                        0
                        if reset_filters
                        else st.session_state.get("position_filter_idx", 0)
                    ),
                    key="position_filter_select",
                )
            with col3:
                # 入伍时间区间筛选
                enlist_col1, enlist_col2 = st.columns(2)
                with enlist_col1:
                    enlist_start = st.date_input(
                        "🎯 入伍 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("enlist_start_filter")
                        ),
                        help="选择入伍日期起始范围",
                        key="enlist_start_filter",
                        min_value=self.DATE_MIN_VALUE,
                    )
                with enlist_col2:
                    enlist_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("enlist_end_filter")
                        ),
                        help="选择入伍日期结束范围",
                        key="enlist_end_filter",
                        min_value=self.DATE_MIN_VALUE,
                    )

            with col4:
                # 出生年月和入伍结束日期
                birth_col1, birth_col2 = st.columns(2)
                with birth_col1:
                    birth_start = st.date_input(
                        "📅 出生 - 开始日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("birth_start_filter")
                        ),
                        help="选择出生日期起始范围",
                        key="birth_start_filter",
                        min_value=self.DATE_MIN_VALUE,
                    )
                with birth_col2:
                    birth_end = st.date_input(
                        "结束日期",
                        value=(
                            None
                            if reset_filters
                            else st.session_state.get("birth_end_filter")
                        ),
                        help="选择出生日期结束范围",
                        key="birth_end_filter",
                        min_value=self.DATE_MIN_VALUE,
                    )

            # 清除筛选按钮
            with col5:
                st.markdown("")
                if st.button("🗑️ 清除筛选", help="清除所有筛选条件"):
                    # 使用标志位来重置筛选条件
                    st.session_state.reset_filters = True
                    st.rerun()

        # 应用筛选逻辑
        filtered_militias = militias.copy()

        # 关键字筛选 - 支持模糊匹配姓名、联系方式、身份证号和所在单位
        if keyword and keyword.strip():
            keyword_lower = keyword.strip().lower()
            filtered_militias = [
                militia
                for militia in filtered_militias
                if (militia.name and keyword_lower in militia.name.lower())
                or (militia.contact and keyword_lower in militia.contact.lower())
                or (militia.id_number and keyword_lower in militia.id_number.lower())
                or (militia.unit and keyword_lower in militia.unit.lower())
            ]

        # 部职别筛选
        if position_filter and position_filter != "全部":
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.position == position_filter
            ]

        # 出生日期区间筛选
        if birth_start:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.birth_date and militia.birth_date >= birth_start
            ]

        if birth_end:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.birth_date and militia.birth_date <= birth_end
            ]

        # 入伍时间区间筛选
        if enlist_start:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.enlist_date and militia.enlist_date >= enlist_start
            ]

        if enlist_end:
            filtered_militias = [
                militia
                for militia in filtered_militias
                if militia.enlist_date and militia.enlist_date <= enlist_end
            ]

        # 显示筛选结果统计
        total_count = len(militias)
        filtered_count = len(filtered_militias)

        if filtered_count < total_count:
            st.info(f"📊 筛选结果：显示 {filtered_count} 条记录（共 {total_count} 条）")

        return filtered_militias

    def _render_militias_table(self, militias: List[Militia], total_count: int = None):
        """渲染民兵数据表格"""
        if not militias:
            st.info('暂无数据，点击"添加"开始录入信息')
            return

        # 准备DataFrame数据
        df_data = []
        for idx, militia in enumerate(militias):
            birth_str = (
                militia.birth_date.strftime("%Y-%m-%d") if militia.birth_date else ""
            )
            enlist_str = (
                militia.enlist_date.strftime("%Y-%m-%d") if militia.enlist_date else ""
            )

            df_data.append(
                {
                    "选择": False,  # 添加选择列
                    "序号": idx + 1,
                    "姓名": militia.name,
                    "部职别": militia.position or "",
                    "所在单位": militia.unit or "",
                    "联系方式": militia.contact or "",
                    "出生年月": birth_str,
                    "入伍时间": enlist_str,
                    "专业特长": militia.specialty or "",
                    "ID": militia.id,  # 隐藏列，用于操作
                }
            )

        # 创建DataFrame
        df = pd.DataFrame(df_data)

        # 为data_editor创建一个唯一的key，当需要重置时会改变
        editor_key = f"militia_table_{st.session_state.get('table_reset_counter', 0)}"

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df[
                [
                    "选择",
                    "序号",
                    "姓名",
                    "部职别",
                    "所在单位",
                    "联系方式",
                    "出生年月",
                    "入伍时间",
                    "专业特长",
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
                    help="民兵姓名",
                    disabled=True,
                ),
                "部职别": st.column_config.TextColumn(
                    "部职别",
                    help="部职别",
                    disabled=True,
                ),
                "所在单位": st.column_config.TextColumn(
                    "所在单位",
                    help="所在单位",
                    disabled=True,
                ),
                "联系方式": st.column_config.TextColumn(
                    "联系方式",
                    help="联系方式",
                    disabled=True,
                ),
                "出生年月": st.column_config.TextColumn(
                    "出生年月",
                    help="出生年月",
                    disabled=True,
                ),
                "入伍时间": st.column_config.TextColumn(
                    "入伍时间",
                    help="入伍时间",
                    disabled=True,
                ),
                "专业特长": st.column_config.TextColumn(
                    "专业特长",
                    help="专业特长",
                    disabled=True,
                ),
            },
            disabled=[
                "序号",
                "姓名",
                "部职别",
                "所在单位",
                "联系方式",
                "出生年月",
                "入伍时间",
                "专业特长",
            ],
        )

        # 获取选中的行
        selected_rows = edited_df[edited_df["选择"] == True]
        selected_militia_ids = []

        if not selected_rows.empty:
            # 根据序号找到对应的militia ID
            for _, row in selected_rows.iterrows():
                序号 = row["序号"]
                if 序号 <= len(militias):
                    militia = militias[序号 - 1]  # 序号从1开始，索引从0开始
                    selected_militia_ids.append(militia.id)

        # 更新session state
        st.session_state.selected_militias = selected_militia_ids

        # 在表格下方添加分隔线
        if militias:
            st.markdown("---")

        # 显示选择状态
        if st.session_state.selected_militias:
            selected_count = len(st.session_state.selected_militias)
            selected_names = []
            for militia_id in st.session_state.selected_militias:
                militia = next((m for m in militias if m.id == militia_id), None)
                if militia:
                    selected_names.append(militia.name)
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names)}")

        # 统一的操作按钮行
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1.5])

        with col1:
            if st.button("➕ 添加", type="primary", key="add_btn_table"):
                self._show_add_dialog()

        with col2:
            # 查看按钮
            can_view = len(st.session_state.selected_militias) == 1
            if can_view:
                view_militia_id = st.session_state.selected_militias[0]
                if st.button("👁️ 查看", key="view_btn_table", help="查看选中的民兵详情"):
                    self._show_view_dialog(view_militia_id)
            else:
                help_text = "请选择一个民兵进行查看"
                st.button(
                    "👁️ 查看",
                    disabled=True,
                    key="view_btn_table_disabled",
                    help=help_text,
                )

        with col3:
            # 编辑按钮
            can_edit = len(st.session_state.selected_militias) == 1
            if can_edit:
                edit_militia_id = st.session_state.selected_militias[0]
                if st.button("✏️ 编辑", key="edit_btn_table", help="编辑选中的民兵信息"):
                    self._show_edit_dialog(edit_militia_id)
            else:
                help_text = "请选择一个民兵进行编辑"
                st.button(
                    "✏️ 编辑",
                    disabled=True,
                    key="edit_btn_table_disabled",
                    help=help_text,
                )

        with col4:
            has_selection = bool(st.session_state.selected_militias)
            if st.button("🗑️ 删除", disabled=not has_selection, key="delete_btn_table"):
                if has_selection:
                    self._show_delete_dialog()

        with col5:
            if st.button("🔄 重置", key="refresh_btn_table"):
                st.session_state.reset_filters = True
                st.session_state.selected_militias = []  # 清除所有选中的行
                # 重置表格计数器，强制重新渲染data_editor
                st.session_state.table_reset_counter = (
                    st.session_state.get("table_reset_counter", 0) + 1
                )
                st.rerun()

        with col6:
            if total_count and total_count != len(militias):
                st.metric("显示人数", len(militias), delta=f"共{total_count}人")
            else:
                st.metric("总人数", len(militias))

    @st.dialog("添加基干民兵", width="large")
    def _show_add_dialog(self):
        """显示添加对话框"""
        st.subheader("新增基干民兵信息")

        with st.form("add_militia_form", clear_on_submit=True):
            col1, col2 = st.columns(2)

            with col1:
                name = st.text_input("姓名*", placeholder="请输入姓名")
                birth_date = st.date_input(
                    "出生年月",
                    min_value=self.DATE_MIN_VALUE,
                )
                position = st.selectbox(
                    "部职别",
                    [
                        "",
                        "连长",
                        "副连长",
                        "排长",
                        "副排长",
                        "班长",
                        "副班长",
                        "战士",
                        "炊事员",
                        "卫生员",
                        "通讯员",
                        "驾驶员",
                    ],
                )
                unit = st.text_input("所在单位", placeholder="请输入所在单位")

            with col2:
                contact = st.text_input("联系方式", placeholder="请输入联系方式")
                id_number = st.text_input("身份证号", placeholder="请输入身份证号")
                enlist_date = st.date_input(
                    "入伍时间",
                    min_value=self.DATE_MIN_VALUE,
                )
                service_years = st.number_input(
                    "服役年限", min_value=0, max_value=50, step=1
                )

            # 详细信息
            address = st.text_area("家庭住址", placeholder="请输入家庭住址")
            specialty = st.text_area("专业特长", placeholder="请输入专业特长")
            training_record = st.text_area("训练记录", placeholder="请输入训练记录")

            # 照片上传
            st.subheader("照片上传")
            uploaded_file = st.file_uploader(
                "选择照片",
                type=["jpg", "jpeg", "png"],
                help="请选择JPG、JPEG或PNG格式的图片文件，建议大小不超过5MB",
            )

            # 提交按钮
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
            with col2:
                if st.form_submit_button(
                    "💾 保存", type="primary", use_container_width=True
                ):
                    try:
                        # 准备数据
                        militia_data = {
                            "name": name,
                            "birth_date": birth_date,
                            "id_number": id_number if id_number.strip() else None,
                            "position": position if position else None,
                            "unit": unit if unit.strip() else None,
                            "contact": contact if contact.strip() else None,
                            "address": address if address.strip() else None,
                            "enlist_date": enlist_date,
                            "service_years": (
                                service_years if service_years > 0 else None
                            ),
                            "specialty": specialty if specialty.strip() else None,
                            "training_record": (
                                training_record if training_record.strip() else None
                            ),
                        }

                        # 处理照片上传
                        if uploaded_file:
                            photo_path = self.service.save_uploaded_photo(uploaded_file)
                            militia_data["photo"] = photo_path
                            st.image(photo_path, caption="照片预览", width=200)
                            st.success("照片上传成功")

                        # 验证数据
                        errors = self.service.validate_militia_data(militia_data)
                        if errors:
                            for error in errors:
                                st.error(error)
                            return

                        # 保存数据
                        new_militia = self.service.create_militia(militia_data)
                        st.success(f"✅ 基干民兵 {new_militia.name} 添加成功！")
                        st.rerun()

                    except Exception as e:
                        st.error(f"❌ 添加失败: {str(e)}")

            with col4:
                if st.form_submit_button("❌ 取消", use_container_width=True):
                    st.rerun()

    @st.dialog("查看基干民兵详情", width="large")
    def _show_view_dialog(self, militia_id: int):
        """显示查看对话框"""
        try:
            militia = self.service.get_militia_by_id(militia_id)
            if not militia:
                st.error("未找到该民兵信息")
                return

            st.subheader(f"查看基干民兵信息 - {militia.name}")

            # 基本信息
            st.markdown("### 📋 基本信息")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.text_input("姓名", value=militia.name, disabled=True)
                birth_str = (
                    militia.birth_date.strftime("%Y年%m月%d日")
                    if militia.birth_date
                    else ""
                )
                st.text_input("出生年月", value=birth_str, disabled=True)

            with col2:
                st.text_input("部职别", value=militia.position or "", disabled=True)
                st.text_input("联系方式", value=militia.contact or "", disabled=True)

            with col3:
                st.text_input("所在单位", value=militia.unit or "", disabled=True)
                enlist_str = (
                    militia.enlist_date.strftime("%Y年%m月%d日")
                    if militia.enlist_date
                    else ""
                )
                st.text_input("入伍时间", value=enlist_str, disabled=True)

            st.markdown("---")

            # 详细信息
            st.markdown("### 📝 详细信息")
            col1, col2 = st.columns(2)

            with col1:
                st.text_input("身份证号", value=militia.id_number or "", disabled=True)
                st.text_input(
                    "服役年限", value=f"{militia.service_years or 0}年", disabled=True
                )
                st.text_area(
                    "家庭住址",
                    value=militia.address or "",
                    disabled=True,
                    height=120,
                )

            with col2:
                st.text_area(
                    "专业特长",
                    value=militia.specialty or "",
                    disabled=True,
                    height=120,
                )
                st.text_area(
                    "训练记录",
                    value=militia.training_record or "",
                    disabled=True,
                    height=120,
                )

            # 照片显示
            if militia.photo:
                st.markdown("---")
                st.markdown("### 📷 照片信息")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    try:
                        st.image(
                            militia.photo, caption=f"{militia.name}的照片", width=300
                        )
                    except Exception:
                        st.warning("照片文件不存在或已被移动")

            # 操作按钮
            st.markdown("---")
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

            with col2:
                if st.button("✏️ 编辑", use_container_width=True, type="primary"):
                    st.rerun()
                    self._show_edit_dialog(militia_id)

            with col4:
                if st.button("❌ 关闭", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载民兵信息时发生错误: {str(e)}")

    @st.dialog("编辑基干民兵", width="large")
    def _show_edit_dialog(self, militia_id: int):
        """显示编辑对话框"""
        try:
            militia = self.service.get_militia_by_id(militia_id)
            if not militia:
                st.error("未找到该民兵信息")
                return

            st.subheader(f"编辑基干民兵信息 - {militia.name}")

            with st.form("edit_militia_form"):
                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input("姓名*", value=militia.name)
                    birth_date = st.date_input(
                        "出生年月",
                        value=militia.birth_date,
                        min_value=self.DATE_MIN_VALUE,
                    )
                    position = st.selectbox(
                        "部职别",
                        [
                            "",
                            "连长",
                            "副连长",
                            "排长",
                            "副排长",
                            "班长",
                            "副班长",
                            "战士",
                            "炊事员",
                            "卫生员",
                            "通讯员",
                            "驾驶员",
                        ],
                        index=[
                            "",
                            "连长",
                            "副连长",
                            "排长",
                            "副排长",
                            "班长",
                            "副班长",
                            "战士",
                            "炊事员",
                            "卫生员",
                            "通讯员",
                            "驾驶员",
                        ].index(militia.position or ""),
                    )
                    unit = st.text_input("所在单位", value=militia.unit or "")

                with col2:
                    contact = st.text_input("联系方式", value=militia.contact or "")
                    id_number = st.text_input("身份证号", value=militia.id_number or "")
                    enlist_date = st.date_input(
                        "入伍时间",
                        value=militia.enlist_date,
                        min_value=self.DATE_MIN_VALUE,
                    )
                    service_years = st.number_input(
                        "服役年限",
                        min_value=0,
                        max_value=50,
                        step=1,
                        value=militia.service_years or 0,
                    )

                # 详细信息
                address = st.text_area("家庭住址", value=militia.address or "")
                specialty = st.text_area("专业特长", value=militia.specialty or "")
                training_record = st.text_area(
                    "训练记录", value=militia.training_record or ""
                )

                # 照片管理
                st.subheader("照片管理")
                col1, col2 = st.columns(2)

                with col1:
                    if militia.photo and os.path.exists(militia.photo):
                        st.image(militia.photo, caption="当前照片", width=200)
                    else:
                        st.info("暂无照片")

                with col2:
                    uploaded_file = st.file_uploader(
                        "更换照片",
                        type=["jpg", "jpeg", "png"],
                        help="选择新照片替换当前照片，支持JPG、JPEG、PNG格式",
                    )
                    new_photo_path = militia.photo

                    if uploaded_file:
                        try:
                            new_photo_path = self.service.save_uploaded_photo(
                                uploaded_file, militia.id
                            )
                            st.image(new_photo_path, caption="新照片预览", width=200)
                            st.success("新照片已准备保存")
                        except Exception as e:
                            st.error(f"照片上传失败: {str(e)}")

                # 操作按钮
                col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

                with col2:
                    if st.form_submit_button(
                        "💾 保存", type="primary", use_container_width=True
                    ):
                        try:
                            # 准备更新数据
                            militia_data = {
                                "name": name,
                                "photo": new_photo_path,
                                "birth_date": birth_date,
                                "id_number": id_number if id_number.strip() else None,
                                "position": position if position else None,
                                "unit": unit if unit.strip() else None,
                                "contact": contact if contact.strip() else None,
                                "address": address if address.strip() else None,
                                "enlist_date": enlist_date,
                                "service_years": (
                                    service_years if service_years > 0 else None
                                ),
                                "specialty": specialty if specialty.strip() else None,
                                "training_record": (
                                    training_record if training_record.strip() else None
                                ),
                            }

                            # 验证数据
                            errors = self.service.validate_militia_data(militia_data)
                            if errors:
                                for error in errors:
                                    st.error(error)
                                return

                            # 更新数据
                            updated_militia = self.service.update_militia(
                                militia.id, militia_data
                            )
                            st.success(f"✅ {updated_militia.name} 信息更新成功！")
                            st.rerun()

                        except Exception as e:
                            st.error(f"❌ 更新失败: {str(e)}")

                with col4:
                    if st.form_submit_button("❌ 取消", use_container_width=True):
                        st.rerun()

        except Exception as e:
            st.error(f"加载编辑页面时发生错误: {str(e)}")

    @st.dialog("批量删除确认")
    def _show_delete_dialog(self):
        """显示批量删除确认对话框"""
        selected_ids = st.session_state.selected_militias

        if not selected_ids:
            st.warning("请先选择要删除的记录")
            return

        st.subheader(f"确认删除 {len(selected_ids)} 条记录？")
        st.warning("⚠️ 此操作不可恢复！")

        try:
            # 显示将要删除的记录
            militias_to_delete = []
            for militia_id in selected_ids:
                militia = self.service.get_militia_by_id(militia_id)
                if militia:
                    militias_to_delete.append(militia)

            for militia in militias_to_delete:
                st.write(f"• {militia.name} ({militia.position or '未设置职务'})")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("🗑️ 确认删除", type="primary", use_container_width=True):
                    try:
                        deleted_count = self.service.delete_militias_batch(selected_ids)
                        if deleted_count > 0:
                            st.success(f"✅ 已删除 {deleted_count} 条记录")
                            st.session_state.selected_militias = []
                            # 重置表格计数器，强制重新渲染data_editor
                            st.session_state.table_reset_counter = (
                                st.session_state.get("table_reset_counter", 0) + 1
                            )
                            st.rerun()
                        else:
                            st.error("❌ 删除失败，请重试")
                    except Exception as e:
                        st.error(f"❌ 批量删除失败: {str(e)}")

            with col2:
                if st.button("❌ 取消", use_container_width=True):
                    st.rerun()

        except Exception as e:
            st.error(f"加载删除确认页面时发生错误: {str(e)}")
