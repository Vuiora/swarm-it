"""Offline exercise: real Git & swarm-it team ledger, bounded worker, disposable app."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "swarm-it" / "scripts"))

import idea_to_production as ideas  # noqa: E402

BASE = "def export(text):\n    return text.encode('utf-8')\n"
FIXED = BASE.replace("'utf-8'", "'utf-8-sig'")
REGRESSION = """from exporter import export
assert export("name,price\\ntea,2").decode("utf-8-sig") == "name,price\\ntea,2"
"""
OUTCOME = """from exporter import export
from codecs import BOM_UTF8
text = '名称,价格\\n茶,2'
assert export(text).startswith(BOM_UTF8)
assert export(text).decode("utf-8-sig") == text
"""


def git(repo, *args):
    return ideas.team._git(None, list(args), work_tree=repo).stdout.decode().strip()


def choose_encoding(generate, outcome):
    """The fixture can only change one encoding constant. No generated code is executed."""
    prompt = ("Choose the Python codec for an exporter using text.encode(). "
              "Return exactly one JSON object with key encoding. "
              "Allowed values: utf-8, utf-8-sig, utf-16. Requirement: " + outcome)
    answer = ideas.io.loads_json_strict(generate(prompt))
    ideas.require(isinstance(answer, dict) and set(answer) == {"encoding"}
                  and answer["encoding"] in ("utf-8", "utf-8-sig", "utf-16"), "INVALID_EDIT")
    ideas.require(answer["encoding"] != "utf-8", "NO_CHANGE")
    return BASE.replace("'utf-8'", repr(answer["encoding"]))


def exercise(root, implementation=FIXED, model=None):
    root.mkdir(parents=True, exist_ok=False)
    repo, ledger, out = root / "reports", root / "team.git", root / "run"
    repo.mkdir()
    git(repo, "init", "-b", "main")
    for filename, content in [("exporter.py", BASE), ("regression.py", REGRESSION), ("excel.py", OUTCOME)]:
        (repo / filename).write_text(content, encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "Seed exporter and checks")

    project = ideas.io.read_json_strict(str(HERE / "idea_swarm_project.json"))
    feed = "idea_swarm_feedback.json" if model else "idea_swarm_ideas.json"
    rows = ideas.collect(HERE / feed, None)
    preview = ideas.plan(repo, project, rows, out, model)
    ideas.require(len(preview["tasks"]) == 1, "EXPECTED_ONE_TASK")
    task_id, = preview["tasks"]
    call = ideas.team_call
    call(ledger, "init", "--member", "reviewer", "--trusted-submitter", "reviewer")
    profiles = {
        name: {"argv": ["{python}", "-B", script], "repos": ["reports"], "timeout_sec": 30,
               "gate_paths": ["regression.py", "excel.py"]}
        for name, script in [("regression", "regression.py"), ("excel-csv", "excel.py")]
    }
    ideas.save(ideas.team.verify_profiles_path(ledger), {"schema": 1, "profiles": profiles})
    before = ideas.team.run_verify_profile(ideas.team.load_verify_profiles(ledger)["excel-csv"], "reports", repo)
    ideas.require(before["exit_code"] == 1, "EXPECTED_RED_BASELINE")
    call(ledger, "submit", "--tasks", out / "tasks.json", "--repo-dir", repo)
    # Synthetic capacity exists only in this local, offline demo ledger.
    call(ledger, "advertise", "--member", "worker", "--opt-in", "--remaining-pct", "80",
         "--max-contribution-pct", "20", "--allowed-repo", "reports", "--allowed-branch-prefix", "team/")
    task_args = ("--member", "worker", "--task-id", task_id, "--repo-dir", repo)
    claim = call(ledger, "claim", *task_args)["claim"]
    git(repo, "checkout", "-b", claim["branch"], claim["base_oid"])
    if model:
        implementation = choose_encoding(ideas.discovery.local_model(model), preview["needs"][0]["outcome"])
    (repo / "exporter.py").write_text(implementation, encoding="utf-8")
    git(repo, "commit", "-am", "Use UTF-8 BOM for Excel")
    candidate = ideas.head(repo)
    git(repo, "checkout", "main")
    call(ledger, "complete", *task_args, "--commit", candidate, "--used-pct", "1")
    pending = ideas.accept(repo, ledger, task_id, "reviewer")
    ideas.require(pending["state"] == "AWAITING_APPROVAL", "MISSING_APPROVAL_GATE")
    # Simulate independent approval only for the fixture. Never push to a remote.
    ready = ideas.accept(repo, ledger, task_id, "reviewer", candidate)
    ideas.save(out / "release.json", ready)
    git(repo, "merge", "--ff-only", ready["commit_oid"])
    smoke = ideas.team.run_verify_profile(ideas.team.load_verify_profiles(ledger)["excel-csv"], "reports", repo)
    ideas.require(smoke["status"] == "pass" and ideas.head(repo) == candidate, "SMOKE_FAILED")
    return {"mode": "model_fixture" if model else "offline_fixture", "preview": preview, "baseline": before["status"],
            "review": pending["state"], "release": ready, "local_smoke": smoke["status"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, help="Keep the sample repository and receipts in a new directory")
    parser.add_argument("--ollama", help="Use a local model for discovery and the encoding edit")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="idea-") as tmp:
        result = exercise(options.keep or Path(tmp) / "demo", model=options.ollama)
        print(json.dumps(result, indent=2, ensure_ascii=False))
