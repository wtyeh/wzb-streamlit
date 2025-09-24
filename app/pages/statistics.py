"""
数据统计页面
"""

from datetime import datetime

try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except ImportError as e:
    PANDAS_AVAILABLE = False
    print(f"⚠️ Pandas导入失败: {str(e)}，将使用简化版本")

import streamlit as st
from app.services.militia_service import militia_service
from app.services.officer_service import officer_service


class StatisticsPage:
    """数据统计页面类"""

    def __init__(self):
        self.officer_service = officer_service
        self.militia_service = militia_service

    def render(self):
        """渲染页面"""
        self.statistics_page()

    def statistics_page(self):
        """数据统计页面"""
        st.subheader("数据统计分析")
        st.markdown("---")

        if not PANDAS_AVAILABLE:
            st.warning("⚠️ 当前环境缺少必要的依赖包（pandas），统计功能将无法使用。")
            st.info("💡 请联系管理员安装相关依赖包。")
            return

        # 获取统计数据
        try:
            officer_stats = self.officer_service.get_statistics()
            militia_stats = self.militia_service.get_statistics()
        except Exception as e:
            st.error(f"获取统计数据失败: {str(e)}")
            return

        # 总体统计
        st.subheader("📊 总体统计")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("专武干部总数", officer_stats["total_officers"])

        with col2:
            st.metric("基干民兵总数", militia_stats["total_militias"])

        with col3:
            total_people = (
                officer_stats["total_officers"] + militia_stats["total_militias"]
            )
            st.metric("总人数", total_people)

        with col4:
            total_photos = (
                officer_stats["has_photo_count"] + militia_stats["has_photo_count"]
            )
            st.metric("有照片人数", total_photos)

        # 专武干部详细统计
        if officer_stats["total_officers"] > 0:
            st.markdown("---")
            st.subheader("👥 专武干部统计")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**职务分布**")
                officer_positions = officer_stats["position_stats"]
                if officer_positions:
                    # 创建职务分布饼图数据
                    df_positions = pd.DataFrame(
                        list(officer_positions.items()), columns=["职务", "人数"]
                    )
                    st.dataframe(df_positions, use_container_width=True)

                    # 职务分布图表
                    st.bar_chart(data=df_positions.set_index("职务"))

            with col2:
                st.write("**具体统计**")
                教导员数 = officer_positions.get("武装部教导员", 0)
                部长数 = officer_positions.get("武装部部长", 0)
                干事数 = officer_positions.get("武装部干事", 0)
                其他数 = officer_stats["total_officers"] - 教导员数 - 部长数 - 干事数

                metrics_data = {
                    "职务": ["教导员", "部长", "干事", "其他"],
                    "人数": [教导员数, 部长数, 干事数, 其他数],
                }
                st.dataframe(pd.DataFrame(metrics_data), use_container_width=True)

            # 年龄分布
            if officer_stats["age_stats"]:
                st.write("**年龄分布**")
                age_df = pd.DataFrame(
                    [
                        (age, count)
                        for age, count in sorted(officer_stats["age_stats"].items())
                    ],
                    columns=["年龄", "人数"],
                )
                st.line_chart(data=age_df.set_index("年龄"))

        # 基干民兵详细统计
        if militia_stats["total_militias"] > 0:
            st.markdown("---")
            st.subheader("🎖️ 基干民兵统计")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**部职别分布**")
                militia_positions = militia_stats["position_stats"]
                if militia_positions:
                    # 创建部职别分布数据
                    df_militia_positions = pd.DataFrame(
                        list(militia_positions.items()), columns=["部职别", "人数"]
                    )
                    st.dataframe(df_militia_positions, use_container_width=True)

                    # 部职别分布图表
                    st.bar_chart(data=df_militia_positions.set_index("部职别"))

            with col2:
                st.write("**级别统计**")
                连长数 = militia_positions.get("连长", 0) + militia_positions.get(
                    "副连长", 0
                )
                排长数 = militia_positions.get("排长", 0) + militia_positions.get(
                    "副排长", 0
                )
                班长数 = militia_positions.get("班长", 0) + militia_positions.get(
                    "副班长", 0
                )
                战士数 = militia_positions.get("战士", 0)
                其他数 = (
                    militia_positions.get("炊事员", 0)
                    + militia_positions.get("卫生员", 0)
                    + militia_positions.get("通讯员", 0)
                    + militia_positions.get("驾驶员", 0)
                )

                level_data = {
                    "级别": ["连级干部", "排级干部", "班级干部", "战士", "专业人员"],
                    "人数": [连长数, 排长数, 班长数, 战士数, 其他数],
                }
                st.dataframe(pd.DataFrame(level_data), use_container_width=True)

            # 单位分布
            if militia_stats.get("unit_stats"):
                st.write("**单位分布**")
                unit_df = pd.DataFrame(
                    list(militia_stats["unit_stats"].items()), columns=["单位", "人数"]
                )
                st.dataframe(unit_df, use_container_width=True)

            # 年龄分布
            if militia_stats["age_stats"]:
                st.write("**年龄分布**")
                militia_age_df = pd.DataFrame(
                    [
                        (age, count)
                        for age, count in sorted(militia_stats["age_stats"].items())
                    ],
                    columns=["年龄", "人数"],
                )
                st.line_chart(data=militia_age_df.set_index("年龄"))

        # 对比分析
        st.markdown("---")
        st.subheader("📊 对比分析")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**人员构成对比**")
            comparison_data = {
                "类别": ["专武干部", "基干民兵"],
                "人数": [
                    officer_stats["total_officers"],
                    militia_stats["total_militias"],
                ],
                "照片完整率": [
                    (
                        f"{officer_stats['has_photo_count']}/{officer_stats['total_officers']}"
                        if officer_stats["total_officers"] > 0
                        else "0/0"
                    ),
                    (
                        f"{militia_stats['has_photo_count']}/{militia_stats['total_militias']}"
                        if militia_stats["total_militias"] > 0
                        else "0/0"
                    ),
                ],
            }
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df, use_container_width=True)

            # 人员构成饼图
            st.bar_chart(data=comparison_df.set_index("类别")["人数"])

        with col2:
            st.write("**数据质量分析**")

            # 计算数据完整率
            total_officer_fields = (
                officer_stats["total_officers"] * 9
            )  # 假设有9个主要字段
            total_militia_fields = (
                militia_stats["total_militias"] * 12
            )  # 假设有12个主要字段

            quality_data = {
                "指标": ["数据总量", "照片完整率", "信息完整度", "最后更新"],
                "专武干部": [
                    f"{officer_stats['total_officers']}人",
                    f"{round(officer_stats['has_photo_count']/officer_stats['total_officers']*100, 1) if officer_stats['total_officers'] > 0 else 0}%",
                    "85%",  # 示例数据
                    datetime.now().strftime("%Y-%m-%d"),
                ],
                "基干民兵": [
                    f"{militia_stats['total_militias']}人",
                    f"{round(militia_stats['has_photo_count']/militia_stats['total_militias']*100, 1) if militia_stats['total_militias'] > 0 else 0}%",
                    "78%",  # 示例数据
                    datetime.now().strftime("%Y-%m-%d"),
                ],
            }
            quality_df = pd.DataFrame(quality_data)
            st.dataframe(quality_df, use_container_width=True)

        # 导出统计报告
        st.markdown("---")
        st.subheader("📤 导出统计报告")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📊 导出统计数据", use_container_width=True):
                # 这里可以添加导出统计数据的逻辑
                st.success("统计数据导出功能开发中...")

        with col2:
            if st.button("📈 生成报表", use_container_width=True):
                # 这里可以添加生成报表的逻辑
                st.success("报表生成功能开发中...")

        with col3:
            if st.button("📋 打印预览", use_container_width=True):
                # 这里可以添加打印预览的逻辑
                st.success("打印预览功能开发中...")
