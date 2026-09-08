# C++ 规范技能交付计划

本任务在本仓库维护一个未安装的 cpp-code-style 用户级技能。

## 已完成
- [x] 三级 YAML 数据与 Schema 校验，系统采用外部格式预设
- [x] list 元数据、get 详情、explain 覆盖链和实际执行能力
- [x] propose/apply：确认内容与层级、摘要绑定、过期检查、实际结果返回
- [x] clang-format 检查/修复、UTF-8 无 BOM 检查；语义规则明确待审查
- [x] PV2 用户偏好和 FZ10 项目要求的独立待导入包
- [x] 23 项隔离行为测试，包括真实格式往返、两包导入与项目覆盖
- [x] 技能结构校验和独立只读代码审阅；3 项审阅发现已复现并修复

## 交付边界
未安装技能、未启用真实用户或项目规则、未删除 FZ10 旧规范。
待导入包中的 Tab 宽度等待确认事项见技能 references/migration.md。
当前自动执行器只有 clang-format 和编码检查；命名和注释等按语义规则审查，不声称已有 AST 检查器。

## 验证命令
`python -B -m unittest discover -s cpp-code-style/tests -v`

测试使用 TemporaryDirectory 隔离用户与项目，不读写真实规则数据。
运行环境：Python + PyYAML + jsonschema；真实格式测试使用本机 clang-format 23.1.0-rc3。
