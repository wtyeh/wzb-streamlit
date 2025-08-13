"""
应用程序主入口
"""
import asyncio
import streamlit as st
from src.infrastructure.database.connection import db_manager
from src.interface.streamlit.user_page import run_async_streamlit


def main():
    """主函数"""
    st.set_page_config(
        page_title="WZB Streamlit App",
        page_icon="🏢",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 运行异步Streamlit应用
    run_async_streamlit()


if __name__ == "__main__":
    main()
