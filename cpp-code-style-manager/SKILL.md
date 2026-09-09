---
name: cpp-code-style-manager
description: Initialize and maintain the confirmed system, user, and project C++ rule layers.
---

# C++ 规范管理

Use this skill for initialization, rule discovery, importing a user-provided source, learning a preference, upgrading a bundled profile, or modifying, disabling, and deleting a rule. The sibling `cpp-code-style` skill consumes the resulting layers while writing and reviewing C++.

Always resolve the shared CLI as `../cpp-code-style/scripts/style.py` relative to this skill directory. If it is absent, report the missing dependency; never install either skill or any dependency, and never create a duplicate implementation here.

Read [initialization.md](references/initialization.md) for the ordered initialization and maintenance workflow. Read [source-normalization.md](references/source-normalization.md) when a rule source must be interpreted or normalized.

Run `status` first. Process missing layers in system, user, project order. Show the exact proposed content, target path, layer, source, and override effect before every mutation. Use `propose`, ask for explicit confirmation of the displayed proposal and target layer, then use `apply --confirm <digest>`. A digest identifies a proposal; it is not human consent.

Bundled profiles are local snapshots under `assets/system-profiles/`; do not access their official sources during initialization. A user-provided URL, file, or document is a separate custom-source workflow and must retain source metadata without copying the source text into rule data.

An in-task correction is not persistence authorization. Invalid existing data blocks the workflow without overwrite. Preserve completed layers when a later confirmation is declined or the conversation is interrupted. Do not format a repository, rename symbols, build C++, modify an external engine, or import PV2/FZ10 references automatically.
