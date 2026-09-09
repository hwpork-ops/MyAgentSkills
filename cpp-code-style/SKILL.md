---
name: cpp-code-style
description: Use when writing, reviewing, formatting, or checking C++ code against confirmed layered rules.
---

# C++ 分层代码规范

本技能负责日常 C++ 编写、审查、格式化和检查；规则初始化、发现、导入、学习、升级及维护由 sibling `cpp-code-style-manager` 负责。用户级和项目级只保存规则数据，不因调用本技能扩大任务到全仓格式化、安装、构建或规则学习。

## 日常流程

1. 解析用户明确指定的项目根目录，运行 `status`。
2. 如果任一层为 `missing` 或 `invalid`，暂停依赖规范的写作或审查，转入 `cpp-code-style-manager`；不自动写入、安装或覆盖。
3. 如果已 `ready`，运行 `list` 读取元数据；根据本次涉及的文件、类型、字段、函数和注释，使用 `get` 读取所有适用复杂规则，只有在需要追溯或解释覆盖时使用 `explain`。
4. 只对明确指定的项目文件运行具名确定性处理器。保持 automated、semantic、hybrid、unavailable 和 error 的真实含义。
5. 不把聚焦任务扩大为全仓格式化、重命名、构建或规则学习。

运行时可使用共享 CLI：`python -B <skill>/scripts/style.py --project <项目根> status|list|get|explain|check`。命令和存储细节见 [CLI 参考](references/cli.md) 与 [数据契约](references/data-contract.md)。

## 渐进式披露

`list` 只返回元数据，不读取 detail。复杂规则必须通过 `get` 加载详情后才能执行语义判断；不能凭摘要改写代码。语义检查由审查者阅读源码和规则详情完成，不得把 `needs-review` 或 `not-executed` 当作通过。

## 检查能力

目前只有 clang-format 和 UTF-8 无 BOM 处理器已实现。命名、类型识别、注释语义等规则保持语义审查状态，不能虚构 AST 检查器或工具结果。工具版本、SDK 和编译上下文缺失时报告实际限制。

规则优先级为项目 > 用户 > 系统。同 ID 是整条替换；不同 ID 的局部替代由 `overrides` 表达。系统活动快照位于 `<用户主目录>/.agents/skill-data/cpp-code-style/system/rules.yaml`，用户和项目规则分别位于各自层的 `rules.yaml`。不读取或自动启用仓库外的示例规则包。
