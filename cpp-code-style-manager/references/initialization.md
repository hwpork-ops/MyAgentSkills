# Initialization and maintenance

The manager owns the workflow; the shared CLI remains non-interactive and deterministic.

## State machine

Run `status` against the explicit project root and user home before inspecting rules.

- `missing` enters that layer's stage.
- `invalid` stops the workflow and reports the path and validation error; never overwrite it as if it were missing.
- `empty` and `valid` both count as initialized.
- All three initialized layers produce `ready: true`.
- A bundled profile revision available in the local catalog is informative and non-blocking.

Each layer receives an independent proposal and confirmation. Cancellation stops before later layers and preserves confirmed earlier layers. `.clang-format` is a separately displayed project target, even when it is included in a proposal.

## Ordered initialization

1. Inspect system, user, and project paths.
2. For a missing system layer, recommend Google by default or use a user-selected custom source. Show the profile metadata, curated coverage, base style, rules, source, target path, and impact. Confirm and apply only after review.
3. For a missing user layer, discuss common long-term preferences. Store only explicit preferences; do not copy system defaults. An empty confirmed file means no user overrides.
4. For a missing project layer, inspect current user decisions, explicit repository documents/configuration, and repeated patterns in project-owned C++ code in that order. Exclude third-party, generated, cache, and external-engine code. Show representative evidence and unresolved decisions. An empty confirmed file means no project overrides.
5. Validate all three layers and report effective source and override chains.

On later runs, `upgradeAvailable` only suggests a bundled candidate. Show a diff and require a new proposal confirmation; never auto-upgrade or block ready work.

For rule modification, disabling, deletion, or learning, show the resulting complete rule content, exact layer, source, override effect, and write path. The current task's correction changes the candidate only; it does not authorize persistence.
