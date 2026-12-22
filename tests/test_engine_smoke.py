"""Walk the whole course with the real CLI: every solution passes, every untouched scaffold fails.

The solution for exercises/<path> is solutions/<path>. It all runs in a temporary copy of the course,
so it never touches your progress or your exercise files. One exercise: pytest -q 'tests/test_engine_smoke.py::test_exercise[<item id>]'
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from learn_engine import Course

from verifier.repo import _act_problem, _shown
from verifier.workflow import run_workflow

ROOT = Path(__file__).resolve().parent.parent
EXERCISES = [i for i in Course(ROOT, name="smoke").items if i.type == "exercise"]


def verify(course: Path, item_id: str) -> str:
    (course / "progress.txt").write_text(f"{item_id}\n", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(course), "PYTHONDONTWRITEBYTECODE": "1", "COLUMNS": "200"}
    env.pop("STATE_DIR", None)
    env.pop("COURSE_ROOT", None)
    done = subprocess.run([sys.executable, "-m", "cli.main", "verify"], cwd=course, env=env,
                          capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


@pytest.fixture(scope="module")
def course(tmp_path_factory):
    copy = tmp_path_factory.mktemp("smoke") / "course"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(
        ".git", ".venv", "__pycache__", "progress.txt", "playground", "drawings", "images"))
    return copy


def test_curriculum_has_exercises():
    assert EXERCISES and all(i.has_verifier for i in EXERCISES)


@pytest.mark.parametrize("item", EXERCISES, ids=lambda i: i.id)
def test_exercise(course, item):
    if "/stage6/" in item.exercise and (problem := _act_problem()):
        pytest.skip(problem)
    assert (ROOT / item.original).read_bytes() == (ROOT / item.exercise).read_bytes(), "exercise and original differ"

    before = verify(course, item.id)
    assert "FAIL" in before and "Exercise passed" not in before, f"scaffold must fail\n{before}"

    shutil.copyfile(course / "solutions" / Path(item.exercise).relative_to("exercises"), course / item.exercise)
    after = verify(course, item.id)
    assert "Exercise passed" in after, f"solution must pass\n{after}"


# answers that look right and are not: the solution with one change, and the check that must catch it
WRONG = [
    ("ruff_fix", "if bookings is None:", "if not bookings:", "tests still pass"),
    ("deploy_script", "mv ", "cp ", "the open file is not written into"),
    ("deploy_script", 'stays.duckdb"\nmkdir', 'stays.duckdb" && mkdir', "a failed redeploy keeps the live file"),
    ("cut_release", 'version="1.4.0"', 'version="1.3.1"', "right version"),
    ("full_pipeline", "${{ matrix.python-version }}", "matrix.python-version", "setup-uv gets the version"),
    ("cut_release", "git tag -a", "true", "annotated tag"),
]


@pytest.mark.parametrize("item_id, old, new, check", WRONG)
def test_wrong_answer_fails(course, item_id, old, new, check):
    item = next(i for i in EXERCISES if i.id == item_id)
    solution = (ROOT / "solutions" / Path(item.exercise).relative_to("exercises")).read_text()
    assert old in solution
    (course / item.exercise).write_text(solution.replace(old, new))
    out = verify(course, item_id)
    assert f"FAIL {check}" in out, out


def test_pull_request_does_not_run_on_main(tmp_path):
    workflow = {"jobs": {"a": {"steps": [{"run": "echo $GITHUB_REF ${{ github.ref_name }}"}]}}}
    assert "refs/pull/7/merge 7/merge" in run_workflow(workflow, tmp_path, event="pull_request")["a"].log
    assert "refs/heads/main main" in run_workflow(workflow, tmp_path)["a"].log


def test_learners_never_see_a_raw_regex():
    raw = []
    for stage in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"]:
        for item in stage["items"]:
            for rule in item.get("repo_checks", {}).get("rules", []):
                shown = [rule[k] for k in ("matches", "has", "lacks", "if", "log", "not_log") if k in rule]
                shown += [rule[k] for k in ("with", "env") if rule["type"] == "step" and k in rule]
                patterns = [p for s in shown for p in (s.values() if isinstance(s, dict) else [s])]
                raw += [(item["id"], rule["name"], p) for p in patterns if _shown(rule, p).startswith("/")]
    assert not raw, "add `wants:` in plain words"


@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock"])
def test_runner_image_uses_the_practice_repo_lock(name):
    assert (ROOT / "docker/runner" / name).read_bytes() == (ROOT / "fixtures/stays" / name).read_bytes(), \
        f"copy fixtures/stays/{name} to docker/runner/ and build the image again"
