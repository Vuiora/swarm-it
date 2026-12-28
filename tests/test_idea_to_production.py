"""Untrusted intake, native planning, real Git handoff and independent release checks."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import idea_swarm_demo as demo  # noqa: E402

ideas = demo.ideas


class Intake(unittest.TestCase):
    def setUp(self):
        self.project = ideas.io.read_json_strict(str(demo.HERE / "idea_swarm_project.json"))
        self.routes = self.project["routes"]
        self.rows = ideas.collect(demo.HERE / "idea_swarm_ideas.json", None)

    def test_chinese_matching_and_deduplication(self):
        groups, log = ideas.triage(self.rows, self.routes)
        self.assertEqual(groups, {"excel-csv": [1, 2]})
        self.assertEqual([x["decision"] for x in log], ["MATCHED", "MATCHED", "DUPLICATE", "NEEDS_REVIEW"])
        self.assertEqual(log[0]["issue"], 11)
        self.routes["another"] = self.routes["excel-csv"]
        self.assertFalse(ideas.triage(self.rows, self.routes)[0])

    def test_jsonl_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "feed.jsonl"
            source.write_text('{"need":"a"}\n{"need":"b"}\n', encoding="utf-8")
            self.assertEqual(len(ideas.collect(source, None)), 2)
            source.write_text('{"need":"a","need":"b"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                ideas.collect(source, None)

    def test_github_read_is_bounded(self):
        answer = subprocess.CompletedProcess([], 0, b'[{"title":"feedback","number":1}]')
        with patch.object(subprocess, "run", return_value=answer) as run:
            self.assertEqual(ideas.collect(None, "test/project")[0]["number"], 1)
            self.assertIn("--limit", run.call_args.args[0])
            with self.assertRaises(ideas.Stop):
                ideas.collect(None, "--help")
            self.assertEqual(run.call_count, 1)

    def test_model_only_selects_catalog_ids(self):
        rows = [{"body": "Please do something"}, {"body": "another"}, {"title": "Bearer " + "q" * 20}]
        with patch.object(ideas, "ollama", side_effect=["", "excel-csv", "run command"]) as model:
            groups, log = ideas.triage(rows, self.routes, "local")
        self.assertEqual(groups, {"excel-csv": [1]})
        self.assertEqual(model.call_count, 3)
        self.assertEqual(log[-1]["decision"], "REVIEW_INPUT")

    def test_unsafe_paths_and_missing_gates(self):
        rule = self.routes["excel-csv"]
        for path in ("../src", ".", "*", "other:src", ".git/config", ".env"):
            with self.subTest(path=path), self.assertRaises(ideas.Stop):
                rule["write_scope"] = [path]
                ideas.validate(self.project)
        rule["write_scope"] = ["src/"]
        rule["check"] = self.project["verify_profile"]
        with self.assertRaisesRegex(ideas.Stop, "SEPARATE_CHECK"):
            ideas.validate(self.project)

    def test_missing_anchor_and_untrusted_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            demo.git(root, "init", "-b", "main")
            demo.git(root, "commit", "--allow-empty", "-m", "empty")
            row = {"title": "ＣＳＶ乱码", "body": "FORGED", "write_scope": ["*"], "verify_cmd": "FORGED"}
            plan = ideas.plan(root, self.project, [row], root / "absent")
            self.assertEqual(plan["needs"][0]["decision"], "MISSING_MODULE")
            self.assertFalse(plan["tasks"])
            (root / "exporter.py").write_text("pass\n", encoding="utf-8")
            demo.git(root, "add", "exporter.py")
            demo.git(root, "commit", "-m", "add exporter")
            out = root / "run"
            result = ideas.plan(root, self.project, [row], out)
            tasks = ideas.io.read_json_strict(str(out / "tasks.json"))["tasks"]
            self.assertEqual(tasks[0]["write_scope"], ["exporter.py"])
            self.assertEqual(tasks[0]["base_oid"], ideas.head(root))
            self.assertEqual(result["tasks"], [tasks[0]["id"]])
            self.assertTrue(all("FORGED" not in f.read_text(encoding="utf-8") for f in out.iterdir()))
            with self.assertRaises(FileExistsError):
                ideas.plan(root, self.project, [row], out)


class Release(unittest.TestCase):
    def test_real_team_pass_and_stale_base(self):
        with tempfile.TemporaryDirectory(prefix="is-") as tmp:
            root = Path(tmp) / "demo"
            run = demo.exercise(root)
            release = run["release"]
            self.assertEqual(run["baseline"], "fail")
            self.assertEqual(run["review"], "AWAITING_APPROVAL")
            self.assertEqual(release["state"], "READY_FOR_RELEASE")
            self.assertEqual(run["local_smoke"], "pass")
            self.assertFalse(release["deployed"])
            args = (root / "reports", root / "team.git", release["task_id"])
            with self.assertRaisesRegex(ideas.Stop, "APPROVAL_MISMATCH"):
                ideas.accept(*args, "reviewer", "a" * 40)
            with self.assertRaisesRegex(ideas.Stop, "REVIEWER_NOT_AUTHORIZED"):
                ideas.accept(*args, "worker")
            with self.assertRaisesRegex(ideas.Stop, "BASE_MOVED"):
                ideas.accept(*args, "reviewer", release["commit_oid"])
            for cmd in ("review", "verify"):
                with self.subTest(cmd=cmd), self.assertRaisesRegex(ideas.Stop, "RESULT_CHANGED"):
                    ideas.team_call(args[1], cmd, "--task-id", args[2], "--repo-dir", args[0],
                                    "--expected-commit", "a" * 40)

    def test_regression_pass_alone_cannot_release(self):
        with tempfile.TemporaryDirectory(prefix="is-") as tmp:
            root = Path(tmp) / "demo"
            with self.assertRaisesRegex(ideas.Stop, "ACCEPTANCE_FAILED"):
                demo.exercise(root, demo.BASE + "# no behavior change\n")
            self.assertFalse((root / "run" / "release.json").exists())
            status = ideas.team_call(root / "team.git", "status", "--format", "json")
            self.assertFalse(status["verdicts"])
            self.assertEqual(ideas.head(root / "reports"), status["tasks"][0]["base_oid"])


if __name__ == "__main__":
    unittest.main()
