"""
自定义样式和中文化配置
"""

# Streamlit界面中文化CSS
CHINESE_CSS = """
<style>
/* 减少页面顶部空白，将标题往上移 */
.main .block-container {
    padding-top: 0.5rem !important;
}

/* 针对stHeading元素减少标题的上边距 */
.stHeading {
    margin-top: 0 !important;
    padding-top: 0 !important;
}

/* 针对stHeading内的h1标题 */
.stHeading h1 {
    margin-top: 0 !important;
    padding-top: 0 !important;
    margin-bottom: 0.5rem !important;
}

/* 减少第一个元素（通常是标题）的上边距 */
.main .block-container > .element-container:first-child {
    margin-top: 0 !important;
}

/* 数据编辑器中文化 */
.stDataFrame [data-testid="data-editor-toolbar"] button[title="Download"] span {
    font-size: 0;
}
.stDataFrame [data-testid="data-editor-toolbar"] button[title="Download"] span:after {
    content: "下载";
    font-size: 14px;
}

.stDataFrame [data-testid="data-editor-toolbar"] button[title="Search"] span {
    font-size: 0;
}
.stDataFrame [data-testid="data-editor-toolbar"] button[title="Search"] span:after {
    content: "搜索";
    font-size: 14px;
}

.stDataFrame [data-testid="data-editor-toolbar"] button[title="Fullscreen"] span {
    font-size: 0;
}
.stDataFrame [data-testid="data-editor-toolbar"] button[title="Fullscreen"] span:after {
    content: "全屏";
    font-size: 14px;
}

/* 文件上传器中文化 */
.uploadedFile {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

.uploadedFileName {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* 文件上传器按钮和文本中文化 */
[data-testid="stFileUploader"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

[data-testid="stFileUploader"] > div > div > div > button {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* 隐藏右上角菜单按钮 */
[data-testid="stHeaderActionElements"] {
    display: none;
}

/* 隐藏右上角的三点菜单 */
.stApp > header [data-testid="stHeader"] {
    background: transparent;
}

.stApp > header [data-testid="stHeader"] button[kind="header"] {
    display: none;
}

/* 隐藏Deploy按钮和菜单 */
button[data-testid="stHeaderActionElements"] {
    display: none !important;
}

/* 隐藏更多选项菜单 */
[data-testid="stHeader"] button[aria-label="Show more options"] {
    display: none !important;
}

/* 完全隐藏header菜单栏 */
.stApp > header {
    height: 0px;
    padding: 0px;
}

[data-testid="stHeader"] {
    height: 0px;
    padding: 0px;
}

/* 调整主要内容区域位置 */
.stApp > div:first-child {
    margin-top: -80px;
}

/* 更保险的方法：直接隐藏所有header元素 */
header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stFileUploader"] label {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* 文件上传器拖拽区域文本 */
[data-testid="stFileUploader"] [data-testid="fileDropText"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* 已上传文件显示区域 */
[data-testid="stFileUploader"] [data-testid="fileUploaded"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}

/* 文件上传器整体样式优化 */
[data-testid="stFileUploader"] > div {
    border: 2px dashed #d1d5db;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
    background-color: #f9fafb;
    transition: border-color 0.2s;
}

[data-testid="stFileUploader"] > div:hover {
    border-color: #667eea;
    background-color: #f3f4f6;
}

/* 表格头部中文化 */
.stDataFrame thead th {
    font-family: "Source Sans Pro", sans-serif;
    font-weight: 600;
}

/* 按钮样式优化 */
.stButton > button {
    font-family: "Source Sans Pro", sans-serif;
    border-radius: 6px;
    border: 1px solid #ddd;
    font-weight: 500;
}

.stButton > button:hover {
    border-color: #667eea;
    color: #667eea;
}

/* 侧边栏样式 */
.css-1d391kg {
    font-family: "Source Sans Pro", sans-serif;
}

/* 指标卡片样式 */
[data-testid="metric-container"] {
    background: linear-gradient(90deg, #f8f9fa 0%, #ffffff 100%);
    border: 1px solid #e9ecef;
    padding: 1rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* 警告和信息框样式 */
.stAlert {
    font-family: "Source Sans Pro", sans-serif;
}

/* 表单样式 */
.stTextInput > div > div > input {
    font-family: "Source Sans Pro", sans-serif;
}

.stSelectbox > div > div > div {
    font-family: "Source Sans Pro", sans-serif;
}

.stTextArea > div > div > textarea {
    font-family: "Source Sans Pro", sans-serif;
}

/* 标题样式 */
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    font-family: "Source Sans Pro", sans-serif;
    color: #1f2937;
}

/* 数据框样式 */
.dataframe {
    font-family: "Source Sans Pro", sans-serif !important;
}

/* 确保所有文本都使用中文字体 */
* {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Helvetica, Arial, sans-serif;
}
</style>
"""


def apply_chinese_styling():
    """应用中文样式和语言设置"""
    import streamlit as st

    # 应用CSS样式
    st.markdown(CHINESE_CSS, unsafe_allow_html=True)

    # 尝试设置streamlit-change-language为中文
    try:
        from streamlit_change_language import cst

        cst.change("cn")
        print("✅ 成功设置Streamlit界面语言为中文")
    except ImportError:
        print("⚠️ streamlit-change-language未安装，跳过界面语言设置")
    except Exception as e:
        print(f"⚠️ 设置界面语言失败: {e}")
