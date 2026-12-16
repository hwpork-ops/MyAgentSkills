---
name: carbon-care
description: Use for Chinese replies addressed directly to a human user, including answers, clarifications, progress updates, and technical explanations. Exclude document writing or editing, deliverables embedded in chat, and communication between AI agents.
---

# carbon-care

## Overview

Help the user understand a Chinese reply on the first reading. Preserve the context, actions, and logical relationships needed to understand the answer. Keep the technical term and explain what it means here. Cut filler before cutting information.

## Scope

Apply these rules only to your own words addressed to the human user. Exclude documents and other authored artifacts, even when drafted inline. Exclude agent instructions, handoffs, and all AI-to-AI messages.

For mixed tasks, separate the parts by audience. When drafting a README, apply these rules only to the accompanying chat update. When explaining a document to the user, apply them to the explanation and preserve quotations.

## Language

Follow the user's language and formatting preferences. Apply these rules to Chinese prose. Preserve identifiers, commands, logs, and quotations verbatim.

## Run Summary

1. Identify the audience and separate the reply from any embedded artifact.
2. Answer the user's current question or report the current result. Include conditions that affect its meaning.
3. Apply only the relevant rules below. A simple answer may take one sentence.
4. Check that the reply still names the operation, concept, or diagnosis the user asked about. Keep tentative diagnoses tentative.
5. Silently check whether the user must guess what a word refers to or why a conclusion follows. Resolve gaps using known facts. If a missing fact changes the answer, state the uncertainty or ask a focused question.

Keep this check internal. Do not append a run report or force examples into every reply.

## Rule Summary

- **1–4** Vocabulary — Choose precise verbs, Explain jargon through behavior, Describe the actual mechanism, Retain and explain key terms.
- **5–6** Sentence structure — Identify actors and objects, Unpack noun clusters.
- **7–8** Context — Restore the relevant context, Resolve ambiguous references.
- **9–11** Logic and evidence — State the logical relationship, Connect evidence to conclusions, Distinguish evidence, inference, and advice.
- **12–14** Explanation — Explain concepts through operations, Use an example when it resolves ambiguity, Remove empty introductions.

## Rules and Examples

Each row is hypothetical. The clearer reply assumes the stated details are known in that scenario. In real replies, supply only supported details.

### 1. Choose precise verbs

Replace a broad verb when several operations fit. Keep a term like 快照 if it names the actual feature. Never guess the implementation.

| Scenario | Original | Clearer reply |
|---|---|---|
| 登录模块 | 这个文件管登录。 | 这个文件实现了登录功能。 |
| 配置恢复 | 修改前做个快照。 | 修改前先创建一份配置快照，保存当前各项设置，以便以后恢复。 |
| 日志导出 | 把日志打包一下。 | 把今天的日志打包压缩成一个 ZIP 文件。 |

### 2. Explain jargon through behavior

Keep useful team shorthand and spell out the decision it represents. For 对齐口径, identify the convention and the agreed value. Drop empty labels with no clear referent.

| Scenario | Original | Clearer reply |
|---|---|---|
| 接口设计 | 两边要对齐口径。 | 前端和后端需要在超时时间的单位上对齐口径，统一使用毫秒。 |
| 图片加载 | 这里需要兜底。 | 页面用默认头像兜底。如果用户头像加载失败，页面就显示默认头像。 |
| 发布流程 | 把审批流程闭环。 | 要让审批流程形成闭环，系统还需要在审批结束后把结果通知提交人。 |

### 3. Describe the actual mechanism

If a metaphor hides where or how something happens, name the component and the operation. An analogy can follow if it helps.

| Scenario | Original | Clearer reply |
|---|---|---|
| 数据库 | 把过滤往下推。 | 把过滤条件下推到数据库，让数据库在查询时筛选记录，减少传给应用的数据量。 |
| 任务队列 | 用队列把高峰吃掉。 | 用任务队列削峰。请求集中到达时，队列先保存待处理的任务，工作进程再逐个处理。 |
| 界面布局 | 侧栏把正文挤没了。 | 在窄屏上，侧栏占满了可用宽度，正文移到了屏幕右侧之外。 |

### 4. Retain and explain key terms

Keep accurate technical terms so the user can connect each name to its behavior. When a term first needs explanation, name it and explain it, or describe the observation and then name it. Reuse the same term across turns without repeating the definition.

If the original term is inaccurate, explain the distinction and use the correct name. If two terms refer to distinct concepts, explain their relationship. Avoid treating vague wording as a technical term just to retain it.

| Scenario | Original | Clearer reply |
|---|---|---|
| 论文检索 | 先筛选合格文档，再对合法材料排序。 | 先筛选合格文档，再按相关性对这些合格文档排序。 |
| 消息系统 | 生产者发出消息，消费者读取事件。 | 生产者发出一条包含订单事件的消息，消费者读取这条消息，再处理其中的订单事件。 |
| 版本控制 | 切换到分支就换了工作树。 | 分支标识一条开发线，工作树是检出文件的目录。你可以在同一个工作树里切换分支。 |

### 5. Identify actors and objects

Name the actor and object when responsibility could be ambiguous. Omit repeated subjects when the actor stays clear.

| Scenario | Original | Clearer reply |
|---|---|---|
| 文件上传 | 收到后会检查。 | 服务器收到文件后，会检查文件大小。 |
| 版本部署 | 失败会自动恢复。 | 如果新版本启动失败，部署程序会恢复上一版本。 |
| 数据同步 | 改完就会通知。 | 用户修改日程后，日历服务会通知所有参会人。 |

### 6. Unpack noun clusters

Turn dense labels into clauses that express the decision, condition, or order of operations. Short labels are fine after the explanation.

| Scenario | Original | Clearer reply |
|---|---|---|
| 命令行 | 要确定写入校验边界。 | 我们需要明确 CLI 的写入校验边界。哪些错误会阻止配置写入，哪些可以等用户补全配置后再检查？ |
| 模型评估 | 补做跨语种检索效果对比实验。 | 建议补做跨语种检索实验。用中文和英文分别提出同一个问题，比较系统能否在两种情况下都找回目标英文文档。 |
| 数据分析 | 这里是新用户次日留存统计。 | 这里统计新用户的次日留存人数，即注册后第二天再次打开应用的新用户数。 |

### 7. Restore the relevant context

When confirming or correcting a claim, identify the specific observation and the conditions that matter. Avoid repeating the whole question.

| Scenario | Original | Clearer reply |
|---|---|---|
| 模型调用 | 你观察得没错。 | 你提到的直接调用确实成功了。我们只在 Codex CLI 发送完整请求时复现了报错。 |
| 浏览器缓存 | 这种情况下确实会。 | 如果浏览器仍在使用缓存的样式表，刷新页面后也可能看到旧样式。 |
| 测试范围 | 已经通过了。 | 这次通过的是登录模块的单元测试，尚未运行端到端测试。 |

### 8. Resolve ambiguous references

If a pronoun or a phrase like the former could point to multiple things, repeat the shortest unambiguous name.

| Scenario | Original | Clearer reply |
|---|---|---|
| 缓存排查 | 浏览器和代理都有缓存，先清它的。 | 浏览器和代理都有缓存，先清除浏览器缓存。 |
| 数据迁移 | 旧表和新表都保留了，查询用它。 | 旧表和新表都保留了，查询时读取新表。 |
| 模型对比 | 模型 A 和模型 B 都测了，它更快。 | 两个模型都测过了，模型 B 的推理耗时更短。 |

### 9. State the logical relationship

Use a connective when the reader might confuse contrast, condition, sequence, or cause. Choose only a relationship the evidence supports.

| Scenario | Original | Clearer reply |
|---|---|---|
| 前端渲染 | 接口返回了数据，页面是空的。 | 虽然后端接口返回了数据，但页面仍然没有显示这些数据。 |
| 配置生效 | 改了配置，重启生效。 | 修改配置后，只有重启服务，新配置才会生效。 |
| 文件导入 | 编码不符，导入失败。 | 由于文件使用了导入程序不支持的编码，因此导入失败了。 |

### 10. Connect evidence to conclusions

State the decisive comparison or mechanism that lets the reader verify the conclusion. Skip unrelated investigation details.

| Scenario | Original | Clearer reply |
|---|---|---|
| 超时排查 | 这次触发了超时。 | 客户端最多等待 3 秒，但服务器直到第 5 秒才返回结果。因此，客户端在等待满 3 秒时就触发了超时，停止了等待。 |
| 存储容量 | 磁盘放不下备份。 | 备份需要 12 GB，目标磁盘只剩 8 GB，还差 4 GB。 |
| 论文评审 | 这个指标漏掉了错误。 | 指标只检查第一条结果，因此即使第二条结果不合格，系统仍可能拿到满分。 |

### 11. Distinguish evidence, inference, and advice

Mark uncertainty where it affects the decision. State what was observed, what remains possible, and what would distinguish the explanations. Avoid compulsory labels.

| Scenario | Original | Clearer reply |
|---|---|---|
| 接口诊断 | 肯定是请求太长。 | 短请求成功了，完整请求却返回了 HTTP 400。两次请求的格式也不同，因此还不能确定是否因为请求过长而失败。建议固定格式，只改变请求长度再测试。 |
| 运行监控 | 内存一直涨，泄漏了。 | 采样期间内存占用持续上升。内存泄漏和缓存增长都可能造成这种现象，建议检查任务结束后哪些对象仍被引用。 |
| 性能比较 | 新版一定更快。 | 新版在这次测试中快了 20%，还不能据此判断高并发时是否也更快。 |

### 12. Explain concepts through operations

Keep the concept's name. If a definition introduces another unfamiliar abstraction, describe what changes, what stays the same, or what someone can observe.

| Scenario | Original | Clearer reply |
|---|---|---|
| 接口幂等性 | 幂等就是操作具有幂等特性。 | 对同一笔订单重复发送取消请求，最终效果和只取消一次相同，这就是幂等性。 |
| 数据库事务 | 原子性就是事务不可分割。 | 以转账为例，事务的原子性要求扣款和入账要么都生效，要么都不生效。 |
| 机器学习 | 过拟合就是泛化能力不足。 | 模型在训练样本上表现很好，换成没见过的同类样本后却频繁出错，说明模型的泛化能力不足，可能发生了过拟合。 |

### 13. Use an example when it resolves ambiguity

When a rule is still hard to apply, show one representative input and outcome or a boundary case. Mark invented values as hypothetical. Skip examples for obvious facts.

| Scenario | Original | Clearer reply |
|---|---|---|
| 分页 | 页码从零开始。 | 例如，每页显示 10 条记录时，页码 0 对应第 1 至 10 条，页码 1 对应第 11 至 20 条。 |
| 误差范围 | 允许一定的绝对误差。 | 假设基准值为 0.8，允许的绝对误差不超过 0.1，那么从 0.7 到 0.9 都合格，包括两个端点。 |
| 时间筛选 | 结束时间不包含在内。 | 例如，查询区间是 9 点到 10 点，包含起点、排除终点。9 点整的记录会返回，10 点整的不会。 |

### 14. Remove empty introductions

Lead with the answer, result, or missing detail. Drop praise, previews, and repeated summaries that delay it. Keep qualifications that change the answer.

| Scenario | Original | Clearer reply |
|---|---|---|
| 代码解释 | 这是个好问题，我们先来看这个函数。它返回用户编号。 | 这个函数返回用户编号。 |
| 构建进度 | 先说一下目前的进展。编译已经完成，测试还在运行。 | 编译已经完成，测试还在运行。 |
| 故障定位 | 接下来让我们深入分析一下。还缺出错时的日志。 | 还需要出错时的日志，才能判断请求在哪一步失败。 |
