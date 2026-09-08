"""Exercise the CLI through isolated user and project directories."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

CLI = Path(__file__).resolve().parents[1] / "scripts" / "style.py"


def rule(rule_id="format.indentation", options=None):
    return {
        "id": rule_id, "summary": "Indentation", "appliesTo": "C++ files",
        "enabled": True, "severity": "required",
        "execution": {"check": "automated", "fix": "automated"},
        "config": {"handler": "clang-format", "options": options or {"IndentWidth": 4}},
    }


class CLITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.project = self.root / "project"
        self.project.mkdir()
        self.user_data = self.home / ".agents/skill-data/cpp-code-style"
        self.project_data = self.project / ".agents/skill-data/cpp-code-style"

    def write(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    def invoke(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, "-B", str(CLI), "--project", str(self.project),
             "--user-home", str(self.home), *map(str, args)],
            capture_output=True, encoding="utf-8",
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result

    def output(self, *args):
        return json.loads(self.invoke(*args).stdout)

    def layer(self, path, *rules, **extra):
        self.write(path / "rules.yaml", {"schemaVersion": 1, "rules": list(rules), **extra})

    def propose(self, data, layer="project", *extra):
        source = self.root / "incoming.yaml"
        self.write(source, data)
        result = self.output("propose", "--layer", layer, "--input", source, *extra)
        proposal = self.root / "proposal.json"
        proposal.write_text(json.dumps(result), encoding="utf-8")
        return proposal, result

    def test_project_wins_and_list_does_not_disclose_config(self):
        self.layer(self.user_data, rule(options={"IndentWidth": 2}))
        self.layer(self.project_data, rule(options={"IndentWidth": 8}))
        result = self.output("list")
        self.assertEqual(result["rules"][0]["layer"], "project")
        self.assertNotIn("config", result["rules"][0])
        self.assertEqual(self.output("get", "format.indentation")["rule"]["config"]["options"]["IndentWidth"], 8)
        self.assertEqual([r["layer"] for r in self.output("explain", "format.indentation")["chain"]], ["user", "project"])

    def test_list_does_not_open_detail_but_get_requires_it(self):
        item = rule()
        item.pop("config")
        item["detail"] = "details/missing.yaml"
        self.layer(self.project_data, item)
        self.assertEqual(len(self.output("list")["rules"]), 1)
        self.assertNotEqual(self.invoke("get", item["id"], ok=False).returncode, 0)

    def test_disable_and_unset_are_different(self):
        self.layer(self.user_data, rule(options={"IndentWidth": 2}))
        disabled = rule()
        disabled["enabled"] = False
        self.layer(self.project_data, disabled)
        self.assertFalse(self.output("get", disabled["id"])["rule"]["enabled"])
        plan = self.output("propose", "--layer", "project", "--unset", disabled["id"])
        path = self.root / "unset.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        self.assertEqual(self.output("get", disabled["id"])["layer"], "user")

    def test_confirmation_required_and_write_reports_effective_source(self):
        self.layer(self.project_data, rule(options={"IndentWidth": 8}))
        path, plan = self.propose({"schemaVersion": 1, "rules": [rule()]}, "user")
        self.assertFalse((self.user_data / "rules.yaml").exists())
        self.assertNotEqual(self.invoke("apply", "--proposal", path, ok=False).returncode, 0)
        result = self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        self.assertTrue((self.user_data / "rules.yaml").exists())
        self.assertEqual(result["effective"][0]["layer"], "project")

    def test_detail_change_invalidates_proposal(self):
        item = rule()
        config = item.pop("config")
        item["detail"] = "details/indent.yaml"
        self.layer(self.project_data, item)
        detail = self.project_data / item["detail"]
        self.write(detail, {"id": item["id"], "config": config})
        path, plan = self.propose({"schemaVersion": 1, "rules": [rule(options={"IndentWidth": 8})]})
        self.write(detail, {"id": item["id"], "config": {"handler": "clang-format", "options": {"IndentWidth": 3}}})
        self.assertNotEqual(self.invoke("apply", "--proposal", path, "--confirm", plan["digest"], ok=False).returncode, 0)
        self.assertIn("detail", (self.project_data / "rules.yaml").read_text())

    def test_tampered_plan_is_rejected(self):
        path, plan = self.propose({"schemaVersion": 1, "rules": [rule()]})
        plan["writes"][0]["after"] += "\n# tampered\n"
        path.write_text(json.dumps(plan), encoding="utf-8")
        self.assertNotEqual(self.invoke("apply", "--proposal", path, "--confirm", plan["digest"], ok=False).returncode, 0)
        self.assertFalse((self.project_data / "rules.yaml").exists())

    def test_duplicate_ids_and_path_escape_are_rejected(self):
        self.layer(self.project_data, rule(), rule())
        self.assertNotEqual(self.invoke("validate", ok=False).returncode, 0)
        item = rule()
        item.pop("config")
        item["detail"] = "../outside.yaml"
        self.layer(self.project_data, item)
        self.assertNotEqual(self.invoke("validate", ok=False).returncode, 0)

    def test_duplicate_yaml_keys_rejected(self):
        path = self.project_data / "rules.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("schemaVersion: 1\nrules: []\nrules: []\n", encoding="utf-8")
        self.assertNotEqual(self.invoke("list", ok=False).returncode, 0)

    def test_unknown_format_handler_is_not_reported_as_pass(self):
        item = rule()
        item["config"] = {"handler": "not-installed"}
        self.layer(self.project_data, item)
        source = self.project / "a.cpp"
        source.write_text("int x;\n")
        result = self.invoke("check", source, ok=False)
        self.assertEqual(next(r for r in json.loads(result.stdout)["results"] if r["id"] == item["id"])["status"], "not-executed")

    def test_semantic_check_is_pending(self):
        item = rule("comments.intent")
        item["execution"] = {"check": "semantic", "fix": "semantic"}
        item["config"] = {"requirement": "Explain ownership accurately"}
        self.layer(self.project_data, item)
        source = self.project / "a.cpp"
        source.write_text("int x;\n")
        result = self.invoke("check", source, ok=False)
        self.assertEqual(next(r for r in json.loads(result.stdout)["results"] if r["id"] == item["id"])["status"], "needs-review")

    def test_upsert_preserves_unrelated_rules_and_equal_overrides(self):
        other = rule("format.width", {"ColumnLimit": 120})
        self.layer(self.user_data, rule())
        self.layer(self.project_data, rule(), other)
        path, plan = self.propose({"schemaVersion": 1, "rules": [rule()]})
        self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        rules = self.output("list")["rules"]
        self.assertEqual(len(rules), 2)
        self.assertTrue(all(r["layer"] == "project" for r in rules))

    @unittest.skipUnless(shutil.which("clang-format"), "clang-format not installed")
    def test_real_formatter_export_check_and_fix(self):
        self.layer(self.user_data, rule(options={"IndentWidth": 2, "UseTab": "Never"}), baseStyle="LLVM")
        self.layer(self.project_data, rule(options={"IndentWidth": 4, "UseTab": "Never"}))
        exported = self.output("export")
        self.assertEqual(yaml.safe_load(exported["content"])["IndentWidth"], 4)
        source = self.project / "a.cpp"
        source.write_text("int main(){return 0;}\n")
        before = source.read_bytes()
        result = self.invoke("check", source, ok=False)
        self.assertEqual(json.loads(result.stdout)["results"][0]["status"], "violation")
        self.assertEqual(source.read_bytes(), before)
        fixed = self.output("check", source, "--fix")
        self.assertEqual(fixed["results"][0]["status"], "pass")
        self.assertEqual(self.output("check", source)["results"][0]["status"], "pass")

    def test_utf8_bom_and_invalid_bytes_are_violations(self):
        item = rule("files.encoding")
        item["config"] = {"handler": "utf8-no-bom"}
        item["execution"]["fix"] = "unavailable"
        self.layer(self.project_data, item)
        source = self.project / "a.cpp"
        for content in (b"\xef\xbb\xbfint x;\n", b"\xff"):
            source.write_bytes(content)
            result = self.invoke("check", source, ok=False)
            self.assertEqual(next(r for r in json.loads(result.stdout)["results"] if r["id"] == item["id"])["status"], "violation")
            self.assertEqual(source.read_bytes(), content)


    def test_shipped_profiles_import_without_installing_and_keep_scope(self):
        assets = CLI.parents[1] / "assets"
        for layer, folder in (("user", "pv2-user"), ("project", "fz10-project")):
            plan = self.output("propose", "--layer", layer, "--input", assets / folder / "rules.yaml")
            path = self.root / (layer + ".json")
            path.write_text(json.dumps(plan), encoding="utf-8")
            self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        self.assertTrue(self.output("validate")["valid"])
        private = self.output("get", "naming.model-private-field")
        self.assertEqual(private["rule"]["overrides"], ["naming.struct-field"])
        self.assertEqual(private["layer"], "project")
        self.assertEqual(self.output("get", "naming.struct-field")["layer"], "user")
        if shutil.which("clang-format"):
            options = yaml.safe_load(self.output("export")["content"])
            self.assertEqual(options["UseTab"], "ForIndentation")
            self.assertEqual(options["ColumnLimit"], 160)

    def test_duplicate_format_leaf_and_cyclic_overrides_are_rejected(self):
        self.layer(self.project_data, rule(), rule("format.other"))
        self.assertNotEqual(self.invoke("validate", ok=False).returncode, 0)
        one, two = rule("a"), rule("b", {"ColumnLimit": 100})
        one["overrides"], two["overrides"] = ["b"], ["a"]
        self.layer(self.project_data, one, two)
        self.assertNotEqual(self.invoke("validate", ok=False).returncode, 0)

    def test_proposal_cannot_overwrite_rules_via_out(self):
        self.layer(self.project_data, rule())
        target = self.project_data / "rules.yaml"
        before = target.read_bytes()
        result = self.invoke("propose", "--layer", "project", "--base-style", "Google", "--out", target, ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(target.read_bytes(), before)

    def test_unavailable_formatter_rule_remains_unexecuted(self):
        item = rule()
        item["execution"]["check"] = "unavailable"
        self.layer(self.project_data, item)
        source = self.project / "a.cpp"
        source.write_text("int x;\n")
        result = self.invoke("check", source, ok=False)
        self.assertEqual(json.loads(result.stdout)["results"][0]["status"], "not-executed")

    @unittest.skipUnless(shutil.which("clang-format"), "clang-format not installed")
    def test_partial_format_fix_respects_other_rules_fix_policy(self):
        blocked = rule("format.width", {"ColumnLimit": 120})
        blocked["execution"]["fix"] = "semantic"
        self.layer(self.project_data, rule(), blocked)
        source = self.project / "a.cpp"
        source.write_text("int main(){return 0;}\n")
        before = source.read_bytes()
        self.invoke("check", source, "--rule", "format.indentation", "--fix", ok=False)
        self.assertEqual(source.read_bytes(), before)

    def test_replacing_detail_with_inline_cleans_only_owned_detail(self):
        item = rule()
        config = item.pop("config")
        item["detail"] = "details/indent.yaml"
        self.layer(self.project_data, item)
        detail = self.project_data / item["detail"]
        self.write(detail, {"id": item["id"], "config": config})
        unrelated = self.project_data / "details/notes.yaml"
        self.write(unrelated, {"note": "keep"})
        path, plan = self.propose({"schemaVersion": 1, "rules": [rule()]})
        self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        self.assertFalse(detail.exists())
        self.assertTrue(unrelated.exists())

    def test_empty_base_query_does_not_create_data_directories(self):
        data = self.output("list")
        self.assertEqual(data["settings"]["baseStyle"], "LLVM")
        self.assertFalse(self.user_data.exists())
        self.assertFalse(self.project_data.exists())


    @unittest.skipUnless(shutil.which("clang-format"), "clang-format not installed")
    def test_nonformat_rule_does_not_suppress_system_baseline(self):
        item = rule("files.encoding")
        item["config"] = {"handler": "utf8-no-bom"}
        item["execution"]["fix"] = "unavailable"
        self.layer(self.project_data, item)
        source = self.project / "a.cpp"
        source.write_text("int main(){return 0;}\n")
        result = self.invoke("check", source, ok=False)
        output = json.loads(result.stdout)
        self.assertFalse(output["complete"])
        self.assertEqual(next(r for r in output["results"] if r["id"] == "format")["status"], "violation")

    @unittest.skipUnless(shutil.which("clang-format"), "clang-format not installed")
    def test_unchanged_export_target_is_still_watched(self):
        self.layer(self.project_data, rule())
        target = self.project / ".clang-format"
        target.write_text(self.output("export")["content"], encoding="utf-8", newline="\n")
        source = rule("comments.intent")
        source["execution"] = {"check": "semantic", "fix": "semantic"}
        source["config"] = {"requirement": "Explain ownership"}
        path, plan = self.propose({"schemaVersion": 1, "rules": [source]}, "project", "--with-format")
        self.assertFalse(any(w["path"] == str(target) for w in plan["writes"]))
        target.write_text("BasedOnStyle: Google\n", encoding="utf-8")
        result = self.invoke("apply", "--proposal", path, "--confirm", plan["digest"], ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("comments.intent", (self.project_data / "rules.yaml").read_text())

    def test_equivalent_detail_path_does_not_delete_retained_file(self):
        item = rule()
        config = item.pop("config")
        item["detail"] = "details/indent.yaml"
        self.layer(self.project_data, item)
        body = {"id": item["id"], "config": config}
        self.write(self.project_data / item["detail"], body)
        incoming = self.root / "incoming/rules.yaml"
        item["detail"] = "details/./indent.yaml"
        self.write(incoming, {"schemaVersion": 1, "rules": [item]})
        self.write(incoming.parent / "details/indent.yaml", body)
        plan = self.output("propose", "--layer", "project", "--input", incoming)
        path = self.root / "alias.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        self.output("apply", "--proposal", path, "--confirm", plan["digest"])
        self.assertEqual(self.output("get", item["id"])["rule"]["config"], config)


if __name__ == "__main__":
    unittest.main()
