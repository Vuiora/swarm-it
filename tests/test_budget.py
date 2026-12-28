"""Anti-bloat and stdlib-purity structural budget gate for swarm-it."""

from __future__ import annotations

import ast
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "swarm-it" / "scripts"
TESTS_DIR = REPO_ROOT / "tests"
MAX_LINE_LEN = 120
MAX_CLI_SUBCOMMANDS = 12

# Fallback stdlib allowlist for Python 3.9 (sys.stdlib_module_names arrived in 3.10).
_PY39_STDLIB = frozenset(
    {
        "__future__", "argparse", "collections", "contextlib", "ctypes", "datetime",
        "fcntl", "glob", "hashlib", "json", "math", "msvcrt", "os",
        "pathlib", "platform", "re", "secrets", "shutil", "subprocess",
        "sys", "tempfile", "threading", "time", "typing", "unicodedata",
    }
)
STDLIB_NAMES = getattr(sys, "stdlib_module_names", _PY39_STDLIB)
LOCAL_PACKAGES = frozenset({"swarm_it_lib", "swarm_it"})

AST_BUDGETS = {
    "skills/swarm-it/scripts/swarm_it_lib/idea_pipeline.py": 165,
    "skills/swarm-it/scripts/idea_to_production.py": 265,
    "skills/swarm-it/scripts/swarm_it.py": 2375,
    "skills/swarm-it/scripts/swarm_it_lib/__init__.py": 20,
    "skills/swarm-it/scripts/swarm_it_lib/io_safety.py": 320,
    "skills/swarm-it/scripts/swarm_it_lib/probes_2d.py": 360,
    "skills/swarm-it/scripts/swarm_it_lib/resource_kernel.py": 505,
    "skills/swarm-it/scripts/swarm_it_lib/goal_align.py": 460,
    "skills/swarm-it/scripts/swarm_it_lib/governor.py": 545,
    "skills/swarm-it/scripts/swarm_it_lib/ops.py": 220,
    "skills/swarm-it/scripts/swarm_it_lib/team_store.py": 990,
    "skills/swarm-it/scripts/swarm_it_team.py": 950,
    "skills/swarm-it/scripts/swarm_it_team_run.py": 590,
}

DOC_BYTE_BUDGETS = {
    "skills/swarm-it/references/idea-discovery.md": 4096,
    "skills/swarm-it/references/idea-to-production.md": 6500,
    "AGENTS.md": 4096,
    "CONTRIBUTING.md": 3072,
    "skills/swarm-it/SKILL.md": 2048,
    "skills/swarm-it/references/framework.md": 8192,
    "skills/swarm-it/references/governor.md": 3584,
    "skills/swarm-it/references/goal-alignment.md": 3584,
    "skills/swarm-it/references/team-federation.md": 4096,
    "skills/swarm-it/references/team-runner.md": 4096,
}


class TestBudget(unittest.TestCase):
    def test_pure_stdlib_imports_in_scripts(self) -> None:
        violations = []
        for path in sorted(SCRIPTS_DIR.rglob("*.py")):
            rel = path.relative_to(REPO_ROOT).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        if top not in STDLIB_NAMES and top not in LOCAL_PACKAGES:
                            violations.append(f"{rel}:{node.lineno} import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.level > 0:
                        continue
                    mod = (node.module or "").split(".", 1)[0]
                    if mod and mod not in STDLIB_NAMES and mod not in LOCAL_PACKAGES:
                        violations.append(f"{rel}:{node.lineno} from {node.module} import ...")
        self.assertEqual(violations, [], "Non-stdlib imports found:\n" + "\n".join(violations))

    def test_max_line_length_120(self) -> None:
        violations = []
        for base in (SCRIPTS_DIR, TESTS_DIR):
            for path in sorted(base.rglob("*.py")):
                rel = path.relative_to(REPO_ROOT).as_posix()
                for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if len(line) > MAX_LINE_LEN:
                        violations.append(f"{rel}:{idx} len={len(line)}")
        self.assertEqual(violations, [], "Lines >120 chars:\n" + "\n".join(violations))

    def test_markdown_byte_budgets(self) -> None:
        over = []
        for rel, limit in DOC_BYTE_BUDGETS.items():
            fp = REPO_ROOT / rel
            self.assertTrue(fp.is_file(), f"Missing budgeted doc: {rel}")
            size = len(fp.read_bytes())
            if size > limit:
                over.append(f"{rel}: {size} B > {limit} B")
        self.assertEqual(over, [], "Markdown byte budgets exceeded:\n" + "\n".join(over))

    def test_ast_statement_budgets(self) -> None:
        over = []
        for rel, limit in AST_BUDGETS.items():
            fp = REPO_ROOT / rel
            self.assertTrue(fp.is_file(), f"Missing budgeted module: {rel}")
            tree = ast.parse(fp.read_text(encoding="utf-8"), filename=rel)
            stmts = sum(1 for n in ast.walk(tree) if isinstance(n, ast.stmt))
            if stmts > limit:
                over.append(f"{rel}: {stmts} AST stmts > {limit}")
        self.assertEqual(over, [], "AST budgets exceeded:\n" + "\n".join(over))

    def test_cli_subcommand_cap(self) -> None:
        sys.path.insert(0, str(SCRIPTS_DIR))
        import swarm_it as si

        parser = si.build_parser()
        sub_actions = [a for a in parser._actions if hasattr(a, "choices") and isinstance(a.choices, dict)]
        cmds = set()
        for act in sub_actions:
            if act.dest == "cmd":
                cmds.update(act.choices.keys())
        self.assertLessEqual(len(cmds), MAX_CLI_SUBCOMMANDS, f"CLI commands {sorted(cmds)}")

    def test_no_pycache_artifacts(self) -> None:
        bad = [
            p.relative_to(REPO_ROOT).as_posix()
            for p in REPO_ROOT.rglob("*")
            if ".git" not in p.parts and (p.name == "__pycache__" or p.suffix in (".pyc", ".pyo"))
        ]
        self.assertEqual(bad, [], f"Bytecode artifacts found: {bad}")


if __name__ == "__main__":
    unittest.main()
