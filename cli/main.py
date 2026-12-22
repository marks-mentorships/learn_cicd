"""cicd-learn: Learn CI/CD for data projects."""

import shutil
from pathlib import Path

from learn_engine import Course, Hooks, run

from verifier.repo import RepoVerifier

ROOT = Path(__file__).resolve().parent.parent


def clear_playground(course: Course, yes: bool) -> None:
    shutil.rmtree(course.root / "playground", ignore_errors=True)


app = run(
    ROOT,
    name="cicd-learn",
    verifiers={"repo": RepoVerifier},
    hooks=Hooks(reset_steps=[clear_playground]),
    reset_warning="It also deletes playground/, where cicd-lab builds the practice repos.",
    skip_note="Every exercise stands on its own, so later ones still work.",
)

if __name__ == "__main__":
    app()
