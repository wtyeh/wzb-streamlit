# 全局中文语言环境设置说明

## 🎯 设置目标
将系统全局语言环境设置为中文(zh-CN)，确保：
- 日期时间显示为中文格式
- 数字和货币按中文习惯显示
- 字符编码正确处理中文
- Streamlit界面组件显示中文

## ✅ 已实施的设置

### 1. 环境变量设置
在 `main.py` 的 `setup_app()` 函数中设置以下环境变量：

```python
os.environ['LANG'] = 'zh_CN.UTF-8'
os.environ['LC_ALL'] = 'zh_CN.UTF-8'
os.environ['LC_CTYPE'] = 'zh_CN.UTF-8'
os.environ['LC_TIME'] = 'zh_CN.UTF-8'
os.environ['LC_NUMERIC'] = 'zh_CN.UTF-8'
os.environ['LC_MONETARY'] = 'zh_CN.UTF-8'
```

### 2. 系统Locale设置
按优先级尝试设置以下locale：

1. **Linux标准**: `zh_CN.UTF-8`, `zh_CN.utf8`, `zh_CN`
2. **Windows英文版**: `Chinese_China.UTF-8`, `Chinese_China.936`
3. **Windows中文版**: `Chinese (Simplified)_China.UTF-8`, `Chinese (Simplified)_China.936`
4. **通用备选**: `Chinese`, `zh`, `C.UTF-8`

### 3. Streamlit界面中文化
在 `app/utils/chinese_ui.py` 中的 `apply_chinese_styling()` 函数：

- **CSS样式**: 数据编辑器按钮中文化（下载、搜索、全屏）
- **字体设置**: 优先使用中文字体（PingFang SC、Microsoft YaHei等）
- **界面语言**: 通过streamlit-change-language设置为中文

## 🔧 技术实现

### 多平台兼容性
```python
locale_variants = [
    'zh_CN.UTF-8',           # Linux标准
    'zh_CN.utf8',            # Linux变体
    'zh_CN',                 # 简化版本
    'Chinese_China.UTF-8',   # Windows英文版
    'Chinese (Simplified)_China.UTF-8',  # Windows中文版
    'Chinese (Simplified)_China.936',    # Windows GBK
    'Chinese_China.936',     # Windows GBK变体
    'Chinese',               # 简化版本
    'zh',                    # 最简版本
    'C.UTF-8'                # 备用UTF-8
]
```

### 错误处理机制
- 逐个尝试locale设置，直到成功
- 如果所有尝试都失败，保持当前系统locale
- 记录设置结果供调试使用

### Streamlit组件中文化
```python
try:
    from streamlit_change_language import change_language
    change_language('zh')
    print("✅ 成功设置Streamlit界面语言为中文")
except ImportError:
    print("⚠️ streamlit-change-language未安装，跳过界面语言设置")
```

## 📊 测试验证

### 当前系统状态
根据测试结果显示：
- **当前locale**: `Chinese (Simplified)_China.936`
- **字符编码**: `utf-8`
- **中文支持**: ✅ 正常
- **日期格式**: ✅ 支持中文格式化

### 验证方法
使用 `test_locale.py` 脚本可以验证：
- 环境变量设置
- Locale配置状态
- 可用的中文locale
- 日期时间格式化
- 字符编码处理

## 🚀 使用效果

### 界面改进
1. **数据编辑器**: Download → 下载，Search → 搜索，Fullscreen → 全屏
2. **文件上传器**: 使用中文字体优先级
3. **日期显示**: 支持"2025年08月28日"格式
4. **系统信息**: 完整的中文环境支持

### 开发体验
- 自动检测并适配不同操作系统的locale设置
- 友好的错误处理和调试信息
- 无需手动配置，开箱即用

## 📝 维护说明

### 添加新的locale支持
如需支持其他地区的中文locale，在 `locale_variants` 列表中添加：

```python
locale_variants.append('your_new_locale_here')
```

### 扩展界面中文化
在 `CHINESE_CSS` 中添加新的CSS规则：

```css
/* 新组件中文化 */
.your-component .target-element {
    /* 样式规则 */
}
```

### 调试locale问题
运行测试脚本检查当前状态：
```bash
python test_locale.py
```

---

**设置状态**: ✅ **完成**  
**测试验证**: ✅ **通过**  
**维护文档**: ✅ **完整**
