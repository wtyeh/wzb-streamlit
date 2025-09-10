# Prompt for this app

## 民兵政治教育记录本

严格参考“militia_officer_roster.py“实现
1. 创建"民兵政治教育记录本”相关功能。
2. 注意表只需要授课名称、授课人、授课时间、授课地点、参加单位、参加人数、主要内容，以及必要的管理字段
3. 列表页依次显示序号、授课名称、授课人、授课时间、授课地点、参加单位、参加人数
4. 注意：新增和修改弹出框，主要内容字段需要使用streamlit-quill来允许用户进行富文本编辑
5. 确保streamlit-quill界面设置为中文显示

## 民兵要事登记本

严格参考“militia_officer_roster.py“实现
1. 创建"民兵要事登记本"相关功能
2. 列表页依次显示序号年月日、单位、事件、值班员（干部）、应参加（参训）人数、实际参加（参训）人数	、到位率（参训率）
3. 所以交互严格参考“militia_officer_roster.py“实现
4. 详情页的布局和mockup页面参考“detail_page_example.html”，mockup页面里面所有的数据都是需要存放在数据库表
5. 动用武器装备情况、训练弹药、油料消耗情况、工作（训练）情况讲评、其他事项，需要使用“chinese_quill_editor.py”
6. 确保streamlit-quill界面设置为中文显示（使用“chinese_quill_editor.py”）