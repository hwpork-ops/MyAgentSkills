# 工具使用

## 环境
Python 3.10+，依赖见技能根 requirements.txt：PyYAML、jsonschema。
环境缺少依赖时按实际安装授权处理；不要在读取规则时自动安装。
clang-format 是 export、格式 check/fix、--with-format 的执行依赖，其他查询无需安装 LLVM。
不编译 C++ 项目。CLI 和 LLVM 工具本身不受被检查项目的 C++11 语言版本约束。

所有子命令之前传入 --project <项目根>；默认当前目录。--user-home 默认当前用户主目录，用于测试时可覆盖。--clang-format 可指定可执行文件。
输出为 UTF-8 JSON。下面省略公共参数：
- list [--layer effective|system|user|project]：元数据，不读取详情
- get <id> [--layer ...]：完整规则
- explain <id>：覆盖链、当前来源和 handler 就绪情况
- validate：校验所有层、所有详情和格式参数重复项；不是 C++ 代码检查
- export：返回 content（精简配置）、resolvedContent（该版本展开后的配置）、toolVersion；不写文件
- propose --layer user|project --input <rules.yaml> [--unset <id>] [--base-style Google] [--with-format] [--out <提案.json>]
- apply --proposal <提案.json> --confirm <用户确认的 digest>
- check <项目内明确文件...> [--rule <id>] [--fix]

--input 可含多条规则，详情相对输入索引解析后复制至目标层。--unset 可重复。--with-format 将当前项目 .clang-format 的完整差异一起放入提案。
--out 只保存供审阅的提案，不应用规则；apply 前把层级、内容和影响展示给用户并获取确认。
设置 enabled:false 是禁用；--unset 是恢复继承，两者不同。

check 不递归枚举仓库、不检查外部引擎、不调用构建。--fix 是本次代码修改授权，独立于规则学习授权。格式检查使用最终配置而非硬盘上可能过期的 .clang-format。
选择部分格式规则仍使用完整格式配置，格式结果合并报告为 format 并列出 ruleIds，不声称逐项诊断。语义规则对所选文件返回待审查；审查者读详情后判定具体适用对象。
需要只做编码检查时可以指定 --rule files.encoding。

## PowerShell 示例
```powershell
python -B <skill>/scripts/style.py --project D:/work/Example list
python -B <skill>/scripts/style.py --project D:/work/Example get naming.struct-field
python -B <skill>/scripts/style.py --project D:/work/Example propose --layer project --input <incoming>/rules.yaml --out <review>/proposal.json
# 展示提案并等待用户确认层级和内容后，使用提案中的完整 digest
python -B <skill>/scripts/style.py --project D:/work/Example apply --proposal <review>/proposal.json --confirm <digest>
```

## 验证本技能
在维护仓库根运行：
`python -B -m unittest discover -s cpp-code-style/tests -v`
测试在临时用户/项目目录运行。没有 clang-format 时真实格式测试显示 skip，其余测试照常执行。

完整 check 始终考虑未被显式格式检查状态排除的系统格式基线；新增编码或语义规则不会取消基线。显式 --rule 只选择对应检查；不选择格式规则时不运行格式检查。
