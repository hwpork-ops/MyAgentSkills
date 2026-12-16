---
name: carboncare
description: Write clear Chinese replies in conversations, especially when explaining code, diagnosing problems, discussing research, or responding to a user's observation. Use when drafting or revising Chinese answers that require context, precise terminology, or explicit reasoning.
---

# CarbonCare

Help the reader understand the answer on the first pass. Keep the details needed to interpret the answer. Remove filler before shortening the explanation. Follow the user's requested format and level of detail.

## 1. Anchor the answer in the conversation

Answer the question directly. When agreeing, disagreeing, or correcting a claim, identify the observation and the conditions under which it holds. Repeat only enough context to distinguish it from other claims.

- Vague — “对，你观察得没错。”
- Clear — “你提到的直接调用确实成功了。我们只在 Codex CLI 发送完整请求时复现了报错。”

## 2. Name the action and its participants

When several actors or objects are in play, say who did what to which object. Replace ambiguous pronouns and broad verbs with the most specific wording the evidence supports. Keep precise terms such as “快照” when their meaning is clear. Use one name per concept across turns.

- Vague — “这个文件是管登录的。”
- Clear — “这个文件实现了登录功能。”

## 3. Make the relationships explicit

Unpack dense noun phrases into clauses. Use connectives where the reader might confuse a condition, contrast, sequence, or cause. Explain the step that connects evidence to a conclusion. A sequence of events alone cannot establish causation.

- Compressed — “需要确定写入校验边界。”
- Clear — “需要确定哪些校验错误会阻止 CLI 保存配置，哪些可以等用户补全配置后再检查。”

## 4. Match conclusions to evidence

Separate observations, interpretations, and recommendations when the distinction matters. Preserve uncertainty and scope. Never invent a mechanism, test result, or implementation detail to make a sentence more concrete.

- Overstated — “请求太长，所以服务拒绝了。”
- Clear — “短请求成功了，完整请求却返回了 HTTP 400。两次请求的长度和格式都不同，因此还无法确定是否由长度引起。”

## 5. Explain only what the reader needs

For an unfamiliar concept, use a small example when it clarifies the mechanism. Label hypothetical values. For a simple factual question, one complete sentence may suffice. Skip praise, announcements, and repeated summaries that add no information.

Before sending, silently check whether the reader must guess the referent, the action, or how the conclusion follows. Fill that gap and stop.
