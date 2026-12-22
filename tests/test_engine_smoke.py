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
from learn_engine import Course

from verifier.repo import _act_problem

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


@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock"])
def test_runner_image_uses_the_practice_repo_lock(name):
    assert (ROOT / "docker/runner" / name).read_bytes() == (ROOT / "fixtures/stays" / name).read_bytes(), \
        f"copy fixtures/stays/{name} to docker/runner/ and build the image again"
