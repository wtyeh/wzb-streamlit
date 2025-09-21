"""
战备物资库一览表页面 - 严格参考普通民兵花名册页面样式
"""

import csv
import io
import os
from datetime import datetime
import base64
from typing import List

import streamlit as st

# 尝试导入pandas，如果失败则使用简单表格
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from ..models.war_readiness_supply_inventory import WarReadinessSupplyInventory
from ..services.war_readiness_supply_inventory_service import (
    war_readiness_supply_inventory_service,
)
from ..utils.chinese_quill_editor import ChineseQuillEditor


class WarReadinessSupplyInventoryPage:
    """战备物资库一览表页面类"""

    def __init__(self):
        self.supply_service = war_readiness_supply_inventory_service
        # 初始化session state
        if "selected_war_supplies" not in st.session_state:
            st.session_state.selected_war_supplies = []
        # 初始化报表状态（只在首次进入时初始化，不强制每次刷新都重置）
        if "report_generated" not in st.session_state:
            st.session_state.report_generated = False
        if "current_report_data" not in st.session_state:
            st.session_state.current_report_data = []

    def render(self):
        """渲染页面"""
        # 必须在所有控件渲染前处理重置
        if st.session_state.get("wrsi_do_reset", False):
            st.session_state.supply_category_filter = "全部"
            st.session_state.supply_name_filter = ""
            st.session_state.supply_unit_filter = "全部"
            st.session_state.selected_war_supplies = []
            st.session_state.report_generated = False
            st.session_state.current_report_data = []
            # 强制刷新表格控件选中状态
            if 'table_reset_counter' not in st.session_state:
                st.session_state.table_reset_counter = 0
            st.session_state.table_reset_counter += 1
            st.session_state.wrsi_do_reset = False
            st.rerun()

        st.header("🏥 战备物资库一览表")

        supplies = self.supply_service.get_all_supplies()
        filtered_supplies = self._apply_filters(supplies) if supplies else []

        # 报表显示/隐藏切换逻辑
        if st.session_state.get("report_generated", False):
            # 只显示报表和返回按钮
            if st.button("返回", use_container_width=True, type="primary", key="wrsi_back_btn"):
                self._hide_report()
                st.rerun()
            self._display_report(st.session_state.get("current_report_data", filtered_supplies))
        else:
            # 正常显示操作区、筛选区、数据列表、生成报表按钮
            self._render_filters()
            if supplies:
                if PANDAS_AVAILABLE:
                    self._render_pandas_table(filtered_supplies)
                else:
                    self._render_simple_table(filtered_supplies)
                self._render_report_section(filtered_supplies)
            else:
                st.info("暂无数据，请点击'新增'按钮添加第一条记录。")
            self._render_action_buttons()

    def _hide_report(self):
        st.session_state.report_generated = False
        st.session_state.current_report_data = []

    def _render_action_buttons(self):
        """渲染所有控制按钮于同一行"""
        col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 1, 1])

        with col1:
            if st.button("➕ 新增", use_container_width=True, type="primary"):
                self._show_add_dialog()

        with col2:
            if st.button("✏️ 编辑", use_container_width=True):
                if st.session_state.selected_war_supplies:
                    if len(st.session_state.selected_war_supplies) == 1:
                        self._show_edit_dialog(st.session_state.selected_war_supplies[0])
                    else:
                        st.warning("请只选择一条记录进行编辑")
                else:
                    st.warning("请选择要编辑的记录")

        with col3:
            if st.button("👁️ 查看", use_container_width=True):
                if st.session_state.selected_war_supplies:
                    if len(st.session_state.selected_war_supplies) == 1:
                        self._show_view_dialog(st.session_state.selected_war_supplies[0])
                    else:
                        st.warning("请只选择一条记录进行查看")
                else:
                    st.warning("请选择要查看的记录")

        with col4:
            if st.button("🗑️ 删除", use_container_width=True):
                if st.session_state.selected_war_supplies:
                    self._show_delete_confirmation()
                else:
                    st.warning("请选择要删除的记录")

        with col5:
            if st.button("🔄 重置", use_container_width=True, key="wrsi_reset_btn"):
                st.session_state.wrsi_do_reset = True
                st.rerun()

        with col6:
            if not st.session_state.get("report_generated", False):
                show_report = st.button("📋 生成报表", type="primary", use_container_width=True, key="wrsi_generate_report_btn")
                if show_report:
                    st.session_state.report_generated = True
                    supplies = self.supply_service.get_all_supplies()
                    filtered_supplies = self._apply_filters(supplies) if supplies else []
                    st.session_state.current_report_data = filtered_supplies.copy()
                    st.rerun()

    def _render_filters(self):
        """渲染筛选条件"""
        with st.expander("🔍 筛选条件", expanded=False):
            col1, col2, col3 = st.columns([1, 1, 1])

            with col1:
                # 分类筛选
                categories = self.supply_service.get_unique_categories()
                category_options = ["全部"] + categories
                category_index = 0
                if "supply_category_filter" in st.session_state:
                    try:
                        category_index = category_options.index(
                            st.session_state.supply_category_filter
                        )
                    except ValueError:
                        category_index = 0

                selected_category = st.selectbox(
                    "分类",
                    options=category_options,
                    index=category_index,
                    key="supply_category_filter",
                )

            with col2:
                # 物资名称筛选
                selected_supply_name = st.text_input(
                    "物资名称",
                    value=st.session_state.get("supply_name_filter", ""),
                    key="supply_name_filter",
                    placeholder="输入物资名称关键字",
                )

            with col3:
                # 单位筛选
                units = self.supply_service.get_unique_units()
                unit_options = ["全部"] + units
                unit_index = 0
                if "supply_unit_filter" in st.session_state:
                    try:
                        unit_index = unit_options.index(
                            st.session_state.supply_unit_filter
                        )
                    except ValueError:
                        unit_index = 0

                selected_unit = st.selectbox(
                    "单位",
                    options=unit_options,
                    index=unit_index,
                    key="supply_unit_filter",
                )

    def _apply_filters(self, supplies: List[WarReadinessSupplyInventory]) -> List[WarReadinessSupplyInventory]:
        """应用筛选条件"""
        # 记录当前筛选条件，但不自动重置报表状态
        current_filters = {
            "category": st.session_state.get("supply_category_filter", "全部"),
            "name": st.session_state.get("supply_name_filter", ""),
            "unit": st.session_state.get("supply_unit_filter", "全部")
        }
        
        # 只是记录筛选条件的变化，不自动重置报表
        if "last_filters" not in st.session_state:
            st.session_state.last_filters = current_filters
        elif st.session_state.last_filters != current_filters:
            st.session_state.last_filters = current_filters
        
        filtered_supplies = supplies.copy()

        # 分类筛选
        selected_category = st.session_state.get("supply_category_filter", "全部")
        if selected_category and selected_category != "全部":
            filtered_supplies = [
                supply for supply in filtered_supplies
                if supply.category and selected_category in supply.category
            ]

        # 物资名称筛选
        selected_supply_name = st.session_state.get("supply_name_filter", "")
        if selected_supply_name:
            filtered_supplies = [
                supply for supply in filtered_supplies
                if supply.supply_name and selected_supply_name.lower() in supply.supply_name.lower()
            ]

        # 单位筛选
        selected_unit = st.session_state.get("supply_unit_filter", "全部")
        if selected_unit and selected_unit != "全部":
            filtered_supplies = [
                supply for supply in filtered_supplies
                if supply.unit and selected_unit in supply.unit
            ]

        return filtered_supplies

    def _render_pandas_table(self, supplies: List[WarReadinessSupplyInventory]):
        """使用pandas渲染表格"""
        if not supplies:
            st.info("未找到符合条件的记录")
            return

        # 构建表格数据
        table_data = []
        for idx, supply in enumerate(supplies):
            # 清理备注显示
            remarks_display = ""
            if supply.remarks:
                # 移除HTML标签并限制长度
                import re
                clean_remarks = re.sub(r'<[^>]+>', '', supply.remarks)
                clean_remarks = clean_remarks.replace('\n', ' ').replace('\r', ' ')
                if len(clean_remarks) > 50:
                    remarks_display = clean_remarks[:50] + "..."
                else:
                    remarks_display = clean_remarks

            table_data.append({
                "选择": False,
                "序号": supply.serial_number or (idx + 1),
                "分类": supply.category or "",
                "物资": supply.supply_name or "",
                "单位": supply.unit or "",
                "数量": supply.quantity or 0,
                "备注": remarks_display,
                "ID": supply.id,  # 隐藏列，用于选择操作
            })

        df = pd.DataFrame(table_data)

        # 使用data_editor显示可编辑表格
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            disabled=[
                "序号", "分类", "物资", "单位", "数量", "备注", "ID"
            ],
            column_config={
                "选择": st.column_config.CheckboxColumn(
                    "选择",
                    help="选择要操作的记录",
                    default=False,
                ),
                "序号": st.column_config.NumberColumn("序号", width="small"),
                "分类": st.column_config.TextColumn("分类"),
                "物资": st.column_config.TextColumn("物资"),
                "单位": st.column_config.TextColumn("单位", width="small"),
                "数量": st.column_config.NumberColumn("数量", width="small"),
                "备注": st.column_config.TextColumn("备注"),
                "ID": None,  # 隐藏ID列
            },
            key=f"war_supply_table_{st.session_state.get('table_reset_counter', 0)}",
        )

        # 处理选中状态变化
        if edited_df is not None:
            # 获取选中的记录ID
            selected_ids = []
            for idx, row in edited_df.iterrows():
                if row["选择"]:
                    selected_ids.append(row["ID"])

            # 更新session state中的选中记录
            st.session_state.selected_war_supplies = selected_ids

        # 显示选择状态
        if st.session_state.selected_war_supplies:
            selected_count = len(st.session_state.selected_war_supplies)
            selected_names = []
            for supply_id in st.session_state.selected_war_supplies:
                supply = next((s for s in supplies if s.id == supply_id), None)
                if supply:
                    selected_names.append(f"{supply.supply_name}")
            st.toast(f"✅ 已选择 {selected_count} 条数据：{', '.join(selected_names[:3])}{'...' if len(selected_names) > 3 else ''}")

    def _render_simple_table(self, supplies: List[WarReadinessSupplyInventory]):
        """简单表格渲染（无pandas）"""
        st.write("注意：当前环境未安装pandas，使用简单表格显示")

        for idx, supply in enumerate(supplies):
            with st.expander(
                f"{supply.serial_number or idx+1}. {supply.supply_name} - {supply.category}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**分类**: {supply.category or '未填写'}")
                    st.write(f"**物资名称**: {supply.supply_name or '未填写'}")
                    st.write(f"**单位**: {supply.unit or '未填写'}")
                with col2:
                    st.write(f"**数量**: {supply.quantity or 0}")
                    if supply.remarks:
                        st.write(f"**备注**: {supply.remarks}")

    def _render_statistics(self, supplies: List[WarReadinessSupplyInventory]):
        """渲染统计信息"""
        with st.expander("📈 统计信息", expanded=False):
            stats = self.supply_service.get_summary_stats()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("物资种类总数", len(supplies))
            with col2:
                total_quantity = sum(supply.quantity for supply in supplies)
                st.metric("数量总计", total_quantity)
            with col3:
                categories = len(set(supply.category for supply in supplies if supply.category))
                st.metric("分类总数", categories)

    def _render_report_section(self, supplies: List[WarReadinessSupplyInventory]):
        """渲染报表生成区域和报表显示"""
        st.markdown("---")
        # 报表按钮已移至操作按钮区
        pass

    def _display_report(self, supplies: List[WarReadinessSupplyInventory]):
        """显示报表内容 - 严格按照参考文档的横向表格格式"""
        if not supplies:
            st.warning("没有数据可生成报表")
            return
        # 显示报表生成时间
        current_date = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        st.markdown(f"**生成时间**: {current_date}")
        categories_data = self._group_supplies_by_category(supplies)
        html_table = self._generate_display_table_html(categories_data)
        st.html(html_table)
    
    def _generate_display_table_html(self, categories_data: dict) -> str:
        """生成用于页面显示的横向表格HTML - 严格按照参考文档格式"""
        # 计算总列数
        total_columns = 1  # 第一列是行标题
        for category_supplies in categories_data.values():
            total_columns += len(category_supplies)
        
        # 生成主标题行
        star_src = self._get_star_image_src()
        header_html = f"""
        <tr>
            <th colspan="{total_columns}" class="header-main-start">
                <img src="{star_src}" alt="八一五角星" style="width: 40px; height: 40px; vertical-align: middle;">
            </th>
        </tr>
        <tr>
            <th colspan="{total_columns}" class="header-main">战备物资器材库一览表</th>
        </tr>
        """
        
        # 生成分类标题行
        category_header_html = '<tr>\n<th rowspan="1" class="category-header first-column">分类</th>\n'
        for idx, (category, supplies) in enumerate(categories_data.items()):
            if supplies:
                category_class = self._get_category_class(idx)
                category_header_html += f'<th colspan="{len(supplies)}" class="category-header {category_class}">{category}</th>\n'
        category_header_html += '</tr>\n'
        
        # 生成序号行
        serial_html = '<tr class="serial-numbers">\n<th class="category-header first-column">序号</th>\n'
        serial_number = 1
        for idx, (category, supplies) in enumerate(categories_data.items()):
            category_class = self._get_category_class(idx)
            for _ in supplies:
                serial_html += f'<th class="{category_class}">{serial_number}</th>\n'
                serial_number += 1
        serial_html += '</tr>\n'
        
        # 生成物资名称行
        supply_name_html = '<tr>\n<th class="first-column">物资</th>\n'
        for idx, (category, supplies) in enumerate(categories_data.items()):
            category_class = self._get_category_class(idx)
            for supply in supplies:
                supply_name_html += f'<td class="{category_class}">{supply.supply_name or ""}</td>\n'
        supply_name_html += '</tr>\n'
        
        # 生成单位行
        unit_html = '<tr>\n<th class="first-column">单位</th>\n'
        for idx, (category, supplies) in enumerate(categories_data.items()):
            category_class = self._get_category_class(idx)
            for supply in supplies:
                unit_html += f'<td class="{category_class}">{supply.unit or ""}</td>\n'
        unit_html += '</tr>\n'
        
        # 生成数量行
        quantity_html = '<tr>\n<th class="first-column">数量</th>\n'
        for idx, (category, supplies) in enumerate(categories_data.items()):
            category_class = self._get_category_class(idx)
            for supply in supplies:
                quantity_html += f'<td class="{category_class}">{supply.quantity or 0}</td>\n'
        quantity_html += '</tr>\n'
        
        # 组装完整的表格HTML（包含样式）
        table_html = f"""
        <style>
            .report-display-table {{
                border-collapse: collapse;
                width: 100%;
                font-family: Arial, sans-serif;
                margin: 20px 0;
                font-size: 14px;
            }}
            
            .report-display-table th {{
                background-color: #D9E2F3;
                font-weight: bold;
                text-align: center;
                border: 1px solid #5B9BD5;
                padding: 8px;
                vertical-align: middle;
            }}
            
            .report-display-table td {{
                border: 1px solid #5B9BD5;
                padding: 8px;
                text-align: center;
                vertical-align: middle;
            }}
            
            .header-main {{
                background-color: #FFFFFF !important;
                font-size: 18px;
                font-weight: bold;
            }}
            
            .header-main-start {{
                background-color: #FFFFFF !important;
                font-size: 18px;
                font-weight: bold;
                text-align: center;
                vertical-align: middle;
                padding: 10px;
            }}
            
            .category-header {{
                background-color: #DDEBF7;
            }}
            
            .serial-numbers th {{
                background-color: #E2EFDA;
            }}
            
            .first-column {{
                background-color: #FFFACD !important;
                font-weight: bold;
                min-width: 80px;
            }}
            
            .report-category-style-1 {{
                background-color: #E6F3FF !important;
            }}
            
            .report-category-style-2 {{
                background-color: #FFE4CC !important;
            }}
            
            .report-category-style-3 {{
                background-color: #E8F5E8 !important;
            }}
            
            .report-category-style-4 {{
                background-color: #FFFFFF !important;
            }}
            
            .report-category-style-5 {{
                background-color: #FFFACD !important;
            }}
            
            .report-category-style-6 {{
                background-color: #F0F0F0 !important;
            }}
        </style>
        
        <table class="report-display-table">
            {header_html}
            {category_header_html}
            {serial_html}
            {supply_name_html}
            {unit_html}
            {quantity_html}
        </table>
        """
        
        return table_html

    def _generate_report(self, supplies: List[WarReadinessSupplyInventory]):
        """生成HTML报表（保留用于兼容性）"""
        if not supplies:
            st.warning("没有数据可生成报表")
            return
            
        # 生成报表显示内容和完整HTML文件
        display_content, full_html_content = self._create_html_report(supplies)
        
        # 在页面下方显示报表
        st.markdown("## 📋 战备物资库一览表报表")
        # st.markdown(display_content, unsafe_allow_html=True)
        st.html(display_content, unsafe_allow_html=True)
        
        # 提供下载按钮
        st.download_button(
            label="💾 下载HTML报表",
            data=full_html_content,
            file_name=f"战备物资库一览表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
            mime="text/html"
        )

    def _create_html_report(self, supplies: List[WarReadinessSupplyInventory]) -> tuple[str, str]:
        """创建HTML报表内容 - 严格参照物资器材一览表-static.htm格式
        
        Returns:
            tuple: (display_content, full_html_content) - 页面显示内容和完整HTML文件内容
        """
        # 获取当前日期
        current_date = datetime.now().strftime("%Y年%m月%d日")
        
        # 按分类分组物资数据
        categories_data = self._group_supplies_by_category(supplies)
        
        # 生成表格内容
        table_content = self._generate_horizontal_table_content(categories_data, current_date)
        
        # 生成用于页面显示的内容（只包含样式和表格）
        display_content = f"""
        <style>
            .report-table {{
                border-collapse: collapse;
                width: 100%;
                font-family: Arial, sans-serif;
                margin: 20px 0;
            }}
            
            .report-table th {{
                background-color: #D9E2F3;
                font-weight: bold;
                text-align: center;
                border: 1px solid #5B9BD5;
                padding: 8px;
            }}
            
            .report-table td {{
                border: 1px solid #5B9BD5;
                padding: 8px;
                text-align: center;
            }}
            
            .header-main {{
                background-color: #FFFFFF;
                font-size: 18px;
                font-weight: bold;
            }}
            
            .header-main-start {{
                background-color: #FFFFFF;
                font-size: 18px;
                font-weight: bold;
                text-align: center;
                vertical-align: middle;
                padding: 10px;
            }}
            
            .category-header {{
                background-color: #DDEBF7;
            }}
            
            .serial-numbers th {{
                background-color: #E2EFDA;
            }}
            
            .first-column {{
                background-color: #FFFACD !important;
            }}
            
            .report-category-style-1 {{
                background-color: #E6F3FF !important;
            }}
            
            .report-category-style-2 {{
                background-color: #FFE4CC !important;
            }}
            
            .report-category-style-3 {{
                background-color: #E8F5E8 !important;
            }}
            
            .report-category-style-4 {{
                background-color: #FFFFFF !important;
            }}
            
            .report-category-style-5 {{
                background-color: #FFFACD !important;
            }}
            
            .report-category-style-6 {{
                background-color: #F0F0F0 !important;
            }}
            
            .report-footer {{
                margin-top: 30px;
                text-align: right;
                font-family: '宋体', SimSun, serif;
            }}
        </style>
        
        <table class="report-table">
            {table_content}
        </table>
        
        <div class="report-footer">
            <p>制表人：___________&nbsp;&nbsp;&nbsp;&nbsp;审核人：___________&nbsp;&nbsp;&nbsp;&nbsp;日期：{current_date}</p>
        </div>
        """
        
        # 生成完整的HTML文件内容
        full_html_content = self._generate_horizontal_table_html(categories_data, current_date)
        
        return display_content, full_html_content
    
    def _group_supplies_by_category(self, supplies: List[WarReadinessSupplyInventory]) -> dict:
        """按分类分组物资数据"""
        # 定义预设分类，按照参考文档的顺序
        predefined_categories = [
            "携行物资",
            "维稳处突物资", 
            "抢险救灾物资",
            "防化物资",
            "保障器材"
        ]
        
        # 初始化分类数据结构
        categories_data = {}
        for category in predefined_categories:
            categories_data[category] = []
        
        # 添加"其他"分类用于未匹配的物资
        categories_data["其他"] = []
        
        # 将物资分类到对应的分组中
        for supply in supplies:
            category = supply.category or "其他"
            
            # 尝试匹配预设分类
            matched = False
            for predefined_cat in predefined_categories:
                if category in predefined_cat or predefined_cat in category:
                    categories_data[predefined_cat].append(supply)
                    matched = True
                    break
            
            # 如果没有匹配到预设分类，放入"其他"
            if not matched:
                categories_data["其他"].append(supply)
        
        # 移除空的分类
        categories_data = {k: v for k, v in categories_data.items() if v}
        
        return categories_data
    
    def _generate_horizontal_table_content(self, categories_data: dict, current_date: str) -> str:
        """生成横向表格的内容部分（不包含完整HTML结构）"""
        # 计算总列数
        total_columns = 1  # 第一列是行标题
        for category_supplies in categories_data.values():
            total_columns += len(category_supplies)
        
        # 生成主标题行
        star_src = self._get_star_image_src()
        header_html = f"""
        <tr>
            <th colspan="{total_columns}" class="header-main-start">
                <img src="{star_src}" alt="八一五角星" style="width: 40px; height: 40px; vertical-align: middle;">
            </th>
        </tr>
        <tr>
            <th colspan="{total_columns}" class="header-main">战备物资器材库一览表</th>
        </tr>
        """
        
        # 生成分类标题行
        category_header_html = '<tr>\n<th rowspan="1" class="category-header first-column">分类</th>\n'
        for category, supplies in categories_data.items():
            if supplies:
                category_class = self._get_category_class(category)
                category_header_html += f'<th colspan="{len(supplies)}" class="category-header {category_class}">{category}</th>\n'
        category_header_html += '</tr>\n'
        
        # 生成序号行
        serial_html = '<tr class="serial-numbers">\n<th class="category-header first-column">序号</th>\n'
        serial_number = 1
        for category, supplies in categories_data.items():
            category_class = self._get_category_class(category)
            for _ in supplies:
                serial_html += f'<th class="{category_class}">{serial_number}</th>\n'
                serial_number += 1
        serial_html += '</tr>\n'
        
        # 生成物资名称行
        supply_name_html = '<tr>\n<th class="first-column">物资</th>\n'
        for category, supplies in categories_data.items():
            category_class = self._get_category_class(category)
            for supply in supplies:
                supply_name_html += f'<td class="{category_class}">{supply.supply_name or ""}</td>\n'
        supply_name_html += '</tr>\n'
        
        # 生成单位行
        unit_html = '<tr>\n<th class="first-column">单位</th>\n'
        for category, supplies in categories_data.items():
            category_class = self._get_category_class(category)
            for supply in supplies:
                unit_html += f'<td class="{category_class}">{supply.unit or ""}</td>\n'
        unit_html += '</tr>\n'
        
        # 生成数量行
        quantity_html = '<tr>\n<th class="first-column">数量</th>\n'
        for category, supplies in categories_data.items():
            category_class = self._get_category_class(category)
            for supply in supplies:
                quantity_html += f'<td class="{category_class}">{supply.quantity or 0}</td>\n'
        quantity_html += '</tr>\n'
        
        # 返回组合的表格内容
        return f"{header_html}{category_header_html}{serial_html}{supply_name_html}{unit_html}{quantity_html}"
    
    def _generate_horizontal_table_html(self, categories_data: dict, current_date: str) -> str:
        """生成横向布局的完整HTML文档"""
        # 生成表格内容
        table_content = self._generate_horizontal_table_content(categories_data, current_date)
        
        # 组装完整的HTML文档
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>战备物资器材库一览表</title>
            <style>
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    font-family: Arial, sans-serif;
                }}
                
                th {{
                    background-color: #D9E2F3;
                    font-weight: bold;
                    text-align: center;
                    border: 1px solid #5B9BD5;
                    padding: 8px;
                }}
                
                td {{
                    border: 1px solid #5B9BD5;
                    padding: 8px;
                    text-align: center;
                }}
                
                .header-main {{
                    background-color: #FFFFFF;
                    font-size: 18px;
                    font-weight: bold;
                }}
                
                .header-main-start {{
                    background-color: #FFFFFF;
                    font-size: 18px;
                    font-weight: bold;
                    text-align: center;
                    vertical-align: middle;
                    padding: 10px;
                }}
                
                .category-header {{
                    background-color: #DDEBF7;
                }}
                
                .serial-numbers th {{
                    background-color: #E2EFDA;
                }}
                
                .first-column {{
                    background-color: #FFFACD !important;
                }}
                
                .report-category-style-1 {{
                    background-color: #E6F3FF !important;
                }}
                
                .report-category-style-2 {{
                    background-color: #FFE4CC !important;
                }}
                
                .report-category-style-3 {{
                    background-color: #E8F5E8 !important;
                }}
                
                .report-category-style-4 {{
                    background-color: #FFFFFF !important;
                }}
                
                .report-category-style-5 {{
                    background-color: #FFFACD !important;
                }}
                
                .report-category-style-6 {{
                    background-color: #F0F0F0 !important;
                }}
                
                .footer {{
                    margin-top: 30px;
                    text-align: right;
                    font-family: '宋体', SimSun, serif;
                }}
            </style>
        </head>
        <body>
            <table>
                {table_content}
            </table>
            
            <div class="footer">
                <p>制表人：___________&nbsp;&nbsp;&nbsp;&nbsp;审核人：___________&nbsp;&nbsp;&nbsp;&nbsp;日期：{current_date}</p>
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    def _get_category_class(self, idx: int = None) -> str:
        """根据分类序号循环分配预定样式"""
        style_list = [
            "report-category-style-1",
            "report-category-style-2",
            "report-category-style-3",
            "report-category-style-4",
            "report-category-style-5",
        ]
        if idx is not None:
            return style_list[idx % len(style_list)]
        return style_list[0]

    def _get_star_image_src(self) -> str:
        """返回嵌入式的八一五角星图片 data URI，确保在页面中可显示。

        优先从 session_state 缓存，避免重复读取文件和编码。
        若文件不存在或读取失败，则返回一个 1x1 透明 PNG 占位图。
        """
        cache_key = "wrsi_star_img_data_uri"
        if cache_key in st.session_state and st.session_state[cache_key]:
            return st.session_state[cache_key]

        # 默认透明占位图（1x1 PNG）
        transparent_png_b64 = (
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMB/ahm2uUAAAAASUVORK5CYII="
        )
        default_data_uri = f"data:image/png;base64,{transparent_png_b64}"

        try:
            # 候选路径（不同运行方式下的兼容）
            candidates = []
            # 基于工作目录
            candidates.append(os.path.join(os.getcwd(), "app", "images", "八一五角星.png"))
            # 基于当前文件位置 app/pages -> app/images
            current_dir = os.path.dirname(os.path.abspath(__file__))
            candidates.append(os.path.abspath(os.path.join(current_dir, "..", "images", "八一五角星.png")))
            # 再退一级到项目根，再拼接 app/images
            project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
            candidates.append(os.path.join(project_root, "app", "images", "八一五角星.png"))

            image_path = None
            for p in candidates:
                if os.path.exists(p):
                    image_path = p
                    break

            if image_path is None:
                raise FileNotFoundError("八一五角星.png not found in candidates")

            with open(image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            data_uri = f"data:image/png;base64,{b64}"
            st.session_state[cache_key] = data_uri
            return data_uri
        except Exception:
            # 读取失败则返回透明占位图，避免破图
            st.session_state[cache_key] = default_data_uri
            return default_data_uri

    def _export_csv(self):
        """导出CSV"""
        try:
            # 获取筛选后的数据
            supplies = self.supply_service.get_all_supplies()
            filtered_supplies = self._apply_filters(supplies)
            
            if not filtered_supplies:
                st.warning("没有数据可导出")
                return
                
            csv_content = self.supply_service.export_to_csv(
                category=st.session_state.get("supply_category_filter"),
                supply_name=st.session_state.get("supply_name_filter"),
                unit=st.session_state.get("supply_unit_filter")
            )
            
            st.download_button(
                label="💾 下载CSV文件",
                data=csv_content.encode('utf-8-sig'),
                file_name=f"战备物资库一览表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
            st.success("CSV文件准备完成，请点击下载按钮")
        except Exception as e:
            st.error(f"导出失败：{str(e)}")

    @st.dialog("新增战备物资", width="large")
    def _show_add_dialog(self):
        """显示新增对话框"""
        self._render_supply_form()

    @st.dialog("编辑战备物资", width="large")
    def _show_edit_dialog(self, supply_id: int):
        """显示编辑对话框"""
        supply = self.supply_service.get_supply_by_id(supply_id)
        if not supply:
            st.error("记录不存在")
            return
        self._render_supply_form(supply)

    @st.dialog("查看战备物资", width="large")
    def _show_view_dialog(self, supply_id: int):
        """显示查看对话框"""
        supply = self.supply_service.get_supply_by_id(supply_id)
        if not supply:
            st.error("记录不存在")
            return
        self._render_supply_form(supply, readonly=True)

    def _render_supply_form(self, supply: WarReadinessSupplyInventory = None, readonly: bool = False):
        """严格参照 college_graduate_roster.py 实现弹窗布局和交互"""
        is_edit = supply is not None
        error_placeholders = {}

        # 基本信息分组
        st.subheader("📋 基本信息")
        col1, col2 = st.columns(2)
        with col1:
            categories = self.supply_service.get_unique_categories()
            category_options = ["选择现有分类"] + categories + ["输入新分类"]
            if readonly:
                st.text_input("分类", value=supply.category or "", disabled=True)
                category_input = supply.category
            else:
                current_category = supply.category if is_edit else ""
                if current_category and current_category in categories:
                    category_index = categories.index(current_category) + 1
                else:
                    category_index = 0
                category_choice = st.selectbox(
                    "分类",
                    options=category_options,
                    index=category_index,
                    key="supply_category_choice"
                )
                if category_choice == "输入新分类":
                    category_input = st.text_input(
                        "请输入新分类",
                        value=current_category if current_category not in categories else "",
                        key="supply_new_category"
                    )
                elif category_choice == "选择现有分类":
                    category_input = ""
                else:
                    def _generate_display_table_html(self, categories_data: dict) -> str:
                        """生成用于页面显示的横向表格HTML - 分类样式动态循环分配"""
                        # 计算总列数
                        total_columns = 1  # 第一列是行标题
                        for category_supplies in categories_data.values():
                            total_columns += len(category_supplies)

                        # 生成主标题行
                        star_src = self._get_star_image_src()
                        header_html = f"""
                        <tr>
                            <th colspan="{total_columns}" class="header-main-start">
                                <img src="{star_src}" alt="八一五角星" style="width: 40px; height: 40px; vertical-align: middle;">
                            </th>
                        </tr>
                        <tr>
                            <th colspan="{total_columns}" class="header-main">战备物资器材库一览表</th>
                        </tr>
                        """

                        style_list = [
                            "report-category-style-1",
                            "report-category-style-2",
                            "report-category-style-3",
                            "report-category-style-4",
                            "report-category-style-5",
                        ]

                        # 生成分类标题行
                        category_header_html = '<tr>\n<th rowspan="1" class="category-header first-column">分类</th>\n'
                        for idx, (category, supplies) in enumerate(categories_data.items()):
                            if supplies:
                                category_class = self._get_category_class(idx)
                                category_header_html += f'<th colspan="{len(supplies)}" class="category-header {category_class}">{category}</th>\n'
                        category_header_html += '</tr>\n'

                        # 生成序号行
                        serial_html = '<tr class="serial-numbers">\n<th class="category-header first-column">序号</th>\n'
                        serial_number = 1
                        for idx, (category, supplies) in enumerate(categories_data.items()):
                            category_class = self._get_category_class(idx)
                            for _ in supplies:
                                serial_html += f'<th class="{category_class}">{serial_number}</th>\n'
                                serial_number += 1
                        serial_html += '</tr>\n'

                        # 生成物资名称行
                        supply_name_html = '<tr>\n<th class="first-column">物资</th>\n'
                        for idx, (category, supplies) in enumerate(categories_data.items()):
                            category_class = self._get_category_class(idx)
                            for supply in supplies:
                                supply_name_html += f'<td class="{category_class}">{supply.supply_name or ""}</td>\n'
                        supply_name_html += '</tr>\n'

                        # 生成单位行
                        unit_html = '<tr>\n<th class="first-column">单位</th>\n'
                        for idx, (category, supplies) in enumerate(categories_data.items()):
                            category_class = self._get_category_class(idx)
                            for supply in supplies:
                                unit_html += f'<td class="{category_class}">{supply.unit or ""}</td>\n'
                        unit_html += '</tr>\n'

                        # 生成数量行
                        quantity_html = '<tr>\n<th class="first-column">数量</th>\n'
                        for idx, (category, supplies) in enumerate(categories_data.items()):
                            category_class = self._get_category_class(idx)
                            for supply in supplies:
                                quantity_html += f'<td class="{category_class}">{supply.quantity or 0}</td>\n'
                        quantity_html += '</tr>\n'

                        # 组装完整的表格HTML（包含样式）
                        table_html = f"""
                        <style>
                            .report-display-table {{
                                border-collapse: collapse;
                                width: 100%;
                                font-family: Arial, sans-serif;
                                margin: 20px 0;
                                font-size: 14px;
                            }}
                            .report-display-table th {{
                                background-color: #D9E2F3;
                                font-weight: bold;
                                text-align: center;
                                border: 1px solid #5B9BD5;
                                padding: 8px;
                                vertical-align: middle;
                            }}
                            .report-display-table td {{
                                border: 1px solid #5B9BD5;
                                padding: 8px;
                                text-align: center;
                                vertical-align: middle;
                            }}
                            .header-main {{
                                background-color: #FFFFFF !important;
                                font-size: 18px;
                                font-weight: bold;
                            }}
                            .header-main-start {{
                                background-color: #FFFFFF !important;
                                font-size: 18px;
                                font-weight: bold;
                                text-align: center;
                                vertical-align: middle;
                                padding: 10px;
                            }}
                            .category-header {{
                                background-color: #DDEBF7;
                            }}
                            .serial-numbers th {{
                                background-color: #E2EFDA;
                            }}
                            .first-column {{
                                background-color: #FFFACD !important;
                                font-weight: bold;
                                min-width: 80px;
                            }}
                            .report-category-style-1 {{
                                background-color: #E6F3FF !important;
                            }}
                            .report-category-style-2 {{
                                background-color: #FFE4CC !important;
                            }}
                            .report-category-style-3 {{
                                background-color: #E8F5E8 !important;
                            }}
                            .report-category-style-4 {{
                                background-color: #FFFFFF !important;
                            }}
                            .report-category-style-5 {{
                                background-color: #FFFACD !important;
                            }}
                            .report-category-style-6 {{
                                background-color: #F0F0F0 !important;
                            }}
                        </style>
                        <table class="report-display-table">
                            {header_html}
                            {category_header_html}
                            {serial_html}
                            {supply_name_html}
                            {unit_html}
                            {quantity_html}
                        </table>
                        """
                        return table_html
            st.rerun()

        if st.session_state.show_delete_confirmation:
            self._render_delete_confirmation_dialog(selected_supplies)

    @st.dialog("确认删除", width="medium")
    def _render_delete_confirmation_dialog(self, supplies: List[WarReadinessSupplyInventory]):
        """渲染删除确认对话框"""
        st.warning("⚠️ 确认要删除以下记录吗？此操作不可撤销！")
        
        # 显示要删除的记录
        for supply in supplies:
            st.write(f"• {supply.category} - {supply.supply_name} ({supply.quantity}{supply.unit})")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("确认删除", type="primary", use_container_width=True):
                try:
                    # 执行删除
                    deleted_count = 0
                    for supply in supplies:
                        if self.supply_service.delete_supply(supply.id):
                            deleted_count += 1
                    
                    if deleted_count > 0:
                        st.success(f"成功删除 {deleted_count} 条记录")
                        # 重置状态
                        st.session_state.show_delete_confirmation = False
                        st.session_state.selected_war_supplies = []
                        if 'table_reset_counter' not in st.session_state:
                            st.session_state.table_reset_counter = 0
                        st.session_state.table_reset_counter += 1
                        st.rerun()
                    else:
                        st.error("删除失败")
                        
                except Exception as e:
                    st.error(f"删除失败：{str(e)}")
        
        with col2:
            if st.button("取消", use_container_width=True):
                st.session_state.show_delete_confirmation = False
                st.rerun()


# 创建页面实例
war_readiness_supply_inventory_page = WarReadinessSupplyInventoryPage()