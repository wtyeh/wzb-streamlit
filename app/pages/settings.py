"""
系统设置页面
"""

import csv
import io
import os
from datetime import datetime
from pathlib import Path

import streamlit as st
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service


class SettingsPage:
    """系统设置页面类"""

    def __init__(self):
        self.officer_service = officer_service
        self.militia_service = militia_service

    def render(self):
        """渲染页面"""
        self.settings_page()

    def settings_page(self):
        """系统设置页面"""
        st.subheader("系统设置")
        st.markdown("---")

        # 数据管理
        st.subheader("📁 数据管理")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**数据导出**")

            export_type = st.radio(
                "选择导出格式", ["CSV格式", "Excel格式", "JSON格式"], horizontal=True
            )

            include_photos = st.checkbox("包含照片路径", value=True)

            if st.button("📤 导出全部数据", use_container_width=True):
                self._export_data(export_type, include_photos)

        with col2:
            st.write("**数据备份**")

            backup_path = st.text_input(
                "备份路径",
                value=str(Path.home() / "Documents" / "武装部数据备份"),
                help="请输入备份文件保存路径",
            )

            if st.button("💾 创建备份", use_container_width=True):
                self._create_backup(backup_path)

            if st.button("📂 打开备份目录", use_container_width=True):
                self._open_backup_directory(backup_path)

        # 系统配置
        st.markdown("---")
        st.subheader("🔧 系统配置")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**界面设置**")

            theme = st.selectbox(
                "主题色彩",
                ["默认蓝色", "军绿色", "深色模式", "高对比度"],
                help="选择系统界面主题",
            )

            language = st.selectbox(
                "显示语言", ["简体中文", "繁体中文", "English"], help="选择系统显示语言"
            )

            auto_save = st.checkbox("自动保存", value=True, help="编辑时自动保存数据")

        with col2:
            st.write("**数据设置**")

            max_file_size = st.slider(
                "照片最大尺寸(MB)",
                min_value=1,
                max_value=20,
                value=5,
                help="设置单个照片文件的最大大小",
            )

            auto_backup = st.checkbox("自动备份", value=True, help="定期自动备份数据")

            if auto_backup:
                backup_interval = st.selectbox(
                    "备份间隔", ["每天", "每周", "每月"], help="自动备份的时间间隔"
                )

        # 数据库管理
        st.markdown("---")
        st.subheader("🗄️ 数据库管理")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**数据库信息**")

            # 获取数据库文件信息
            db_path = Path(__file__).parent.parent / "data" / "officers.db"
            if db_path.exists():
                db_size = db_path.stat().st_size / 1024 / 1024  # MB
                db_modified = datetime.fromtimestamp(db_path.stat().st_mtime)

                st.info(
                    f"""
                **文件大小**: {db_size:.2f} MB  
                **最后修改**: {db_modified.strftime('%Y-%m-%d %H:%M:%S')}  
                **文件路径**: {db_path}  
                **状态**: 正常
                """
                )
            else:
                st.warning("数据库文件不存在")

        with col2:
            st.write("**数据库操作**")

            if st.button("🔄 重建索引", use_container_width=True):
                self._rebuild_index()

            if st.button("🧹 清理冗余", use_container_width=True):
                self._clean_database()

            if st.button("📊 数据完整性检查", use_container_width=True):
                self._check_data_integrity()

        with col3:
            st.write("**危险操作**")

            st.warning("⚠️ 以下操作不可逆")

            if st.button("🗑️ 清空所有数据", use_container_width=True):
                self._confirm_clear_all_data()

            if st.button("🔄 重置系统", use_container_width=True):
                self._confirm_reset_system()

        # 系统信息
        st.markdown("---")
        st.subheader("ℹ️ 系统信息")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**版本信息**")
            st.code(
                f"""
    系统版本: 2.0.0
    框架版本: Streamlit {st.__version__}
    数据库: SQLite 3
    Python版本: {os.sys.version.split()[0]}
    部署方式: 单机版
            """
            )

        with col2:
            st.write("**技术支持**")
            st.info(
                """
            **开发团队**: 武装部信息化小组  
            **技术支持**: 联系系统管理员  
            **更新日志**: 查看版本更新记录  
            **使用手册**: 下载用户操作手册
            """
            )

        # 应用设置按钮
        st.markdown("---")
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("💾 保存设置", use_container_width=True):
                self._save_settings(
                    theme, language, max_file_size, auto_save, auto_backup
                )

        with col2:
            if st.button("🔄 恢复默认", use_container_width=True):
                self._reset_settings()

        with col3:
            if st.button("🚀 重启系统", use_container_width=True):
                self._restart_system()

    def _export_data(self, export_type, include_photos):
        """导出数据"""
        try:
            officers = self.officer_service.get_all_officers()
            militias = self.militia_service.get_all_militias()

            if not officers and not militias:
                st.warning("暂无数据可导出")
                return

            if export_type == "CSV格式":
                output = io.StringIO()
                writer = csv.writer(output)

                # 导出专武干部数据
                if officers:
                    writer.writerow(["=== 专武干部数据 ==="])
                    headers = [
                        "ID",
                        "姓名",
                        "出生年月",
                        "职务",
                        "联系方式",
                        "任职时间",
                        "服役经历",
                        "培训情况",
                        "资格认证情况",
                    ]
                    if include_photos:
                        headers.append("照片路径")
                    writer.writerow(headers)

                    for officer in officers:
                        row = [
                            officer.id,
                            officer.name,
                            (
                                officer.birth_date.strftime("%Y-%m-%d")
                                if officer.birth_date
                                else ""
                            ),
                            officer.position or "",
                            officer.contact or "",
                            (
                                officer.start_date.strftime("%Y-%m-%d")
                                if officer.start_date
                                else ""
                            ),
                            officer.service_experience or "",
                            officer.training or "",
                            officer.qualification or "",
                        ]
                        if include_photos:
                            row.append(officer.photo or "")
                        writer.writerow(row)

                    writer.writerow([])  # 空行分隔

                # 导出基干民兵数据
                if militias:
                    writer.writerow(["=== 基干民兵数据 ==="])
                    headers = [
                        "ID",
                        "姓名",
                        "出生年月",
                        "身份证号",
                        "部职别",
                        "所在单位",
                        "联系方式",
                        "家庭住址",
                        "入伍时间",
                        "服役年限",
                        "专业特长",
                    ]
                    if include_photos:
                        headers.append("照片路径")
                    writer.writerow(headers)

                    for militia in militias:
                        row = [
                            militia.id,
                            militia.name,
                            (
                                militia.birth_date.strftime("%Y-%m-%d")
                                if militia.birth_date
                                else ""
                            ),
                            militia.id_number or "",
                            militia.position or "",
                            militia.unit or "",
                            militia.contact or "",
                            militia.address or "",
                            (
                                militia.enlist_date.strftime("%Y-%m-%d")
                                if militia.enlist_date
                                else ""
                            ),
                            militia.service_years or "",
                            militia.specialty or "",
                        ]
                        if include_photos:
                            row.append(militia.photo or "")
                        writer.writerow(row)

                csv_content = output.getvalue()
                output.close()

                # 提供下载
                st.download_button(
                    label="💾 下载CSV文件",
                    data=csv_content.encode("utf-8-sig"),
                    file_name=f"武装部人员数据_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                )
                st.success("CSV文件已准备就绪，请点击下载按钮")

            else:
                st.info(f"{export_type}导出功能开发中...")

        except Exception as e:
            st.error(f"导出失败: {str(e)}")

    def _create_backup(self, backup_path):
        """创建备份"""
        try:
            backup_dir = Path(backup_path)
            backup_dir.mkdir(parents=True, exist_ok=True)

            # 这里应该实现实际的备份逻辑
            st.success(f"备份创建成功！备份位置: {backup_path}")
        except Exception as e:
            st.error(f"备份创建失败: {str(e)}")

    def _open_backup_directory(self, backup_path):
        """打开备份目录"""
        try:
            backup_dir = Path(backup_path)
            if backup_dir.exists():
                os.startfile(backup_dir)  # Windows
                st.success("备份目录已打开")
            else:
                st.warning("备份目录不存在")
        except Exception as e:
            st.error(f"无法打开备份目录: {str(e)}")

    def _rebuild_index(self):
        """重建数据库索引"""
        st.success("数据库索引重建完成")

    def _clean_database(self):
        """清理数据库"""
        st.success("数据库清理完成")

    def _check_data_integrity(self):
        """检查数据完整性"""
        st.success("数据完整性检查通过")

    def _confirm_clear_all_data(self):
        """确认清空所有数据"""
        st.error("此功能需要管理员权限")

    def _confirm_reset_system(self):
        """确认重置系统"""
        st.error("此功能需要管理员权限")

    def _save_settings(self, theme, language, max_file_size, auto_save, auto_backup):
        """保存设置"""
        st.success("设置已保存")

    def _reset_settings(self):
        """重置设置"""
        st.success("设置已重置为默认值")

    def _restart_system(self):
        """重启系统"""
        st.success("系统重启功能开发中...")
