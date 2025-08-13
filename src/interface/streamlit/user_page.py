"""
Streamlit主页面
"""

import asyncio
from typing import Optional

import streamlit as st

from ...application.dtos.user_dto import CreateUserDTO, UpdateUserDTO
from ...application.services.user_service import UserApplicationService
from ...domain.services.user_service import UserDomainService
from ...infrastructure.database.orm import init_db
from ...infrastructure.database.user_repository_orm import UserRepositoryORM


class UserPage:
    """用户管理页面"""

    def __init__(self):
        self.user_repository = UserRepositoryORM()
        self.user_domain_service = UserDomainService(self.user_repository)
        self.user_service = UserApplicationService(
            self.user_repository, self.user_domain_service
        )

    async def render(self):
        """渲染页面"""
        st.title("用户管理系统")

        # 侧边栏操作
        operation = st.sidebar.selectbox(
            "选择操作", ["查看用户列表", "添加用户", "编辑用户"]
        )

        if operation == "查看用户列表":
            await self._render_user_list()
        elif operation == "添加用户":
            await self._render_add_user()
        elif operation == "编辑用户":
            await self._render_edit_user()

    async def _render_user_list(self):
        """渲染用户列表"""
        st.header("用户列表")

        users = await self.user_service.get_all_users()

        if not users:
            st.info("暂无用户数据")
            return

        # 显示用户表格
        for user in users:
            with st.expander(f"{user.name} ({user.email})"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write(f"**ID:** {user.id}")
                    st.write(f"**状态:** {'激活' if user.is_active else '停用'}")

                with col2:
                    st.write(
                        f"**创建时间:** {user.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
                    )
                    if user.updated_at:
                        st.write(
                            f"**更新时间:** {user.updated_at.strftime('%Y-%m-%d %H:%M:%S')}"
                        )

                with col3:
                    if st.button(f"删除", key=f"delete_{user.id}"):
                        await self._delete_user(user.id)
                        st.rerun()

    async def _render_add_user(self):
        """渲染添加用户页面"""
        st.header("添加用户")

        with st.form("add_user_form"):
            name = st.text_input("姓名", placeholder="请输入用户姓名")
            email = st.text_input("邮箱", placeholder="请输入用户邮箱")

            submitted = st.form_submit_button("添加用户")

            if submitted:
                if not name or not email:
                    st.error("请填写所有必填字段")
                    return

                try:
                    create_dto = CreateUserDTO(name=name, email=email)
                    user = await self.user_service.create_user(create_dto)
                    st.success(f"用户 {user.name} 创建成功！")
                except ValueError as e:
                    st.error(f"创建失败：{str(e)}")
                except Exception as e:
                    st.error(f"创建失败：{str(e)}")

    async def _render_edit_user(self):
        """渲染编辑用户页面（合并搜索和选择，自动搜索）"""
        st.header("编辑用户")
        # 使用 session_state 记录输入内容，实现自动搜索
        if "edit_user_search" not in st.session_state:
            st.session_state["edit_user_search"] = ""
        search_value = st.text_input(
            "输入姓名或邮箱进行搜索（至少2个字符）",
            value=st.session_state["edit_user_search"],
            key="edit_user_search_box",
            on_change=None,
        )
        users = []
        user_options = {}
        selected_user_display = None
        if search_value and len(search_value) >= 2:
            users = await self.user_service.fuzzy_search_users(search_value)
            user_options = {f"{user.name} ({user.email})": user.id for user in users}
            # selectbox 支持输入过滤，合并为一个控件
            selected_user_display = (
                st.selectbox(
                    "选择用户（可输入继续筛选）",
                    options=list(user_options.keys()),
                    key="edit_user_combined_selectbox",
                    index=0 if user_options else None,
                    placeholder="请输入关键词...",
                )
                if user_options
                else None
            )
        if not users:
            st.info("请输入2个及以上字符进行模糊查询，或无匹配用户")
            return
        if not selected_user_display:
            return
        selected_user_id = user_options[selected_user_display]
        selected_user = next(user for user in users if user.id == selected_user_id)
        with st.form("edit_user_form"):
            name = st.text_input("姓名", value=selected_user.name)
            email = st.text_input("邮箱", value=selected_user.email)
            submitted = st.form_submit_button("更新用户")
            if submitted:
                try:
                    update_dto = UpdateUserDTO(
                        id=selected_user_id,
                        name=name if name != selected_user.name else None,
                        email=email if email != selected_user.email else None,
                    )
                    if update_dto.name or update_dto.email:
                        user = await self.user_service.update_user(update_dto)
                        st.success(f"用户 {user.name} 更新成功！")
                    else:
                        st.info("没有检测到更改")
                except ValueError as e:
                    st.error(f"更新失败：{str(e)}")
                except Exception as e:
                    st.error(f"更新失败：{str(e)}")

    async def _delete_user(self, user_id: str):
        """删除用户"""
        try:
            result = await self.user_service.delete_user(user_id)
            if result:
                st.success("用户删除成功！")
            else:
                st.error("用户删除失败")
        except Exception as e:
            st.error(f"删除失败：{str(e)}")


async def main():
    """主函数"""
    # 初始化数据库（ORM）
    await init_db()
    # 渲染页面
    user_page = UserPage()
    await user_page.render()


def run_async_streamlit():
    """运行异步Streamlit应用"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    loop.run_until_complete(main())


if __name__ == "__main__":
    try:
        import streamlit as st

        st.rerun()
    except AttributeError:
        import streamlit as st

        st.experimental_rerun()

    run_async_streamlit()
