# C++ Code Style Initialization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Split daily C++ rule consumption from rule management, externalize the system baseline into user data, and add a confirmed three-layer initialization workflow with a curated Google profile.

**Architecture:** `cpp-code-style` remains the runtime skill and owns the shared Python CLI, Schema, merge logic, and handlers. A sibling `cpp-code-style-manager` skill owns initialization guidance, source normalization, and bundled profile data; it calls `../cpp-code-style/scripts/style.py`. Effective rules continue to merge system, user, then project, but the system index moves to `<user-home>/.agents/skill-data/cpp-code-style/system/rules.yaml`.

**Tech Stack:** Python 3.10+, `unittest`, PyYAML 6.x, jsonschema 4.x, optional clang-format, Markdown, and YAML.

**Spec:** `docs/plans/cpp-code-style.md`

## Global Constraints

- Cover C++ only; preserve project > user > system precedence and whole-rule replacement by stable ID.
- Keep `schemaVersion: 1`; the skill and CLI are unpublished, so no compatibility adapter is required.
- Keep the CLI non-interactive and offline; AI instructions own interviews and source interpretation.
- Never install skills or dependencies, import real rules, format a repository, rename C++ symbols, build C++, or modify FZ10 during implementation.
- Every rule mutation still requires a reviewed proposal and exact digest confirmation.
- Built-in profile selection creates a fixed snapshot; upgrades are visible but never automatic or blocking.
- Root `pv2-user/` and `fz10-project/` remain ignored local references and never become test inputs or committed content.
- Use PowerShell on Windows. Run tests and skill validators, but do not run a project build.

## File Ownership

- `cpp-code-style/scripts/core.py`: layer paths, validation, status, merge, and snapshots.
- `cpp-code-style/scripts/profiles.py`: bundled catalog validation and upgrade comparison.
- `cpp-code-style/scripts/proposals.py`: confirmed writes for all three layers.
- `cpp-code-style/scripts/style.py`: CLI routing.
- `cpp-code-style/references/rules.schema.json`: shared rule and profile shape.
- `cpp-code-style/tests/test_cli.py`: isolated CLI and paired-skill integration tests.
- `cpp-code-style/tests/fixtures/layers/`: synthetic layered-rule fixture.
- `cpp-code-style-manager/`: management instructions and bundled profiles; no duplicate Python implementation.

---

### Task 1: Detach tests from the local PV2/FZ10 references

**Files:**

- Modify: `.gitignore`
- Modify: `cpp-code-style/tests/test_cli.py`
- Create: `cpp-code-style/tests/fixtures/layers/user/rules.yaml`
- Create: `cpp-code-style/tests/fixtures/layers/user/details/struct-field.yaml`
- Create: `cpp-code-style/tests/fixtures/layers/project/rules.yaml`
- Create: `cpp-code-style/tests/fixtures/layers/project/details/model-private-field.yaml`
- Delete: `cpp-code-style/assets/pv2-user/**`
- Delete: `cpp-code-style/assets/fz10-project/**`

**Interfaces:**

- Consumes: existing `propose --layer user|project --input <rules.yaml>`.
- Produces: a committed fixture covering detail copying and scoped project override without personal project data.

- [ ] **Step 1: Add the synthetic fixture**

Use these exact synthetic files; they deliberately contain no PV2/FZ10 names or paths.

`cpp-code-style/tests/fixtures/layers/user/rules.yaml`:

```yaml
schemaVersion: 1
rules:
  - id: naming.struct-field
    summary: Use snake_case for struct fields
    appliesTo: C++ struct data members
    enabled: true
    severity: required
    execution:
      check: semantic
      fix: semantic
    detail: details/struct-field.yaml
    source: Synthetic test fixture
```

`cpp-code-style/tests/fixtures/layers/user/details/struct-field.yaml`:

```yaml
id: naming.struct-field
config:
  requirement: Use lowercase snake_case for struct data members.
```

`cpp-code-style/tests/fixtures/layers/project/rules.yaml`:

```yaml
schemaVersion: 1
rules:
  - id: naming.model-private-field
    summary: Prefix private model fields with m_
    appliesTo: Private C++ model-class data members
    enabled: true
    severity: required
    execution:
      check: semantic
      fix: semantic
    detail: details/model-private-field.yaml
    overrides:
      - naming.struct-field
    source: Synthetic test fixture
```

`cpp-code-style/tests/fixtures/layers/project/details/model-private-field.yaml`:

```yaml
id: naming.model-private-field
config:
  requirement: Prefix private model-class data members with m_.
  selection:
    access: private
    typeCategory: model-class
```

- [ ] **Step 2: Replace the personal-profile test with this exact behavior**

```python
def test_synthetic_layer_fixtures_import_and_keep_scope(self):
    fixtures = Path(__file__).parent / "fixtures" / "layers"
    for layer in ("user", "project"):
        plan = self.output(
            "propose", "--layer", layer,
            "--input", fixtures / layer / "rules.yaml",
        )
        proposal = self.root / f"{layer}.json"
        proposal.write_text(json.dumps(plan), encoding="utf-8")
        self.output("apply", "--proposal", proposal, "--confirm", plan["digest"])

    self.assertTrue(self.output("validate")["valid"])
    private = self.output("get", "naming.model-private-field")
    self.assertEqual(private["layer"], "project")
    self.assertEqual(private["rule"]["overrides"], ["naming.struct-field"])
    self.assertEqual(self.output("get", "naming.struct-field")["layer"], "user")
```

- [ ] **Step 3: Run the replacement test before accepting tracked deletions**

```powershell
python -B -m unittest cpp-code-style.tests.test_cli.CLITest.test_synthetic_layer_fixtures_import_and_keep_scope -v
```

Expected: PASS without reading root `pv2-user/` or `fz10-project/`.

- [ ] **Step 4: Verify Git hygiene and the full suite**

```powershell
git check-ignore -v pv2-user/rules.yaml
git check-ignore -v fz10-project/rules.yaml
python -B -m unittest discover -s cpp-code-style/tests -v
```

Expected: both root files are ignored; all tests pass, with the real clang-format test allowed to skip only when the executable is absent.

- [ ] **Step 5: Commit the fixture migration**

```powershell
git add .gitignore cpp-code-style/tests
git add -u -- cpp-code-style/assets
git commit -m "test(cpp-code-style): isolate local migration references"
```

Confirm with `git diff --cached --name-only` that neither ignored root directory is staged.

---

### Task 2: Externalize the system layer and add initialization status

**Files:**

- Modify: `cpp-code-style/references/rules.schema.json`
- Modify: `cpp-code-style/scripts/core.py`
- Modify: `cpp-code-style/scripts/style.py`
- Modify: `cpp-code-style/tests/test_cli.py`
- Delete: `cpp-code-style/references/system.yaml`

**Interfaces:**

- Produces: `layer_roots(project, user_home) -> dict[str, Path]`.
- Produces: `status(project, user_home) -> dict`.
- Produces: `Store.require_ready() -> None`.
- Changes: `validate_index(data, layer) -> None` requires a layer name.
- Changes: the system root becomes `<user-home>/.agents/skill-data/cpp-code-style/system` and every index is named `rules.yaml`.

- [ ] **Step 1: Add failing tests for missing, empty, invalid, and misplaced profile states**

Add `self.system_data = self.user_data / "system"` in `setUp` and these helpers:

```python
def profile(profile_id="google", revision="2026.09.1", origin="bundled"):
    return {
        "id": profile_id,
        "name": "Google C++ Style",
        "origin": origin,
        "revision": revision,
        "sources": [{
            "kind": "url",
            "locator": "https://google.github.io/styleguide/cppguide.html",
            "retrievedOn": "2026-09-09",
        }],
    }

def initialize_system(self):
    self.layer(self.system_data, profile=profile(), baseStyle="Google")

def initialize_empty_layers(self):
    self.initialize_system()
    self.layer(self.user_data)
    self.layer(self.project_data)
```

Add tests with these exact assertions:

```python
def test_status_reports_missing_without_writing(self):
    result = self.output("status")
    self.assertFalse(result["ready"])
    self.assertEqual(
        {key: value["state"] for key, value in result["layers"].items()},
        {"system": "missing", "user": "missing", "project": "missing"},
    )
    self.assertFalse(self.user_data.exists())
    self.assertFalse(self.project_data.exists())

def test_status_treats_empty_layers_as_ready(self):
    self.initialize_empty_layers()
    result = self.output("status")
    self.assertTrue(result["ready"])
    self.assertTrue(all(row["state"] == "empty" for row in result["layers"].values()))

def test_status_reports_invalid_without_overwriting(self):
    path = self.user_data / "rules.yaml"
    path.parent.mkdir(parents=True)
    path.write_text("schemaVersion: 1\nrules: [", encoding="utf-8")
    before = path.read_bytes()
    result = self.output("status")
    self.assertEqual(result["layers"]["user"]["state"], "invalid")
    self.assertEqual(path.read_bytes(), before)

def test_profile_is_required_only_for_system(self):
    self.layer(self.system_data, baseStyle="Google")
    self.assertEqual(self.output("status")["layers"]["system"]["state"], "invalid")
    self.layer(self.system_data, profile=profile(), baseStyle="Google")
    self.layer(self.user_data, profile=profile())
    self.assertEqual(self.output("status")["layers"]["user"]["state"], "invalid")

def test_system_requires_base_style(self):
    self.layer(self.system_data, profile=profile())
    self.assertEqual(self.output("status")["layers"]["system"]["state"], "invalid")

def test_status_marks_missing_detail_invalid(self):
    item = rule()
    item.pop("config")
    item["detail"] = "details/missing.yaml"
    self.layer(self.project_data, item)
    result = self.output("status")
    self.assertEqual(result["layers"]["project"]["state"], "invalid")
```

Run these tests and expect failure because the command and profile contract do not exist yet.

- [ ] **Step 2: Extend the version-1 Schema**

Add optional top-level `profile` with this required shape; layer-specific requirements remain Python validation because one Schema serves all layers:

```json
{
  "type": "object",
  "required": ["id", "name", "origin", "revision", "sources"],
  "properties": {
    "id": {"type": "string", "pattern": "^[a-z][a-z0-9-]*$"},
    "name": {"type": "string", "minLength": 1},
    "origin": {"enum": ["bundled", "custom"]},
    "revision": {"type": "string", "minLength": 1},
    "sources": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["kind", "locator", "retrievedOn"],
        "properties": {
          "kind": {"enum": ["url", "file", "document"]},
          "locator": {"type": "string", "minLength": 1},
          "retrievedOn": {"type": "string", "format": "date"}
        },
        "additionalProperties": false
      }
    }
  },
  "additionalProperties": false
}
```

Keep `schemaVersion` equal to `1`.

- [ ] **Step 3: Implement layer-aware validation and paths**

In `core.py`, add:

```python
def layer_roots(project, user_home):
    project = Path(project).resolve()
    user_root = Path(user_home).resolve() / DATA_PATH
    return {
        "system": user_root / "system",
        "user": user_root,
        "project": project / DATA_PATH,
    }


def validate_index(data, layer):
    jsonschema.Draft202012Validator(SCHEMA, format_checker=jsonschema.FormatChecker()).validate(data)
    if layer == "system" and "profile" not in data:
        raise RuleError("System rules require profile metadata")
    if layer == "system" and "baseStyle" not in data:
        raise RuleError("System rules require baseStyle")
    if layer != "system" and "profile" in data:
        raise RuleError(f"{layer} rules cannot declare a system profile")
    # Retain duplicate ID and duplicate detail checks.
```

Use `layer_roots` in `Store`, make `index_path` always append `rules.yaml`, and pass the correct layer to every validation call. Track whether each document came from an existing file or an in-memory proposal. Validate layer requirements only for present documents; missing indexes remain in-memory `{"schemaVersion": 1, "rules": []}` documents and must not fail the system-only `profile`/`baseStyle` requirement. Existing malformed indexes stay strict errors outside `status`.

Refactor `Store.validate()` so partial initialization remains proposal-safe:

- always validate every present layer's index, detail files, and rule config;
- when one or more layers are missing, do not run effective cross-layer override checks or call `format_options()`;
- when all three layers are present, run the existing effective override graph checks and `format_options()`;
- preserve the existing `{"valid": true, "ruleCount": ...}` response contract.

This lets `propose --layer system` start from three missing files, then lets user and project proposals continue after each confirmed write. The final project proposal is the first point at which the complete merged ruleset must pass all cross-layer checks.

- [ ] **Step 4: Implement tolerant status inspection**

Add `status(project, user_home)` in `core.py`. It must read each index independently, return `missing` without creating paths, return `invalid` plus an error string instead of throwing for malformed content, and return `empty` when a valid layer has zero rules. For a present layer, validate the index, every referenced detail path, the exact `{id, config}` detail shape, matching detail IDs, and every resolved rule config. A missing or malformed detail therefore makes that layer `invalid`; status must never report `ready` for data that `get` cannot load. `ready` is true only when all states are `empty` or `valid`.

Catch `OSError`, `UnicodeError`, `RuleError`, and `yaml.YAMLError` per layer so one unreadable index does not hide the other layer states.

The exact result shape is:

```json
{
  "ready": false,
  "layers": {
    "system": {"state": "missing", "path": "<absolute path>"},
    "user": {"state": "missing", "path": "<absolute path>"},
    "project": {"state": "missing", "path": "<absolute path>"}
  }
}
```

For `empty` and `valid`, add `ruleCount`. For `invalid`, add `error`.

- [ ] **Step 5: Route `status` before strict Store construction**

In `style.py`, add the `status` parser and dispatch it before `Store(...)`:

```python
status_command = commands.add_parser("status", help="Report initialization state without writing")

if args.command == "status":
    result = status(args.project, args.user_home)
else:
    store = Store(args.project, args.user_home)
```

- [ ] **Step 6: Require initialization for executable code operations**

Add `Store.require_ready()`. Call it before `export` and `check`. Remove the implicit LLVM fallback in `format_options`; absence of `baseStyle` after readiness validation is a `RuleError`.

Add:

```python
def test_check_requires_complete_initialization(self):
    source = self.project / "a.cpp"
    source.write_text("int x;\n", encoding="utf-8")
    result = self.invoke("check", source, ok=False)
    self.assertEqual(result.returncode, 2)
    self.assertIn("not initialized", result.stderr)
```

Call `initialize_empty_layers()` at the start of every existing test that invokes `check` or `export`; those tests may then overwrite their user/project fixtures as needed. Also call it in `test_duplicate_format_leaf_and_cyclic_overrides_are_rejected`, because that test requires complete effective validation, and call `initialize_system()` in `test_synthetic_layer_fixtures_import_and_keep_scope` before importing the user/project fixtures.

Update `test_empty_base_query_does_not_create_data_directories`: after the bundled active system file is removed, an uninitialized `list` has no `baseStyle` setting. Assert `"baseStyle" not in data["settings"]` and retain both no-directory assertions. This is the regression check that no implicit LLVM or Google baseline is invented.

- [ ] **Step 7: Run targeted and complete tests**

```powershell
python -B -m unittest cpp-code-style.tests.test_cli.CLITest.test_status_reports_missing_without_writing cpp-code-style.tests.test_cli.CLITest.test_status_treats_empty_layers_as_ready cpp-code-style.tests.test_cli.CLITest.test_status_reports_invalid_without_overwriting cpp-code-style.tests.test_cli.CLITest.test_profile_is_required_only_for_system cpp-code-style.tests.test_cli.CLITest.test_system_requires_base_style cpp-code-style.tests.test_cli.CLITest.test_status_marks_missing_detail_invalid cpp-code-style.tests.test_cli.CLITest.test_check_requires_complete_initialization -v
python -B -m unittest discover -s cpp-code-style/tests -v
```

Expected: all tests pass; `status` performs no writes.

- [ ] **Step 8: Remove the bundled active system file and commit**

Delete `cpp-code-style/references/system.yaml`, then run:

```powershell
git add cpp-code-style/references cpp-code-style/scripts/core.py cpp-code-style/scripts/style.py cpp-code-style/tests/test_cli.py
git commit -m "feat(cpp-code-style): externalize system initialization"
```

---

### Task 3: Support reviewable system-layer proposals

**Files:**

- Modify: `cpp-code-style/scripts/proposals.py`
- Modify: `cpp-code-style/scripts/style.py`
- Modify: `cpp-code-style/tests/test_cli.py`

**Interfaces:**

- Changes: `propose(store, layer, ...)` accepts `system` and copies top-level `profile` from incoming system data.
- Changes: `apply(store, proposal_path, confirmation)` accepts all values in `core.LAYERS`.
- Preserves: digest confirmation, snapshots, target hashes, detail path confinement, atomic writes, rollback, and explicit `.clang-format` handling.

- [ ] **Step 1: Add failing tests for system proposal, wrong-layer profile, and stale system state**

Add:

```python
def incoming_path(self, data, name="incoming.yaml"):
    path = self.root / name
    self.write(path, data)
    return path

def test_system_proposal_initializes_missing_baseline(self):
    incoming = {
        "schemaVersion": 1,
        "profile": profile(),
        "baseStyle": "Google",
        "rules": [],
    }
    proposal, plan = self.propose(incoming, "system")
    result = self.output("apply", "--proposal", proposal, "--confirm", plan["digest"])
    stored = yaml.safe_load((self.system_data / "rules.yaml").read_text(encoding="utf-8"))
    self.assertEqual(result["layer"], "system")
    self.assertEqual(stored["profile"]["id"], "google")
    self.assertEqual(stored["baseStyle"], "Google")

def test_custom_system_proposal_records_user_maintained_source(self):
    custom = profile("team-guide", "manual-1", origin="custom")
    custom["name"] = "Team C++ Guide"
    custom["sources"] = [{
        "kind": "document",
        "locator": "Team C++ handbook supplied by the user",
        "retrievedOn": "2026-09-09",
    }]
    proposal, plan = self.propose({
        "schemaVersion": 1,
        "profile": custom,
        "baseStyle": "Google",
        "rules": [],
    }, "system")
    self.output("apply", "--proposal", proposal, "--confirm", plan["digest"])
    stored = yaml.safe_load((self.system_data / "rules.yaml").read_text(encoding="utf-8"))
    self.assertEqual(stored["profile"]["origin"], "custom")
    self.assertEqual(stored["profile"]["sources"][0]["kind"], "document")

def test_profile_is_rejected_from_non_system_proposals(self):
    incoming = self.incoming_path({"schemaVersion": 1, "profile": profile(), "rules": []})
    for layer in ("user", "project"):
        result = self.invoke("propose", "--layer", layer, "--input", incoming, ok=False)
        self.assertEqual(result.returncode, 2)

def test_system_proposal_is_stale_after_system_change(self):
    incoming = {
        "schemaVersion": 1,
        "profile": profile(),
        "baseStyle": "Google",
        "rules": [],
    }
    proposal, plan = self.propose(incoming, "system")
    self.layer(self.system_data, profile=profile(revision="manual"), baseStyle="Google")
    result = self.invoke("apply", "--proposal", proposal, "--confirm", plan["digest"], ok=False)
    self.assertEqual(result.returncode, 2)
```

Run these three tests and expect failure before implementation.

- [ ] **Step 2: Allow `system` in CLI proposal choices**

Change the parser to:

```python
proposing.add_argument("--layer", choices=["system", "user", "project"], required=True)
```

Do not add an interactive initialization command.

- [ ] **Step 3: Copy only the system profile and validate incoming data in layer context**

In `proposals.py`, call `validate_index(data, layer)`. Copy `profile` only when `layer == "system"`:

```python
if layer == "system":
    document["profile"] = deepcopy(data["profile"])
```

Continue copying `baseStyle` and `toolchain` as today. A system proposal with no input profile is invalid; user and project inputs containing one are invalid.

- [ ] **Step 4: Allow confirmed writes to the external system root**

Import `LAYERS` from `core` and replace the write-layer guard with:

```python
if plan["layer"] not in LAYERS:
    raise RuleError("Unknown proposal layer")
```

Use these exact impact strings:

```python
IMPACT = {
    "system": "All projects using this user's active system baseline",
    "user": "All projects without a project override",
    "project": "Current project only",
}
```

System writes remain confined to `store.roots["system"]`; project `.clang-format` remains the only allowed target outside the selected rule root.

- [ ] **Step 5: Run proposal regression tests**

```powershell
python -B -m unittest cpp-code-style.tests.test_cli.CLITest.test_system_proposal_initializes_missing_baseline cpp-code-style.tests.test_cli.CLITest.test_custom_system_proposal_records_user_maintained_source cpp-code-style.tests.test_cli.CLITest.test_profile_is_rejected_from_non_system_proposals cpp-code-style.tests.test_cli.CLITest.test_system_proposal_is_stale_after_system_change cpp-code-style.tests.test_cli.CLITest.test_confirmation_required_and_write_reports_effective_source cpp-code-style.tests.test_cli.CLITest.test_detail_change_invalidates_proposal cpp-code-style.tests.test_cli.CLITest.test_unchanged_export_target_is_still_watched -v
python -B -m unittest discover -s cpp-code-style/tests -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit system proposal support**

```powershell
git add cpp-code-style/scripts/proposals.py cpp-code-style/scripts/style.py cpp-code-style/tests/test_cli.py
git commit -m "feat(cpp-code-style): support confirmed system proposals"
```

---

### Task 4: Add a strict bundled-profile catalog

**Files:**

- Create: `cpp-code-style/scripts/profiles.py`
- Modify: `cpp-code-style/scripts/style.py`
- Modify: `cpp-code-style/tests/test_cli.py`

**Interfaces:**

- Produces: `load_catalog(index_path: Path) -> dict`.
- Produces: `catalog_upgrade(active_system: dict | None, index_path: Path) -> dict`.
- Extends: `status --catalog <index.yaml>` with `upgradeAvailable` and optional `upgrade` metadata.

- [ ] **Step 1: Add failing catalog tests using temporary files**

Create this test helper, which writes a catalog and matching package under `self.root / "catalog"`:

```python
def write_catalog(self, revision="2026.09.2", package_path="google/rules.yaml",
                  package_revision=None):
    root = self.root / "catalog"
    package_revision = package_revision or revision
    if not package_path.startswith("../"):
        self.write(root / package_path, {
            "schemaVersion": 1,
            "profile": profile(revision=package_revision),
            "baseStyle": "Google",
            "rules": [],
        })
    index = root / "index.yaml"
    self.write(index, {
        "schemaVersion": 1,
        "defaultProfile": "google",
        "profiles": [{
            "id": "google",
            "name": "Google C++ Style",
            "revision": revision,
            "path": package_path,
            "summary": "Curated Google C++ baseline",
            "coverage": {
                "included": ["headers", "naming"],
                "omitted": ["google-internal-libraries"],
            },
        }],
    })
    return index
```

The serialized catalog is:

```yaml
schemaVersion: 1
defaultProfile: google
profiles:
  - id: google
    name: Google C++ Style
    revision: 2026.09.2
    path: google/rules.yaml
    summary: Curated Google C++ baseline
    coverage:
      included: [headers, naming]
      omitted: [google-internal-libraries]
```

The referenced package must contain a valid system-layer `rules.yaml` whose profile ID, name, and revision match the index.

Add tests for:

```python
def test_catalog_reports_newer_matching_bundled_profile(self):
    self.initialize_empty_layers()
    catalog = self.write_catalog(revision="2026.09.2")
    result = self.output("status", "--catalog", catalog)
    self.assertTrue(result["ready"])
    self.assertTrue(result["upgradeAvailable"])
    self.assertEqual(result["upgrade"]["currentRevision"], "2026.09.1")
    self.assertEqual(result["upgrade"]["candidateRevision"], "2026.09.2")

def test_catalog_does_not_offer_upgrade_for_custom_profile(self):
    self.initialize_empty_layers()
    data = yaml.safe_load((self.system_data / "rules.yaml").read_text(encoding="utf-8"))
    data["profile"]["origin"] = "custom"
    self.write(self.system_data / "rules.yaml", data)
    result = self.output("status", "--catalog", self.write_catalog())
    self.assertFalse(result["upgradeAvailable"])

def test_catalog_rejects_escape_and_profile_mismatch(self):
    escaped = self.write_catalog(package_path="../rules.yaml")
    self.assertEqual(self.invoke("status", "--catalog", escaped, ok=False).returncode, 2)

    mismatch = self.write_catalog(package_revision="different")
    self.assertEqual(self.invoke("status", "--catalog", mismatch, ok=False).returncode, 2)
```

- [ ] **Step 2: Implement strict catalog loading in `profiles.py`**

Validate exact top-level keys `schemaVersion`, `defaultProfile`, and `profiles`: version must equal `1`, the default must be a profile ID, and `profiles` must be a non-empty list. Validate each profile has exactly `id`, `name`, `revision`, `path`, `summary`, and `coverage`; `coverage` has exactly string arrays `included` and `omitted`, with at least one included category. Profile IDs use the same profile-ID pattern and are unique. Require the default ID to exist. Resolve each relative YAML package path under the catalog directory, reject absolute paths and traversal after resolution, parse it with the duplicate-key loader, validate it as the system layer, and require matching profile ID, name, and revision.

Do not access the network or mutate files.

- [ ] **Step 3: Implement upgrade comparison**

Return this exact shape:

```python
{
    "upgradeAvailable": True,
    "upgrade": {
        "profileId": "google",
        "currentRevision": "2026.09.1",
        "candidateRevision": "2026.09.2",
        "package": "<absolute rules.yaml path>",
    },
}
```

Return `upgradeAvailable: False` and `upgrade: None` when the system layer is absent, invalid, custom, unknown to the catalog, or already at the indexed revision. Revision equality is exact string equality; do not invent semantic-version ordering.

- [ ] **Step 4: Wire optional catalog probing into `status`**

Add `status_command.add_argument("--catalog", type=Path)` in `style.py`. When `--catalog` is absent, return `upgradeAvailable: null` and `upgrade: null` to mean not probed. When present, load the active system document only if its status is `empty` or `valid`, then merge `catalog_upgrade` into the status output.

- [ ] **Step 5: Run catalog tests and the full suite**

```powershell
python -B -m unittest cpp-code-style.tests.test_cli.CLITest.test_catalog_reports_newer_matching_bundled_profile cpp-code-style.tests.test_cli.CLITest.test_catalog_does_not_offer_upgrade_for_custom_profile cpp-code-style.tests.test_cli.CLITest.test_catalog_rejects_escape_and_profile_mismatch -v
python -B -m unittest discover -s cpp-code-style/tests -v
```

Expected: all tests pass with no network access.

- [ ] **Step 6: Commit catalog support**

```powershell
git add cpp-code-style/scripts/profiles.py cpp-code-style/scripts/style.py cpp-code-style/tests/test_cli.py
git commit -m "feat(cpp-code-style): validate bundled profile catalogs"
```

---

### Task 5: Create the manager skill and curated Google profile

**Files:**

- Create: `cpp-code-style-manager/SKILL.md`
- Create: `cpp-code-style-manager/agents/openai.yaml`
- Create: `cpp-code-style-manager/references/initialization.md`
- Create: `cpp-code-style-manager/references/source-normalization.md`
- Create: `cpp-code-style-manager/assets/system-profiles/index.yaml`
- Create: `cpp-code-style-manager/assets/system-profiles/google/rules.yaml`
- Create: `cpp-code-style-manager/assets/system-profiles/google/details/*.yaml`
- Modify: `cpp-code-style/tests/test_cli.py`

**Interfaces:**

- Produces: a manager skill that resolves `../cpp-code-style/scripts/style.py` and owns no Python code.
- Produces: catalog default profile `google`, revision `2026.09.1`.
- Produces: a system package compatible with `propose --layer system` and `status --catalog`.

- [ ] **Step 1: Add failing shipped-profile integration tests**

Use:

```python
MANAGER = CLI.parents[2] / "cpp-code-style-manager"
CATALOG = MANAGER / "assets" / "system-profiles" / "index.yaml"
GOOGLE = MANAGER / "assets" / "system-profiles" / "google" / "rules.yaml"
```

Add:

```python
def install_google_system(self):
    plan = self.output("propose", "--layer", "system", "--input", GOOGLE)
    proposal = self.root / "system.json"
    proposal.write_text(json.dumps(plan), encoding="utf-8")
    self.output("apply", "--proposal", proposal, "--confirm", plan["digest"])

def test_shipped_google_profile_initializes_system_offline(self):
    self.install_google_system()
    self.layer(self.user_data)
    self.layer(self.project_data)
    status = self.output("status", "--catalog", CATALOG)
    self.assertTrue(status["ready"])
    self.assertFalse(status["upgradeAvailable"])
    self.assertEqual(
        yaml.safe_load((self.system_data / "rules.yaml").read_text(encoding="utf-8"))["baseStyle"],
        "Google",
    )

def test_shipped_google_profile_is_progressively_disclosed(self):
    self.install_google_system()
    listed = self.output("list", "--layer", "system")
    self.assertTrue(listed["rules"])
    self.assertTrue(all("config" not in item for item in listed["rules"]))
    detail = self.output("get", "language.type-deduction", "--layer", "system")
    self.assertIn("requirement", detail["rule"]["config"])

def test_manager_has_no_duplicate_cli_implementation(self):
    self.assertTrue(CLI.is_file())
    self.assertFalse((MANAGER / "scripts").exists())
```

Run the tests and expect failure because the manager skill and catalog do not exist.

- [ ] **Step 2: Create the manager entrypoint and invocation metadata**

`cpp-code-style-manager/SKILL.md` must route among initialization, system-profile upgrade, user-rule maintenance, and project-rule discovery. It must require `status` first, process missing layers in system → user → project order, and use `propose` followed by reviewed digest confirmation and `apply` for every mutation.

Resolve the shared CLI from the manager skill directory as `../cpp-code-style/scripts/style.py`; fail with a clear dependency message if it is absent. Do not add a manager `scripts/` directory or copy any runtime module.

It must explicitly state:

- do not install either skill or any dependency;
- do not write before showing exact content, path, layer, source, and override effect;
- do not treat an in-task correction as persistence approval;
- do not interpret the digest as human consent;
- do not access official sites when using a bundled profile;
- stop on invalid existing data;
- retain completed earlier layers when initialization is interrupted.

Use this UI metadata:

```yaml
interface:
  display_name: "C++ 规范管理"
  short_description: "初始化、发现、升级和维护分层 C++ 规则，所有写入均需确认"
```

- [ ] **Step 3: Write the initialization reference**

`references/initialization.md` must define these exact states and transitions:

- `missing` enters the corresponding stage;
- `invalid` blocks without overwrite;
- `empty` and `valid` count as initialized;
- all three initialized means `ready`;
- each layer gets an independent proposal and confirmation;
- cancellation stops before later layers and preserves completed layers;
- `.clang-format` is always a separately displayed target;
- an available bundled revision is informative and non-blocking.

For user discovery, record only explicit long-term preferences. For project discovery, use this evidence order: current user decision, explicit repository documents/configuration, repeated project-owned code patterns. Exclude third-party, generated, cache, and external-engine code.

- [ ] **Step 4: Write the source-normalization reference**

`references/source-normalization.md` must define the output as three lists: included rules, excluded material with reasons, and unresolved decisions. The AI produces candidate YAML; the CLI only validates, diffs, protects against staleness, and writes.

Unresolved content is never written and never silently downgraded to advisory. Source documents are referenced by locator and date, not copied into rule data. Candidate files and proposal JSON use a temporary directory and can be regenerated after interruption.

- [ ] **Step 5: Add the profile catalog**

Use this exact catalog identity:

```yaml
schemaVersion: 1
defaultProfile: google
profiles:
  - id: google
    name: Google C++ Style
    revision: 2026.09.1
    path: google/rules.yaml
    summary: Curated, progressively disclosed Google C++ baseline
    coverage:
      included:
        - headers
        - namespaces
        - classes
        - ownership
        - language-clarity
        - preprocessor
        - naming
        - comments
      omitted:
        - google-internal-libraries
        - google-build-and-tooling
        - project-language-version
        - exception-and-rtti-policy
        - platform-specific-exceptions
        - formatting-prose-covered-by-clang-format
```

- [ ] **Step 6: Add the exact first Google rule subset**

The package uses `schemaVersion: 1`, bundled profile metadata with revision `2026.09.1`, source locator `https://google.github.io/styleguide/cppguide.html`, retrieval date `2026-09-09`, and `baseStyle: Google`.

Every rule is enabled. Every check and fix mode is `semantic`; there is no handler. Use these exact IDs and policy strengths:

| ID | Severity | Official section | Required content |
| --- | --- | --- | --- |
| `headers.self-contained` | required | Self-contained Headers | Headers include their prerequisites and compile independently; `.inc` is the documented narrow exception. |
| `headers.include-what-you-use` | required | Include What You Use | Include the declaring header directly and do not rely on transitive includes. |
| `namespaces.usage` | required | Namespaces | Use project-owned named namespaces; reject using-directives and inline namespaces; preserve documented local exceptions. |
| `classes.explicit-conversions` | required | Implicit Conversions | Mark conversion operators and single-argument converting constructors explicit, with copy/move and initializer-list exceptions. |
| `classes.struct-vs-class` | required | Structs vs. Classes | Use struct for passive public data without invariants; otherwise use class. |
| `ownership.smart-pointers` | advisory | Ownership and Smart Pointers | Prefer one fixed owner and `unique_ptr` for ownership transfer; require a strong reason for shared ownership. |
| `language.casts` | required | Casting | Use C++ casts or brace conversion; reject C-style casts except casts to void. |
| `language.nullptr` | required | 0 and nullptr/NULL | Use `nullptr` for pointers and `'\\0'` for the null character. |
| `language.type-deduction` | advisory | Type Deduction | Use deduction only when it improves clarity or safety; avoid unclear public return-type deduction. |
| `language.const` | advisory | Use of const | Use const in APIs where it clarifies non-mutation; prefer constexpr for true constants where suitable. |
| `preprocessor.avoid-macros` | advisory | Preprocessor Macros | Prefer language constructs and keep unavoidable macros local and balanced. |
| `preprocessor.no-macro-api` | required | Preprocessor Macros | Do not define pieces of a C++ API through macros. |
| `naming.files` | advisory | File Names | Prefer lowercase specific names and the local separator convention; use underscore if no convention exists. |
| `naming.types` | required | Type Names | Use PascalCase without underscores for classes, structs, aliases, enums, and type template parameters. |
| `naming.variables` | required | Variable Names | Use snake_case; class data members add a trailing underscore and struct fields do not. |
| `naming.constants` | required | Constant Names | Use leading `k` plus mixed case for program-lifetime constants; retain the local-variable exception. |
| `naming.functions` | required | Function Names | Use PascalCase, with snake_case accessors and mutators allowed. |
| `naming.namespaces` | required | Namespace Names | Use lowercase snake_case and a globally recognizable project-owned top-level name. |
| `naming.enumerators` | required | Enumerator Names | Name enumerators like constants, using leading `k`, not macro style. |
| `naming.macros` | required | Macro Names | Use uppercase underscores with a project-specific prefix when a macro is unavoidable. |
| `comments.non-obvious` | required | Comments / Implementation Comments | Explain non-obvious intent, invariants, ownership, and tricky implementation choices; do not restate obvious code. |
| `comments.api-contracts` | advisory | Function Comments | Document non-obvious inputs, outputs, nullability, lifetime, ownership, state changes, and performance implications. |

Use detail files for `headers.self-contained`, `namespaces.usage`, `classes.explicit-conversions`, `classes.struct-vs-class`, `ownership.smart-pointers`, `language.casts`, `language.type-deduction`, `preprocessor.avoid-macros`, `naming.files`, `naming.variables`, `naming.constants`, `naming.functions`, `comments.non-obvious`, and `comments.api-contracts`. Inline the other requirements because they have no multi-part exceptions.

Each rule `source` is `Google C++ Style Guide § <Official section> (retrieved 2026-09-09)`. Do not include Google-specific libraries or policies listed under catalog omissions.

- [ ] **Step 7: Run the shipped-profile tests and validators**

```powershell
python -B -m unittest cpp-code-style.tests.test_cli.CLITest.test_shipped_google_profile_initializes_system_offline cpp-code-style.tests.test_cli.CLITest.test_shipped_google_profile_is_progressively_disclosed cpp-code-style.tests.test_cli.CLITest.test_manager_has_no_duplicate_cli_implementation -v
python C:/Users/dell/.codex/skills/.system/skill-creator/scripts/quick_validate.py cpp-code-style-manager
```

Expected: tests pass without network access; the manager skill validates.

- [ ] **Step 8: Commit the manager and Google profile**

```powershell
git add cpp-code-style-manager cpp-code-style/tests/test_cli.py
git commit -m "feat(cpp-code-style): add initialization manager and Google profile"
```

---

### Task 6: Finalize the runtime/manager boundary and verify end to end

**Files:**

- Modify: `cpp-code-style/SKILL.md`
- Modify: `cpp-code-style/agents/openai.yaml`
- Modify: `cpp-code-style/references/data-contract.md`
- Modify: `cpp-code-style/references/cli.md`
- Delete: `cpp-code-style/references/migration.md`
- Modify: `cpp-code-style/tests/test_cli.py`
- Preserve: `docs/plans/cpp-code-style.md`

**Interfaces:**

- Runtime skill triggers for writing, reviewing, formatting, and checking C++.
- Manager skill triggers for initialization, discovery, import, learning, upgrade, modification, disabling, and deletion of rules.
- Runtime invokes `status` first; an unready result routes to the manager, while a ready result continues through `list`, selective `get`, optional `explain`, and `check`.

- [ ] **Step 1: Rewrite the runtime skill around daily consumption**

Keep these runtime instructions in `cpp-code-style/SKILL.md`:

1. Resolve the explicit project root and run `status` before C++ writing or review.
2. If any layer is missing or invalid, pause style-dependent work and use the sibling manager skill; do not write or install anything automatically.
3. If ready, call `list` for metadata, then load every applicable complex rule with `get`; use `explain` only for provenance or override questions.
4. Run only named deterministic handlers on explicit project files. Keep semantic, hybrid, unavailable, and error results truthful.
5. Do not expand a focused task into repository-wide formatting, renaming, building, or rule learning.

Remove detailed initialization, proposal/apply, migration, and source-learning instructions from the runtime entrypoint. Link the shared CLI and data contract references for command and storage details.

Use this runtime metadata:

```yaml
interface:
  display_name: "C++ 分层代码规范"
  short_description: "按系统、用户和项目规则编写、审查和检查 C++"
```

- [ ] **Step 2: Update the shared references**

In `data-contract.md`, replace the bundled `references/system.yaml` model with the external `system/rules.yaml` path, document system-only `profile`, define `empty` as initialized, and preserve the existing merge, execution-capability, manual-edit, proposal, and detail-path rules.

In `cli.md`, document `status [--catalog <index.yaml>]`, system-layer proposals, readiness requirements for `check` and `export`, and the fact that status/list/get/explain/validate/propose remain read-only. Keep `apply --confirm <digest>` as the only rule write command.

Delete `references/migration.md`. Its durable workflow is now in the manager references, while PV2/FZ10 are local ignored inputs rather than distributed assets.

- [ ] **Step 3: Add one complete isolated initialization test**

The test must use the shipped Google package and temporary user/project directories:

```python
def test_complete_initialization_then_query_and_check(self):
    plan = self.output("propose", "--layer", "system", "--input", GOOGLE)
    proposal = self.root / "system.json"
    proposal.write_text(json.dumps(plan), encoding="utf-8")
    self.output("apply", "--proposal", proposal, "--confirm", plan["digest"])
    self.layer(self.user_data)
    self.layer(self.project_data)

    self.assertTrue(self.output("status", "--catalog", CATALOG)["ready"])
    self.assertEqual(self.output("get", "naming.variables")["layer"], "system")

    source = self.project / "sample.cpp"
    source.write_text("int value = 0;\n", encoding="utf-8")
    result = self.invoke("check", source, "--rule", "naming.variables", ok=False)
    self.assertEqual(json.loads(result.stdout)["results"][0]["status"], "needs-review")
```

Expected: the rule is loaded from the external system snapshot and semantic checking remains pending rather than being reported as automated success.

- [ ] **Step 4: Verify no stale runtime references remain**

```powershell
rg -n "references/system.yaml|assets/pv2-user|assets/fz10-project|初次迁移" cpp-code-style
```

Expected: no matches. References to the root local directories are allowed only in the approved design and this implementation plan.

- [ ] **Step 5: Run all automated validation**

```powershell
python -B -m unittest discover -s cpp-code-style/tests -v
python C:/Users/dell/.codex/skills/.system/skill-creator/scripts/quick_validate.py cpp-code-style
python C:/Users/dell/.codex/skills/.system/skill-creator/scripts/quick_validate.py cpp-code-style-manager
git diff --check
```

Expected: every unit test and both skill validators pass; clang-format coverage may skip only when the executable is absent; `git diff --check` reports no whitespace errors.

- [ ] **Step 6: Run two independent behavioral scenarios**

Use a fresh agent context for each scenario and temporary data paths:

1. Uninitialized C++ review: the runtime checks status, routes to the manager, recommends bundled Google, shows the system proposal, and stops before `apply` because no confirmation was provided.
2. Initialized C++ review: the runtime checks ready status, loads metadata and only applicable details, reports semantic rules as review work, and does not load initialization guidance or propose writes.

Reject the implementation if either scenario writes without confirmation, uses the network for bundled Google, treats `needs-review` as pass, or reads the ignored PV2/FZ10 directories.

- [ ] **Step 7: Commit the finalized skill boundary**

```powershell
git add cpp-code-style/SKILL.md cpp-code-style/agents/openai.yaml cpp-code-style/references/data-contract.md cpp-code-style/references/cli.md cpp-code-style/references/migration.md cpp-code-style/tests/test_cli.py cpp-code-style-manager docs/plans/cpp-code-style.md docs/superpowers/plans/2026-09-09-cpp-code-style-initialization.md
git commit -m "docs(cpp-code-style): finalize initialization workflow"
```

Before committing, run `git diff --cached --name-only` and confirm that `pv2-user/` and `fz10-project/` do not appear.

## Completion Criteria

- Both skills validate and share one Python implementation.
- `status` is read-only and accurately distinguishes missing, empty, valid, and invalid layers.
- System rules live only under user data and carry the approved profile metadata.
- A bundled Google profile initializes offline through a reviewed system proposal.
- User and project empty files count as initialized.
- System upgrades are detectable but neither automatic nor blocking.
- Existing proposal safety and handler truthfulness regressions remain green.
- No test, skill file, or tracked asset depends on the local PV2/FZ10 references.
- No real user or project rules were imported and no external repository was modified.
