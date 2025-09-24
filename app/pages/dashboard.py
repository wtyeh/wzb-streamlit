"""
仪表板页面 - 系统概览和重要指标
"""

from datetime import datetime

import streamlit as st
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service


class DashboardPage:
    """仪表板页面类"""

    def __init__(self):
        self.officer_service = officer_service
        self.militia_service = militia_service

    def render(self):
        """渲染页面"""
        self.dashboard_page()

    def dashboard_page(self):
        """仪表板页面"""
        st.subheader("系统仪表板")
        st.markdown("---")

        # 获取统计数据
        try:
            officer_stats = self.officer_service.get_statistics()
            militia_stats = self.militia_service.get_statistics()
        except Exception as e:
            st.error(f"获取统计数据失败: {str(e)}")
            return

        # 总览卡片
        st.subheader("📋 总览")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(
                f"""
            <div class="metric-card">
                <h3>👥 专武干部</h3>
                <h1>{officer_stats['total_officers']}</h1>
                <p>总人数</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col2:
            st.markdown(
                f"""
            <div class="metric-card">
                <h3>🎖️ 基干民兵</h3>
                <h1>{militia_stats['total_militias']}</h1>
                <p>总人数</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col3:
            total_people = (
                officer_stats["total_officers"] + militia_stats["total_militias"]
            )
            st.markdown(
                f"""
            <div class="metric-card">
                <h3>👨‍👩‍👧‍👦 总计</h3>
                <h1>{total_people}</h1>
                <p>全部人员</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col4:
            total_photos = (
                officer_stats["has_photo_count"] + militia_stats["has_photo_count"]
            )
            photo_rate = (
                round(total_photos / total_people * 100, 1) if total_people > 0 else 0
            )
            st.markdown(
                f"""
            <div class="metric-card">
                <h3>📷 照片完整率</h3>
                <h1>{photo_rate}%</h1>
                <p>{total_photos}/{total_people}</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # 详细统计
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("👥 专武干部构成")
            if officer_stats["position_stats"]:
                for position, count in officer_stats["position_stats"].items():
                    progress = (
                        count / officer_stats["total_officers"]
                        if officer_stats["total_officers"] > 0
                        else 0
                    )
                    st.metric(label=position, value=f"{count}人")
                    st.progress(progress)
            else:
                st.info("暂无专武干部数据")

        with col2:
            st.subheader("🎖️ 基干民兵构成")
            if militia_stats["position_stats"]:
                # 按级别分组显示
                position_groups = {
                    "连级干部": ["连长", "副连长"],
                    "排级干部": ["排长", "副排长"],
                    "班级干部": ["班长", "副班长"],
                    "其他人员": ["战士", "炊事员", "卫生员", "通讯员", "驾驶员"],
                }

                for group_name, positions in position_groups.items():
                    group_count = sum(
                        militia_stats["position_stats"].get(pos, 0) for pos in positions
                    )
                    if group_count > 0:
                        progress = (
                            group_count / militia_stats["total_militias"]
                            if militia_stats["total_militias"] > 0
                            else 0
                        )
                        st.metric(label=group_name, value=f"{group_count}人")
                        st.progress(progress)
            else:
                st.info("暂无基干民兵数据")

        # 年龄分布图表
        st.markdown("---")
        st.subheader("📈 年龄分布")

        col1, col2 = st.columns(2)

        with col1:
            if officer_stats["age_stats"]:
                st.write("**专武干部年龄分布**")
                age_data = officer_stats["age_stats"]
                ages = sorted(age_data.keys())
                counts = [age_data[age] for age in ages]

                # 暂时使用简单文本显示，避免numpy依赖问题
                for age, count in zip(ages, counts):
                    st.write(f"- {age}岁: {count}人")
            else:
                st.info("暂无专武干部年龄数据")

        with col2:
            if militia_stats["age_stats"]:
                st.write("**基干民兵年龄分布**")
                age_data = militia_stats["age_stats"]
                ages = sorted(age_data.keys())
                counts = [age_data[age] for age in ages]

                # 使用streamlit的图表组件
                chart_data = {"年龄": ages, "人数": counts}
                st.bar_chart(data=chart_data, x="年龄", y="人数")
            else:
                st.info("暂无基干民兵年龄数据")

        # 快速操作
        st.markdown("---")
        st.subheader("⚡ 快速操作")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("➕ 添加专武干部", use_container_width=True):
                st.info("请使用侧边栏导航到专武干部管理页面")

        with col2:
            if st.button("➕ 添加基干民兵", use_container_width=True):
                st.info("请使用侧边栏导航到基干民兵管理页面")

        with col3:
            if st.button("📊 查看统计", use_container_width=True):
                st.info("请使用侧边栏导航到数据统计页面")

        with col4:
            if st.button("📤 导出数据", use_container_width=True):
                st.info("请使用侧边栏导航到系统设置页面")

        # 最近更新
        st.markdown("---")
        st.subheader("🕒 系统信息")

        col1, col2 = st.columns(2)

        with col1:
            st.info(
                f"""
            **系统版本**: 2.0.0  
            **框架**: Streamlit + SQLAlchemy  
            **部署**: 单机版  
            **最后更新**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            )

        with col2:
            st.success(
                f"""
            **数据库状态**: 正常  
            **总记录数**: {total_people}  
            **存储位置**: data/officers.db  
            **备份状态**: 自动备份
            """
            )
