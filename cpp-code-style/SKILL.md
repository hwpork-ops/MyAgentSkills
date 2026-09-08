---
name: cpp-code-style
description: Use when writing, reviewing, formatting, or maintaining C++ code conventions, including user preferences and project-specific overrides.
---

# C++ 编码规范

本技能安装在用户级；用户、项目仅保存规则数据。先查询相关规则再编写或审查 C++。不因调用本技能扩大任务到全仓格式化、安装或构建。

## 渐进式读取

运行 `python -B <skill>/scripts/style.py --project <项目根> list`。
这里只披露元数据。按本次修改涉及的文件、类型、字段、函数和注释选取所有适用规则，再用 `get <id>` 读取详情；有覆盖疑问用 `explain <id>`。不能凭摘要执行复杂规则，也不能因只读索引而漏掉项目例外。

系统基线来自 LLVM、Google 等 clang-format 预设，不是整份外部 C++ 指南。优先级：项目 > 用户 > 系统。同 ID 整条覆盖；不同 ID 的局部替代由 `overrides` 明示，仅对该规则适用对象生效。具体范围仍需阅读详情判定。

- 系统：本技能 `references/system.yaml`，只读
- 用户：`<用户主目录>/.agents/skill-data/cpp-code-style/rules.yaml`
- 项目：`<项目根>/.agents/skill-data/cpp-code-style/rules.yaml`
- 详情：每层自己的 `details/*.yaml`

日常任务不需要全文读取所有规则。维护数据、排查冲突时读 [数据契约](references/data-contract.md)；运行命令或安装依赖时读 [工具使用](references/cli.md)。

## 检查和处理

索引中的 `execution.check/fix` 独立区分 automated、semantic、hybrid、unavailable。
`check <明确的文件列表>` 仅运行具名处理器；`--fix` 只执行已实现且规则允许的自动修复。语义检查由你阅读源码与详情完成，并给出依据；不得把 needs-review、not-executed 或 error 当作通过。

只有 clang-format 和 UTF-8 无 BOM 检查器已实现；命名、类型识别、注释语义等依详情审查。工具版本、SDK 与编译上下文缺失时报告实际限制，不虚构检查结果。使用 clang-format 前查看导出的版本信息；项目可以固定版本。

## 学习与写入：必须确认

发现长期要求时，先提取候选，展示具体内容、适用范围、建议层级、文件和覆盖影响，询问用户**是否写入，以及写入用户级还是项目级**。本次代码纠正不代表授权持久化；没有确认就只用于本次任务。

读取并审查 `propose` 的完整差异，展示给用户；确认准确内容和目标层级后才能 `apply --confirm <digest>`。摘要绑定待写内容，不是用户确认的替代品。用户已明确授权相同内容及层级时不重复问。新增、修改、禁用、删除同样遵循此流程；提案过期则重新展示变化并确认。

写入后返回实际路径、规则 ID、实际内容与最终生效来源；被项目覆盖也必须说明。写规则不隐含修改代码或全仓格式化。`.clang-format` 差异可用 `--with-format` 纳入同一确认方案。

## 初次迁移

`assets/pv2-user/`、`assets/fz10-project/` 是待审阅导入包，不会被自动加载或安装；它们不属于系统默认。迁移步骤及尚待确认项见 [迁移说明](references/migration.md)。当前任务仅需开发代码时，不自动执行迁移。
