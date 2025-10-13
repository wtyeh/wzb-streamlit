接下来，我们要替换所有页面的selectbox硬编码的值，针对当前页面
1. 请确保selectbox硬编码的值，必须通过app\utils\config.py读取并显示
2. selectbox的值必须通过app\utils\config.py读取并显示，并且无需默认值
3. 具体实现请参照“app\pages\annual_training_roster.py”

请严格参照“app\pages\militia_outing_register.py”实现，针对当前页面做以下修改：
1. ”添加“清除筛选”按钮
2. 点击“清空筛选”按钮后，所有筛选条件将被重置
3. 确保点击“清空筛选”按钮后，用户输入的筛选条件将被重置

请严格参照“app\pages\officer_management.py”实现，确保当前页面：
1. “政治面貌”字段，严格参照“app\pages\officer_management.py”的“职务”的实现，包括以下方面均被合理的修改：
   - 新增弹窗
   - 编辑弹窗
   - 筛选条件
2. 注意需要严格参照“app\pages\officer_management.py”依赖的文件，确保所有相关文件均被合理的修改（比如model, repository, service等）

请严格参照本页面“政治面貌”字段的实现，确保本页面：
1. “文化程度”字段，严格参照的“政治面貌”的实现，包括以下方面均被合理的修改：
   - 新增弹窗
   - 编辑弹窗
   - 筛选条件

请严格按照新增弹窗，对编辑和查看弹窗进行修改，包括布局、功能等


专武干部管理
    职务
基干民兵花名册
    政治面貌
    文化程度
    部职别
民兵干部花名册
    政治面貌
    文化程度
    民兵干部职别?
普通民兵花名册
    民族
    政治面貌
    文化程度
年度参训民兵花名册
    政治面貌
    民族
    文化程度
    部职别
辖区适龄大学毕业生兵员潜力摸排花名册
    政治面貌
    学历
应征入伍人员花名册
    政治面貌
    文化程度
    民族
退伍军人花名册
    政治面貌
    民族
    文化程度
    军兵种
    军衔
物资器材一览表
    分类
    单位
武装要事记录本
    天气

接下来，我们要替换所有页面的selectbox硬编码的值，针对f附件中的3个页面：
1. 请确保selectbox硬编码的值，必须通过app\utils\config.py读取并显示
2. selectbox的值必须通过app\utils\config.py读取并显示，并且无需默认值
3. 具体实现请参照“app\pages\annual_training_roster.py”