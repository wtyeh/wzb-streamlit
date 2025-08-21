"""
应用程序主入口
"""
import asyncio
import locale

import streamlit as st

from src.infrastructure.database.connection import db_manager
from src.infrastructure.database.orm import init_db
from src.interface.streamlit.user_page import UserPage


async def run_user_page():
    """运行用户管理页面"""
    await init_db()
    user_page = UserPage()
    await user_page.render()


async def run_officer_page():
    """运行专武干部管理页面"""
    from src.interface.streamlit.officer_page import OfficerPage
    await init_db()
    officer_page = OfficerPage()
    await officer_page.render()


def run_async_streamlit(page_func):
    """运行异步Streamlit应用"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    loop.run_until_complete(page_func())


def main():
    """主函数"""
    st.set_page_config(
        page_title="WZB Streamlit App",
        page_icon="🏢",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 全局导航侧边栏
    st.sidebar.title("导航")
    
    # 使用超链接样式的导航
    st.sidebar.markdown("### 页面导航")
    
    # 获取当前页面状态
    if "current_page" not in st.session_state:
        st.session_state.current_page = "用户管理"
    
    # 创建超链接样式的导航
    if st.session_state.current_page == "用户管理":
        st.sidebar.markdown("**🔸 用户管理**")
    else:
        if st.sidebar.button("🔹 用户管理", key="nav_user"):
            st.session_state.current_page = "用户管理"
            st.rerun()
    
    if st.session_state.current_page == "专武干部管理":
        st.sidebar.markdown("**🔸 专武干部管理**")
    else:
        if st.sidebar.button("🔹 专武干部管理", key="nav_officer"):
            st.session_state.current_page = "专武干部管理"
            st.rerun()
    
    nav_page = st.session_state.current_page

    if nav_page == "用户管理":
        run_async_streamlit(run_user_page)
    elif nav_page == "专武干部管理":
        run_async_streamlit(run_officer_page)


if __name__ == "__main__":
    main()
