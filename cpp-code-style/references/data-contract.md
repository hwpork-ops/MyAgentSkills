# 数据契约

## 存储与优先级
每层一份 rules.yaml，schemaVersion 为 1。以 rules.schema.json 校验。
baseStyle 选择外部格式预设；toolchain.clangFormatVersion 可固定精确版本号，如 23.1.0-rc3。系统基线是工具内置格式，不声称覆盖完整 LLVM/Google 编码指南。

rules 是按稳定 id 标识的列表。必填元数据：id、summary、appliesTo、enabled、severity、execution.check、execution.fix。
severity 使用 required/advisory；execution 两项各用 automated/semantic/hybrid/unavailable。
可选 reason、source、overrides。source 是审阅时可追溯的依据，历史文档迁走后不能继续依赖它来理解规则。

config 内联或 detail 引用二选一。详情路径必须为本层 details/ 下的 .yaml，相对路径不允许逃逸；一个详情属于一个 ID。详情文件只含 id、config；其 ID 必须匹配。
config 可包含 handler、options、requirement、parameters、selection、exceptions、check、fix、examples、references。说明可用中文多行文本，不必建立完整的语义条件语言。

## 合并
同 ID：项目整条替换用户，用户整条替换系统，包括 config/详情。
不同 ID：组合生效。format 规则中的原生选项按嵌套叶子汇总；重复设置同一叶子报冲突，不按文件顺序取值。
修改某组格式参数时，在对应层保存该 ID 的完整配置；用 get 获取上层内容再修改。不是把同 ID 的 config 做深合并。
enabled:false 禁用该 ID，unset 删除本层覆盖并恢复继承。上下级相同的显式设置仍保留。

overrides 表示在更具体的适用范围中替代其他 ID；不全局删除被替代规则。工具检测悬空引用和循环；语义对象的重叠由审查者结合 selection 判断，无法判断就报告冲突。初版不会自动推理两个中文 appliesTo 是否交叉。

## 能力真实性
execution 是规则的声明；具名 handler 由代码注册，不允许从 YAML 执行任意命令。
现有 handler：
- clang-format：自动检查、自动修复；原生 options 由实际安装版本验证
- utf8-no-bom：自动检查，无自动修复；不猜测 GBK 等原编码

未知 handler 可以作为尚未实现的规则登记，但运行报告 not-executed。已知 handler 的能力与 automated 声明不符时校验报错。semantic 规则不需要 handler；hybrid 需要一个具名自动部分，其成功仍需要语义审查。
list 不加载详情或探测外部工具，readiness 标为 not-probed；explain 按需探测。

## 手工维护与历史
允许手工编辑，之后运行 validate。YAML 重复键、重复 ID、错误参数和路径越界不接受。
工具重新序列化修改的 YAML，可能调整排版或去掉 YAML 注释；长期说明应保存为 reason、source 或 config 内字段。
详情删除只清理由本次替换或 unset 造成的不再引用的旧详情，不扫描删除整个目录。
项目用自身 Git 管理规则历史；本工具不自动 git commit，不自动提升项目规则到用户级。

## 检查结果
pass：实现的检查通过；violation：检测到问题；needs-review：待语义审查；
not-executed：能力/依赖未就绪；error：执行失败。
完整 check 只在所有结果 pass 时返回 0；发现待处理结果返回 1；配置、参数或执行异常返回 2。
advisory 当前同样报告且影响完整检查退出码，便于不把建议遗漏当作通过。

## 提案
propose 按 ID upsert，不移除未提及的其他规则；显式 --unset 才删除覆盖。
提案含目标层、绝对目标路径、前后内容、统一 diff、相关层与详情摘要、影响范围和 digest。
apply 需要用户已确认的 digest，验证目标上下文与文件摘要；任何已读规则/详情变化都会导致拒绝。
写入以单文件原子替换实现，普通写入异常回滚已写文件；不是跨进程数据库事务，不支持多个写入者同时 apply。摘要避免意外过期或改动，不作为身份认证。

## 外部工具依据
- [clang-format 官方配置](https://clang.llvm.org/docs/ClangFormatStyleOptions.html)
- [clang-tidy 命名检查](https://clang.llvm.org/extra/clang-tidy/checks/readability/identifier-naming.html)
- [clang-tidy 扩展检查](https://clang.llvm.org/extra/clang-tidy/Contributing.html#out-of-tree-check-plugins)

未来增加处理器时，在 core.REGISTRY 注册能力并在 handlers 实现；同步新增实际行为测试。
语法树检查需要匹配项目的编译参数，不能仅用正则声称理解 C++ 类型归属。

--with-format 的目标即使没有内容差异，也纳入过期检查。详情路径在保留与删除判断前规范化，等价路径不造成误删。
