"""
富文本编辑器工具类 - 中文优化的streamlit-quill配置
"""

from typing import Optional

import streamlit as st
from streamlit_quill import st_quill


class ChineseQuillEditor:
    """中文优化的富文本编辑器类"""

    @staticmethod
    def apply_chinese_styles():
        """应用中文优化的CSS样式"""
        st.markdown(
            """
        <style>
        .ql-editor {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
            line-height: 1.6;
            font-size: 14px;
        }
        .ql-toolbar {
            border-top: 1px solid #ccc;
            border-left: 1px solid #ccc;
            border-right: 1px solid #ccc;
            background-color: #f8f9fa;
        }
        .ql-container {
            border-bottom: 1px solid #ccc;
            border-left: 1px solid #ccc;
            border-right: 1px solid #ccc;
            background-color: white;
        }
        .ql-editor p {
            margin-bottom: 12px;
        }
        .ql-editor h1, .ql-editor h2, .ql-editor h3 {
            margin-top: 16px;
            margin-bottom: 12px;
        }
        .ql-editor ul, .ql-editor ol {
            padding-left: 24px;
        }
        .ql-editor li {
            margin-bottom: 4px;
        }
        </style>
        """,
            unsafe_allow_html=True,
        )

    @staticmethod
    def get_chinese_toolbar():
        """获取适合中文使用的工具栏配置"""
        return [
            [{"header": [1, 2, 3, False]}],  # 标题
            ["bold", "italic", "underline"],  # 基本格式
            [{"list": "ordered"}, {"list": "bullet"}],  # 列表
            [{"indent": "-1"}, {"indent": "+1"}],  # 缩进
            [{"align": ["", "center", "right", "justify"]}],  # 对齐
            [{"color": []}, {"background": []}],  # 颜色
            ["blockquote"],  # 引用
            ["clean"],  # 清除格式
        ]

    @staticmethod
    def render_editor(
        key: str,
        placeholder: str = "请输入内容...",
        value: Optional[str] = None,
        apply_styles: bool = True,
        read_only: bool = False,
    ) -> str:
        """
        渲染中文优化的富文本编辑器

        Args:
            key: Streamlit组件的唯一键
            placeholder: 占位符文本
            value: 初始值
            apply_styles: 是否应用中文样式
            read_only: 是否为只读模式

        Returns:
            编辑器内容（HTML格式）
        """
        if apply_styles:
            ChineseQuillEditor.apply_chinese_styles()

        editor_params = {
            "placeholder": placeholder,
            "html": True,
            "key": key,
            "toolbar": ChineseQuillEditor.get_chinese_toolbar(),
            "readonly": read_only,
        }

        if value is not None:
            editor_params["value"] = value

        return st_quill(**editor_params)

    @staticmethod
    def create_editor(
        value: Optional[str] = None,
        key: str = "quill_editor",
        placeholder: str = "请输入内容...",
        toolbar_config: str = "full",
    ) -> str:
        """
        创建中文优化的富文本编辑器

        Args:
            value: 初始值
            key: Streamlit组件的唯一键
            placeholder: 占位符文本
            toolbar_config: 工具栏配置 ("full", "compact", "minimal")

        Returns:
            编辑器内容（HTML格式）
        """
        ChineseQuillEditor.apply_chinese_styles()

        if toolbar_config == "full":
            toolbar = [
                [{"header": [1, 2, 3, False]}],
                ["bold", "italic", "underline", "strike"],
                [{"color": []}, {"background": []}],
                [{"list": "ordered"}, {"list": "bullet"}],
                [{"align": []}],
                ["link", "image"],
                ["clean"],
            ]
        elif toolbar_config == "compact":
            toolbar = [
                [{"header": [1, 2, False]}],
                ["bold", "italic"],
                [{"list": "ordered"}, {"list": "bullet"}],
                [{"align": []}],
                ["clean"],
            ]
        else:  # minimal
            toolbar = [
                ["bold", "italic"],
                [{"list": "bullet"}],
                ["clean"],
            ]

        editor_params = {
            "placeholder": placeholder,
            "html": True,
            "key": key,
            "toolbar": toolbar,
        }

        if value is not None:
            editor_params["value"] = value

        return st_quill(**editor_params)

    @staticmethod
    def render_simple_editor(
        key: str, placeholder: str = "请输入内容...", value: Optional[str] = None
    ) -> str:
        """
        渲染简化版的中文富文本编辑器（更少的工具栏选项）

        Args:
            key: Streamlit组件的唯一键
            placeholder: 占位符文本
            value: 初始值

        Returns:
            编辑器内容（HTML格式）
        """
        ChineseQuillEditor.apply_chinese_styles()

        simple_toolbar = [
            [{"header": [1, 2, False]}],  # 简化的标题选项
            ["bold", "italic"],  # 基本格式
            [{"list": "ordered"}, {"list": "bullet"}],  # 列表
            [{"align": []}],  # 对齐
            ["clean"],  # 清除格式
        ]

        editor_params = {
            "placeholder": placeholder,
            "html": True,
            "key": key,
            "toolbar": simple_toolbar,
        }

        if value is not None:
            editor_params["value"] = value

        return st_quill(**editor_params)

    @staticmethod
    def render_minimal_editor(
        key: str, placeholder: str = "请输入内容...", value: Optional[str] = None
    ) -> str:
        """
        渲染最小化版的中文富文本编辑器（最基本的工具栏）

        Args:
            key: Streamlit组件的唯一键
            placeholder: 占位符文本
            value: 初始值

        Returns:
            编辑器内容（HTML格式）
        """
        ChineseQuillEditor.apply_chinese_styles()

        minimal_toolbar = [
            ["bold", "italic"],  # 只保留粗体和斜体
            [{"list": "bullet"}],  # 只保留项目符号
            ["clean"],  # 清除格式
        ]

        editor_params = {
            "placeholder": placeholder,
            "html": True,
            "key": key,
            "toolbar": minimal_toolbar,
        }

        if value is not None:
            editor_params["value"] = value

        return st_quill(**editor_params)
        return st_quill(**editor_params)
