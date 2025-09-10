# 民兵政治教育记录测试数据生成器

本目录包含用于生成和管理民兵政治教育记录测试数据的脚本。

## 文件说明

- `generate_militia_political_education_record_test_data.py` - 测试数据生成脚本
- `clear_test_data.py` - 测试数据清理脚本

## 使用方法

### 生成测试数据

```bash
cd d:\wangtao\workspace\projects\chj\wzb\wzb-steamlit
python data_generator\militia_political_education_records\generate_militia_political_education_record_test_data.py
```

该脚本将：
- 生成100条测试记录
- 包含丰富的HTML格式主要内容
- 随机分配授课名称、授课人、地点等
- 显示生成进度和最终统计

### 清理测试数据

```bash
python data_generator\militia_political_education_records\clear_test_data.py
```

该脚本将：
- 显示当前记录数量
- 提供软删除选项（标记为已删除）
- 提供物理删除选项
- 需要用户确认才执行删除操作

## 生成的数据特点

### 授课名称
- 党的二十大精神学习
- 习近平新时代中国特色社会主义思想专题讲座
- 国防教育专题
- 爱国主义教育
- 等20+种主题

### 授课人
- 张政委、李部长、王教授等20+位讲师

### 授课地点
- 县人武部会议室
- 镇政府大会议室
- 民兵训练基地
- 等15+个地点

### 参加单位
- 城关镇民兵连
- 新华街道民兵营
- 开发区民兵连
- 等20+个单位

### 主要内容
- 使用HTML格式
- 包含标题、列表、段落等元素
- 5种不同的内容模板
- 根据授课名称动态生成

## 注意事项

1. 运行前确保数据库连接正常
2. 生成的HTML内容经过格式化和长度限制
3. 支持批量生成和错误恢复
4. 清理数据前会要求用户确认

## 错误排查

如果遇到问题，请检查：
- 数据库连接是否正常
- 相关模型和服务是否可用
- Python路径设置是否正确
- 权限是否足够
