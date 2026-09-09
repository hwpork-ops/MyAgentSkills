# Source normalization

When the user supplies an official URL, local file, or document, interpret it as source material and create a temporary candidate YAML for review. Do not copy the source document into the rule store.

Every normalization report has exactly three review lists:

1. Included rules, each with concrete content, scope, severity, source section, and execution capability.
2. Excluded material, with a reason for each omission.
3. Unresolved decisions, which must be answered before writing.

Unresolved content is never written and is never silently downgraded to advisory. The candidate records source locators and retrieval dates in system `profile.sources`; rule-level sources identify the concrete section. The CLI validates schema, details, paths, diffs, digests, and stale targets. The AI owns interpretation and user communication.

Candidates and proposal JSON belong in a temporary directory and can be regenerated after interruption. A custom system profile is stored under the user's system data directory and remains user-maintained; it is not replaced by a bundled catalog upgrade.
