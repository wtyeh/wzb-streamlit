# ChineseQuillEditor 使用指南

## 概述

`ChineseQuillEditor` 是一个专门为中文用户优化的 streamlit-quill 富文本编辑器工具类。它提供了标准化的中文字体、样式和工具栏配置，可以在多个页面间复用。

## 主要特性

- 🎨 **中文字体优化**: 优先使用中文字体（微软雅黑、苹方等）
- 🛠️ **预配置工具栏**: 提供适合中文使用的工具栏选项
- 🎯 **多种模式**: 标准版、简化版、最小化版三种模式
- 📱 **响应式设计**: 自适应不同屏幕尺寸
- 🔧 **一键样式**: 自动应用中文优化的CSS样式

## 安装依赖

确保已安装 streamlit-quill:

```bash
pip install streamlit-quill
```

## 基本使用

### 1. 导入工具类

```python
from ..utils.chinese_quill_editor import ChineseQuillEditor
```

### 2. 标准富文本编辑器

```python
# 在 st.form 外部使用
content = ChineseQuillEditor.render_editor(
    key="my_editor",
    placeholder="请输入内容...",
    apply_styles=True
)
```

### 3. 带初始值的编辑器

```python
content = ChineseQuillEditor.render_editor(
    key="edit_content",
    placeholder="请输入内容...",
    value="<p>现有内容</p>",
    apply_styles=True
)
```

### 4. 简化版编辑器

```python
content = ChineseQuillEditor.render_simple_editor(
    key="simple_editor",
    placeholder="请输入简短内容..."
)
```

### 5. 最小化版编辑器

```python
content = ChineseQuillEditor.render_minimal_editor(
    key="minimal_editor",
    placeholder="请输入备注..."
)
```

## 工具栏配置

### 标准版工具栏
- 标题格式 (H1, H2, H3)
- 文本格式 (粗体、斜体、下划线)
- 列表 (有序列表、无序列表)
- 缩进控制
- 文本对齐 (左对齐、居中、右对齐、两端对齐)
- 颜色设置 (文字颜色、背景色)
- 引用块
- 清除格式

### 简化版工具栏
- 标题格式 (H1, H2)
- 文本格式 (粗体、斜体)
- 列表 (有序列表、无序列表)
- 文本对齐
- 清除格式

### 最小化版工具栏
- 文本格式 (粗体、斜体)
- 项目符号列表
- 清除格式

## 样式特性

### 中文字体栈
```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", 
             "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", 
             "Helvetica Neue", Helvetica, Arial, sans-serif;
```

### 中文优化
- 行高: 1.6 (适合中文阅读)
- 字体大小: 14px
- 段落间距: 12px
- 标题间距: 16px/12px
- 列表缩进: 24px
- 列表项间距: 4px

## 实际应用示例

### 在对话框中使用

```python
@st.dialog("编辑内容", width="large")
def show_edit_dialog(content_id: int):
    # 获取现有内容
    existing_content = get_content_by_id(content_id)
    
    # 富文本编辑器（在form外部）
    st.subheader("内容编辑")
    new_content = ChineseQuillEditor.render_editor(
        key=f"edit_content_{content_id}",
        placeholder="请输入内容...",
        value=existing_content or "",
        apply_styles=True
    )
    
    # 表单（包含其他字段和提交按钮）
    with st.form("content_form"):
        title = st.text_input("标题")
        category = st.selectbox("分类", ["A", "B", "C"])
        
        if st.form_submit_button("保存"):
            # 保存逻辑
            save_content(content_id, title, new_content, category)
            st.success("保存成功！")
            st.rerun()
```

### 在普通页面中使用

```python
def render_content_page():
    st.subheader("内容管理")
    
    # 新建内容区域
    with st.expander("新建内容", expanded=False):
        title = st.text_input("标题")
        
        # 富文本内容
        content = ChineseQuillEditor.render_editor(
            key="new_content_editor",
            placeholder="请输入内容...",
        )
        
        if st.button("发布"):
            if title and content:
                create_content(title, content)
                st.success("发布成功！")
```

## 注意事项

1. **Form限制**: streamlit-quill 不能在 `st.form` 内部使用，必须放在 form 外面
2. **唯一Key**: 每个编辑器实例需要唯一的 key
3. **样式应用**: 建议在每个页面只调用一次 `apply_styles=True`
4. **HTML输出**: 编辑器返回HTML格式的内容
5. **性能考虑**: 避免在循环中创建大量编辑器实例

## 扩展自定义

### 自定义工具栏

```python
custom_toolbar = [
    [{"header": [1, 2, False]}],
    ["bold", "italic"],
    ["link", "image"],
    ["clean"]
]

content = st_quill(
    placeholder="自定义编辑器...",
    html=True,
    key="custom_editor",
    toolbar=custom_toolbar
)

# 应用中文样式
ChineseQuillEditor.apply_chinese_styles()
```

### 自定义样式

```python
# 在应用中文样式后添加自定义CSS
ChineseQuillEditor.apply_chinese_styles()

st.markdown("""
<style>
.ql-editor {
    background-color: #f9f9f9;
}
</style>
""", unsafe_allow_html=True)
```

## 最佳实践

1. **统一使用**: 在项目中统一使用 `ChineseQuillEditor` 而不是直接使用 `st_quill`
2. **合理选择模式**: 根据内容复杂度选择合适的编辑器模式
3. **样式一致性**: 在同一页面中保持样式应用的一致性
4. **错误处理**: 对编辑器返回的内容进行适当的验证和处理
5. **用户体验**: 提供清晰的占位符文本和使用说明
