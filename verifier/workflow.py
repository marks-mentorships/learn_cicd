"""Run a GitHub Actions workflow on this machine, without Docker and without GitHub.

A small stand-in for a runner. It is enough for the workflows in this course:
  - each job starts in its own empty folder; `actions/checkout` copies the repo into it
  - `run:` steps run in bash with the same flags GitHub uses
  - upload-artifact and download-artifact copy files between jobs
  - setup-uv, setup-python and cache do nothing (the tools are already here), but `uv` is hidden until setup-uv ran,
    and ruff, pytest, dbt and the like are found only through `uv run`, as on GitHub
  - `if:`, `needs:`, `strategy.matrix`, `env:`, `${{ }}`, $GITHUB_OUTPUT and $GITHUB_ENV work
Any other action or expression raises Unsupported, so a check never passes by accident.
"""

import itertools
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STEP_TIMEOUT = 180  # seconds
# not on a GitHub runner until the job installs them; the course environment has them on PATH
HIDDEN_TOOLS = ("ruff", "pytest", "sqlfluff", "dbt", "pre-commit", "actionlint")
NO_OP_ACTIONS = {"astral-sh/setup-uv", "actions/setup-python", "actions/cache"}


class Unsupported(Exception):
    """The workflow uses something this small runner does not know."""


def load_workflow(path: Path) -> dict:
    """Parse a workflow. YAML 1.1 reads the key `on` as True, so put it back; make `on` a map."""
    data = yaml.safe_load(path.read_text()) or {}
    if not isinstance(data, dict):
        raise Unsupported("the file is not a YAML map")
    if True in data:
        data["on"] = data.pop(True)
    on = data.get("on")
    if isinstance(on, str):
        data["on"] = {on: None}
    elif isinstance(on, list):
        data["on"] = {name: None for name in on}
    return data


# --- triggers ---------------------------------------------------------------

def _glob(pattern: str) -> re.Pattern:
    """GitHub filter pattern: `*` stops at a slash, `**` does not. `?`, `+` and `[0-9]` work as in a regex."""
    out = ""
    for part in re.split(r"(\*\*/|\*\*|\*|\?|\+|\[[^]]+\])", pattern):
        same = part in ("?", "+") or part.startswith("[")  # these mean what they mean in a regex
        out += part if same else {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}.get(part, re.escape(part))
    return re.compile(out + r"\Z")


def _matches(value: str, patterns: list[str]) -> bool:
    ok = False
    for p in patterns:  # order matters: a later `!pattern` takes a match away
        if p.startswith("!"):
            ok = ok and not _glob(p[1:]).match(value)
        else:
            ok = ok or bool(_glob(p).match(value))
    return ok


def _as_list(value) -> list:
    return [] if value is None else value if isinstance(value, list) else [value]


def triggers(workflow: dict, event: str, branch: str = "", tag: str = "", files: list[str] = ()) -> bool:
    """Would GitHub start this workflow for the event? `branch` is the base branch of a pull request."""
    on = workflow.get("on") or {}
    if event not in on:
        return False
    f = on[event] or {}
    if tag:
        if "tags" in f:
            return _matches(tag, _as_list(f["tags"]))
        return "branches" not in f and "branches-ignore" not in f
    if "branches" in f and not _matches(branch, _as_list(f["branches"])):
        return False
    if "branches-ignore" in f and _matches(branch, _as_list(f["branches-ignore"])):
        return False
    if event == "push" and "tags" in f and "branches" not in f and "branches-ignore" not in f:
        return False
    if "paths" in f and not any(_matches(x, _as_list(f["paths"])) for x in files):
        return False
    if "paths-ignore" in f and all(_matches(x, _as_list(f["paths-ignore"])) for x in files):
        return False
    return True


# --- expressions ------------------------------------------------------------

_TOKEN = re.compile(r"\s*(?:(?P<str>'(?:[^']|'')*')|(?P<num>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_][\w.*-]*)|"
                    r"(?P<op>==|!=|&&|\|\||[!(),]))")


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def evaluate(expr: str, ctx: dict, status: str = "success"):
    """Evaluate `==`, `!=`, `&&`, `||`, `!`, names such as github.ref, and a few functions."""
    tokens, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOKEN.match(expr, pos)
        if not m:
            raise Unsupported(f"cannot read the expression `{expr}`")
        tokens.append((m.lastgroup, m.group(m.lastgroup)))
        pos = m.end()

    def peek():
        return tokens[0][1] if tokens else None

    def take(expected=None):
        if not tokens or (expected and tokens[0][1] != expected):
            raise Unsupported(f"cannot read the expression `{expr}`")
        return tokens.pop(0)

    def either():
        left = both()
        while peek() == "||":
            take()
            right = both()
            left = left or right
        return left

    def both():
        left = compare()
        while peek() == "&&":
            take()
            right = compare()
            left = left and right
        return left

    def compare():
        left = unary()
        if peek() in ("==", "!="):
            op = take()[1]
            same = _text(left).lower() == _text(unary()).lower()  # GitHub ignores case
            return same if op == "==" else not same
        return left

    def unary():
        if peek() == "!":
            take()
            return not unary()
        if peek() == "(":
            take()
            value = either()
            take(")")
            return value
        kind, value = take()
        if kind == "str":
            return value[1:-1].replace("''", "'")
        if kind == "num":
            return float(value) if "." in value else int(value)
        if kind != "name":
            raise Unsupported(f"cannot read the expression `{expr}`")
        if peek() == "(":
            return call(value)
        if value in ("true", "false", "null"):
            return {"true": True, "false": False, "null": None}[value]
        node = ctx
        for i, key in enumerate(value.split(".")):
            if i == 0 and key not in ctx:
                raise Unsupported(f"unknown name `{value}`")
            if key == "*":  # needs.*.result
                node = list(node.values()) if isinstance(node, dict) else node
            elif isinstance(node, list):
                node = [n.get(key) for n in node if isinstance(n, dict)]
            else:
                node = node.get(key) if isinstance(node, dict) else None
        return node

    def call(name):
        take("(")
        args = []
        while peek() != ")":
            args.append(either())
            if peek() == ",":
                take()
        take(")")
        functions = {
            "always": lambda: True,
            "success": lambda: status == "success",
            "failure": lambda: status == "failure",
            "cancelled": lambda: False,
            "startsWith": lambda a, b: _text(a).lower().startswith(_text(b).lower()),
            "endsWith": lambda a, b: _text(a).lower().endswith(_text(b).lower()),
            "contains": lambda a, b: b in a if isinstance(a, list) else _text(b).lower() in _text(a).lower(),
            "hashFiles": lambda *a: "0" * 64,
        }
        if name not in functions:
            raise Unsupported(f"unknown function `{name}()`")
        return functions[name](*args)

    result = either()
    if tokens:
        raise Unsupported(f"cannot read the expression `{expr}`")
    return result


def expand(text, ctx: dict) -> str:
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: _text(evaluate(m.group(1), ctx)), _text(text), flags=re.S)


def condition(expr, ctx: dict, status: str) -> bool:
    """An `if:` without a status function gets an invisible `success() &&` in front, as on GitHub."""
    if expr is None:
        return status == "success"
    if isinstance(expr, bool):
        return expr and status == "success"
    expr = str(expr).strip()
    if expr.startswith("${{") and expr.endswith("}}"):
        expr = expr[3:-2]
    value = bool(evaluate(expr, ctx, status))
    if not re.search(r"\b(always|failure|success|cancelled)\s*\(", expr):
        value = value and status == "success"
    return value


# --- running ----------------------------------------------------------------

@dataclass
class JobRun:
    result: str = "success"  # success | failure | skipped
    log: str = ""
    failed_step: str = ""
    outputs: dict = field(default_factory=dict)
    uploads: list[str] = field(default_factory=list)
    has_uv: bool = False


def _combinations(job: dict) -> list[dict]:
    matrix = (job.get("strategy") or {}).get("matrix")
    if not matrix:
        return [{}]
    axes = {k: v for k, v in matrix.items() if k not in ("include", "exclude")}
    if "include" in matrix or "exclude" in matrix or not all(isinstance(v, list) for v in axes.values()):
        raise Unsupported("matrix include, exclude and expressions are not supported here")
    return [dict(zip(axes, values)) for values in itertools.product(*axes.values())]


def _order(jobs: dict) -> list[str]:
    done: list[str] = []
    while len(done) < len(jobs):
        ready = [j for j in jobs if j not in done and all(n in done for n in _as_list(jobs[j].get("needs")))]
        if not ready:
            raise Unsupported("`needs` names a job that does not exist, or goes in a circle")
        done += ready
    return done


def _read_pairs(path: Path) -> dict:
    return dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)


def run_workflow(workflow: dict, repo: Path, *, event: str = "push", ref: str | None = None,
                 secrets: dict | None = None, env: dict | None = None) -> dict[str, JobRun]:
    """Run every job in `needs` order. Returns one JobRun per job id."""
    # on GitHub a pull request runs on its test merge, never on refs/heads/main
    ref = ref or ("refs/pull/7/merge" if event == "pull_request" else "refs/heads/main")
    runs: dict[str, JobRun] = {}
    jobs = workflow.get("jobs") or {}
    github = {"event_name": event, "ref": ref, "ref_name": ref.split("/", 2)[-1], "sha": "a" * 40,
              "ref_type": "tag" if ref.startswith("refs/tags/") else "branch",
              "repository": "example/stays", "actor": "linh", "workflow": workflow.get("name", ""),
              "run_id": "1", "token": "offline-token", "base_ref": "main" if event == "pull_request" else "",
              "head_ref": "feature" if event == "pull_request" else "",
              "event": {"number": 7} if event == "pull_request" else {}}
    with tempfile.TemporaryDirectory() as tmp:
        artifacts = Path(tmp) / "artifacts"
        artifacts.mkdir()
        for tool in ("uv", *HIDDEN_TOOLS):
            stub = Path(tmp) / ("no-uv" if tool == "uv" else "no-tools") / tool
            stub.parent.mkdir(exist_ok=True)
            why = "add astral-sh/setup-uv before this step" if tool == "uv" else f"write `uv run {tool}`"
            stub.write_text(f"#!/bin/sh\ncat >&2 <<'EOF'\n{tool}: command not found on the runner: {why}\nEOF\nexit 127\n")
            stub.chmod(0o755)
        for job_id in _order(jobs):
            job, needs = jobs[job_id], _as_list(jobs[job_id].get("needs"))
            ctx = {"github": github, "secrets": {"GITHUB_TOKEN": "offline-token", **(secrets or {})},
                   "vars": {}, "runner": {"os": "Linux", "temp": tmp}, "steps": {}, "matrix": {},
                   "needs": {n: {"result": runs[n].result, "outputs": runs[n].outputs} for n in needs}}
            before = "success" if all(runs[n].result == "success" for n in needs) else "failure"
            if not condition(job.get("if"), {**ctx, "env": {}}, before):
                runs[job_id] = JobRun("skipped")
                continue
            total = JobRun()
            for i, combo in enumerate(_combinations(job)):
                work = Path(tmp) / f"{job_id}-{i}"
                work.mkdir()
                one = _run_job(workflow, job, {**ctx, "matrix": combo, "steps": {}}, repo, work, artifacts, env or dict(os.environ))
                total.log += one.log
                total.outputs.update(one.outputs)
                total.uploads += one.uploads
                if one.result == "failure":
                    total.result, total.failed_step = "failure", total.failed_step or one.failed_step
            if job.get("continue-on-error") is True:
                total.result = "success"
            runs[job_id] = total
    return runs


def _run_job(workflow, job, ctx, repo, work, artifacts, base_env) -> JobRun:
    run = JobRun()
    files = {}
    for name in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_PATH", "GITHUB_STEP_SUMMARY"):
        fd, path = tempfile.mkstemp(dir=artifacts.parent)
        os.close(fd)
        files[name] = Path(path)
    job_env = {**(workflow.get("env") or {}), **(job.get("env") or {})}
    if "steps" not in job:
        raise Unsupported("a job needs `steps`")
    for step in job["steps"]:
        for name, value in _read_pairs(files["GITHUB_ENV"]).items():
            job_env[name] = value
        ctx["env"] = {k: expand(v, {**ctx, "env": {}}) for k, v in job_env.items()}
        ctx["env"].update({k: expand(v, ctx) for k, v in (step.get("env") or {}).items()})
        if not condition(step.get("if"), ctx, run.result):
            continue
        label = str(step.get("name") or step.get("run") or step.get("uses")).strip()
        try:
            code, log = _run_step(workflow, job, step, ctx, repo, work, artifacts, files, base_env, run)
        except subprocess.TimeoutExpired:
            code, log = 1, f"step took longer than {STEP_TIMEOUT} seconds\n"
        for secret in ctx["secrets"].values():
            log = log.replace(secret, "***") if secret else log
        run.log += f"##[group]{label}\n{log}"
        if step.get("id"):
            outputs = _read_pairs(files["GITHUB_OUTPUT"])
            ctx["steps"][step["id"]] = {"outputs": outputs, "outcome": "failure" if code else "success"}
        files["GITHUB_OUTPUT"].write_text("")
        if code:
            run.log += f"##[error]Process completed with exit code {code}.\n"
            if step.get("continue-on-error") is not True and run.result == "success":
                run.result, run.failed_step = "failure", label
    run.outputs = {k: expand(v, ctx) for k, v in (job.get("outputs") or {}).items()}
    return run


def _run_step(workflow, job, step, ctx, repo, work, artifacts, files, base_env, run) -> tuple[int, str]:
    if "uses" in step:
        return _run_action(step, ctx, repo, work, artifacts, run)
    defaults = {**((workflow.get("defaults") or {}).get("run") or {}), **((job.get("defaults") or {}).get("run") or {})}
    shell = step.get("shell", defaults.get("shell"))
    # GitHub: no `shell:` means `bash -e`; `shell: bash` adds `-o pipefail`
    flags = {None: ["-e"], "bash": ["--noprofile", "--norc", "-e", "-o", "pipefail"]}.get(shell)
    if flags is None:
        raise Unsupported(f"shell `{shell}` is not supported here")
    cwd = work / expand(step.get("working-directory", defaults.get("working-directory", ".")), ctx)
    if not cwd.is_dir():
        return 1, f"No such directory: {cwd.name}\n"
    script = artifacts.parent / "step.sh"
    script.write_text(expand(step["run"], ctx))
    github = {f"GITHUB_{k.upper()}": v for k, v in ctx["github"].items() if k not in ("token", "event")}
    env = {**base_env, "CI": "true", "GITHUB_ACTIONS": "true", **github, "GITHUB_WORKSPACE": str(work),
           "RUNNER_TEMP": ctx["runner"]["temp"], **{k: str(v) for k, v in files.items()}, **ctx["env"]}
    extra = files["GITHUB_PATH"].read_text().split()
    hidden = [str(artifacts.parent / d) for d in (["no-tools"] if run.has_uv else ["no-uv", "no-tools"])]
    env["PATH"] = os.pathsep.join([*extra, *hidden, env["PATH"]])
    done = subprocess.run(["bash", *flags, str(script)], cwd=cwd, env=env, text=True, timeout=STEP_TIMEOUT,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout


def _run_action(step, ctx, repo, work, artifacts, run) -> tuple[int, str]:
    name = str(step["uses"]).split("@")[0]
    options = {k: expand(v, ctx) for k, v in (step.get("with") or {}).items()}
    if name == "actions/checkout":
        shutil.copytree(repo, work, dirs_exist_ok=True, symlinks=True)
        return 0, ""
    if name in NO_OP_ACTIONS:
        run.has_uv = run.has_uv or name == "astral-sh/setup-uv"
        return 0, ""
    if name == "actions/upload-artifact":
        dest = artifacts / options.get("name", "artifact")
        found = [p for line in options.get("path", "").split() for p in sorted(work.glob(line))]
        if not found:
            missing = options.get("if-no-files-found", "warn")
            return int(missing == "error"), "No files were found with the provided path.\n"
        if dest.exists():
            return 1, f"an artifact named {dest.name} already exists\n"
        dest.mkdir()
        # like GitHub: one path keeps the files below it, several keep the path from their common parent
        base = Path(os.path.commonpath([p if p.is_dir() else p.parent for p in found]))
        for p in found:
            target = dest / p.relative_to(base)
            shutil.copytree(p, target, dirs_exist_ok=True) if p.is_dir() else (
                target.parent.mkdir(parents=True, exist_ok=True), shutil.copy2(p, target))
        run.uploads.append(dest.name)
        return 0, ""
    if name == "actions/download-artifact":
        wanted = artifacts / options.get("name", "artifact")
        if not wanted.is_dir():
            return 1, f"Unable to download artifact(s): Artifact not found for name: {wanted.name}\n"
        shutil.copytree(wanted, work / options.get("path", "."), dirs_exist_ok=True)
        return 0, ""
    raise Unsupported(f"the action `{name}` cannot run offline")
