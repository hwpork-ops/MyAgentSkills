# MyAgentSkills

个人技能的维护与管理仓库。安装由使用者自行完成。

| 技能 | 用途 |
|---|---|
| [cpp-code-style](cpp-code-style/SKILL.md) | C++ 三级规范、渐进披露、确认后学习、格式检查与修复 |

cpp-code-style 当前以 LLVM/Google 等格式预设为系统基线，用户和项目规则分别放在各自的 `.agents/skill-data/cpp-code-style/` 中。
随附 PV2 用户偏好、FZ10 项目规则的待审阅导入包，安装技能不会自动写入或启用这些规则。

- [CLI 与环境要求](cpp-code-style/references/cli.md)
- [数据契约](cpp-code-style/references/data-contract.md)
- [迁移说明与待确认项](cpp-code-style/references/migration.md)

验证：`python -B -m unittest discover -s cpp-code-style/tests -v`
