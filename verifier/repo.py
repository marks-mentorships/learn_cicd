"""RepoVerifier: put the learner's file into a fresh copy of the practice repo and check what happens.

The practice repo is `fixtures/stays/`. An item says where the learner's file goes and what to check:

    verifier: repo
    repo_checks:
      target: .github/workflows/ci.yml     # path of the learner's file inside the repo
      variants: [messy_python]             # optional: folders in fixtures/variants/ copied over the repo first
      rules: [...]

Every rule may set `message:` (shown on failure), `wants:` (plain words shown in place of a regex) and `variant:` (run on a fresh repo with that folder on top).
Rules without `variant:` share one repo, so a later rule can look at what an earlier command left behind.

Rule types:
  data        Read a YAML, TOML or INI file (`file`, default the target) at `path` (list of keys; a map such as
              {id: ruff-check} picks the first matching list entry that holds the rest of the path) and apply one of equals, contains, matches, one_of, exists, absent.
  step        In `job`, find a step by `uses` (action name) or `run` (regex) and check `with`, `env`, `if` (regexes)
              and `after` (regex of a run command, or an action name, that must come earlier).
  text        The learner's file must match `has` and must not match `lacks` (regexes, comments removed).
  actionlint  actionlint reports nothing for the target.
  command     Run `cmd` in the repo; `exit` is 0 (default), "nonzero" or a number; `output` is a regex.
  triggers    Would GitHub start the workflow for `event`, `branch`, `tag`, `files`? `expect` is true or false.
  workflow    Run the workflow offline (verifier/workflow.py): `event`, `ref`, `expect: {job: result}`,
              `log: {job: regex}`, `not_log`, `uploads: {job: [names]}`, `secrets`.
  query       Run `sql` on the DuckDB file `db`; the rows must equal `expected`.
  answers     The learner's YAML file must equal `expected`. `versions` compares with `<tool> --version`.
  act_script  Same as command, for a script that calls act.
  act         Run the workflow in Docker with act; `expect` is success or failure; `job`, `event`, `log`, `secrets`.
"""

import configparser
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import yaml
from learn_engine import BaseVerifier, TestResult, VerifyResult, find_item_spec

from .workflow import Unsupported, load_workflow, run_workflow, triggers

ROOT = Path(os.environ.get("COURSE_ROOT", Path(__file__).parent.parent))
FIXTURES = ROOT / "fixtures"
TIMEOUT = 300  # seconds
# what a tool leaves behind when somebody runs it inside fixtures/
LEFTOVERS = shutil.ignore_patterns(".venv", "target", "logs", "*.duckdb*", "__pycache__", ".*_cache", ".user.yml")
RUNNER_IMAGE = "cicd-runner:1"
IDENTITY = {
    "GIT_AUTHOR_NAME": "An", "GIT_AUTHOR_EMAIL": "an@example.com",
    "GIT_COMMITTER_NAME": "An", "GIT_COMMITTER_EMAIL": "an@example.com",
    "GIT_AUTHOR_DATE": "2026-01-05T10:00:00+0000", "GIT_COMMITTER_DATE": "2026-01-05T10:00:00+0000",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true",
    # a commit starts maintenance in the background, and its lock file can vanish while the repo is being copied
    "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false",
}


def tool_env() -> dict:
    """The course's own tools first on PATH, the learner's git settings hidden, nothing interactive."""
    env = {**os.environ, **IDENTITY, "NO_COLOR": "1", "LC_ALL": "C.UTF-8", "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
           "PATH": os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]),
           "PRE_COMMIT_HOME": str(ROOT / "playground" / ".cache" / "pre-commit"),
           "UV_PROJECT_ENVIRONMENT": str(ROOT / "playground" / ".cache" / "stays-venv")}
    for name in ("VIRTUAL_ENV", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GITHUB_ACTIONS", "CI", "DBT_TARGET"):
        env.pop(name, None)
    return env


def build_repo(item: dict, dest: Path, variant: str | None = None) -> Path:
    """Practice repo + the item's variants + the learner's file + one more variant, committed on `main`."""
    checks = item["repo_checks"]
    shutil.copytree(FIXTURES / "stays", dest, ignore=LEFTOVERS)
    for name in checks.get("variants", []):
        shutil.copytree(FIXTURES / "variants" / name, dest, dirs_exist_ok=True)
    target = dest / checks["target"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / item["exercise"], target)
    if variant:
        shutil.copytree(FIXTURES / "variants" / variant, dest, dirs_exist_ok=True)
    env = tool_env()
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "Start the stays repo"]):
        subprocess.run(["git", *args], cwd=dest, env=env, check=True, capture_output=True)
    return dest


def read_data(path: Path):
    if path.suffix == ".toml":
        return tomllib.loads(path.read_text())
    if path.name == ".sqlfluff":
        ini = configparser.ConfigParser()
        ini.read_string(path.read_text())
        return {s: dict(ini[s]) for s in ini.sections()}
    if ".github/workflows" in path.as_posix():
        return load_workflow(path)
    return yaml.safe_load(path.read_text())


def _shown(rule: dict, pattern: str) -> str:
    """A regex as a learner can read it: the plain text it stands for, or the rule's `wants:`."""
    text = pattern.removeprefix("^").removesuffix("$")
    if not re.search(r"\\\w|[][(){}*+?|]", re.sub(r"\\\W", "", text)):
        return f"`{re.sub(r'\\(.)', r'\1', text)}`"
    return rule.get("wants", f"/{pattern}/")


def _tail(text: str, lines: int = 12) -> str:
    text = re.sub(r"\x1b\[[0-9;]*m", "", text).strip()
    return "\n".join(text.splitlines()[-lines:])


class Context:
    def __init__(self, item: dict, tmp: Path):
        self.item, self.tmp, self.count = item, tmp, 0
        self.target = item["repo_checks"]["target"]
        self._shared: Path | None = None

    def repo(self, variant: str | None = None, fresh: bool = False) -> Path:
        if variant or fresh or not self._shared:
            self.count += 1
            repo = build_repo(self.item, self.tmp / f"repo{self.count}", variant)
            if variant or fresh:
                return repo
            self._shared = repo
        return self._shared


def _check_data(ctx, rule):
    file = rule.get("file", ctx.target)
    values = [read_data(ctx.repo() / file)]
    for key in rule["path"]:
        if isinstance(key, dict):  # {type: deletion} picks every list entry that has these values
            values = [v for value in values for v in value or [] if isinstance(v, dict) and key.items() <= v.items()]
        else:
            values = [v[key] for v in values if (isinstance(v, dict) and key in v)
                      or (isinstance(v, list) and isinstance(key, int) and key < len(v))]
    value = next((v for v in values if v is not None), None)
    where = ".".join("/".join(map(str, k.values())) if isinstance(k, dict) else str(k) for k in rule["path"])
    if "equals" in rule:
        ok, want = value == rule["equals"], f"should be {rule['equals']!r}"
    elif "contains" in rule:
        have = value if isinstance(value, (list, dict)) else [value]
        need = rule["contains"] if isinstance(rule["contains"], list) else [rule["contains"]]
        ok, want = all(n in have for n in need), f"should include {need}"
    elif "matches" in rule:
        ok, want = value is not None and re.search(rule["matches"], str(value)) is not None, f"should be {_shown(rule, rule['matches'])}"
    elif "one_of" in rule:
        ok, want = value in rule["one_of"], f"should be one of {rule['one_of']}"
    elif "absent" in rule:
        ok, want = value is None, "should not be there"
    else:
        ok, want = value is not None, "is missing"
    return ok, f"{where} in {file} {want}, found {value!r}"


def _step_label(step: dict) -> str:
    return str(step.get("uses", "")).split("@")[0] or str(step.get("run", ""))


def _check_step(ctx, rule):
    jobs = read_data(ctx.repo() / ctx.target).get("jobs") or {}
    job = jobs.get(rule["job"])
    if not job:
        return False, f"there is no job named `{rule['job']}`"
    steps = job.get("steps") or []

    def find(pattern):
        return next((i for i, s in enumerate(steps)
                     if _step_label(s) == pattern or re.search(pattern, str(s.get("run", "")))), None)

    wanted = rule.get("uses") or rule["run"]
    at = find(wanted)
    if at is None:
        return False, f"job `{rule['job']}` has no step for `{wanted}`"
    step = steps[at]
    for block in ("with", "env"):
        for key, pattern in rule.get(block, {}).items():
            value = (step.get(block) or {}).get(key)
            if value is None or not re.search(pattern, str(value).strip()):
                return False, f"step `{wanted}`: {block}.{key} should be {_shown(rule, pattern)}, found {value!r}"
    if "if" in rule and not re.search(rule["if"], str(step.get("if", ""))):
        return False, f"step `{wanted}`: `if:` should be {_shown(rule, rule['if'])}, found {step.get('if')!r}"
    if "after" in rule:
        before = find(rule["after"])
        if before is None or before > at:
            return False, f"step `{wanted}` must come after `{rule['after']}`"
    return True, ""


def _check_text(ctx, rule):
    text = "\n".join(line for line in (ctx.repo() / rule.get("file", ctx.target)).read_text().splitlines()
                     if not line.lstrip().startswith(("#", "--")))
    if "has" in rule and not re.search(rule["has"], text, re.M):
        return False, f"the file should contain {_shown(rule, rule['has'])}"
    if "lacks" in rule and re.search(rule["lacks"], text, re.M):
        return False, f"the file should not contain {_shown(rule, rule['lacks'])}"
    return True, ""


def _check_actionlint(ctx, rule):
    # the shellcheck and pyflakes helpers depend on what is installed, so they stay off
    done = subprocess.run(["actionlint", "-no-color", "-oneline", "-shellcheck=", "-pyflakes=", ctx.target],
                          cwd=ctx.repo(), env=tool_env(), capture_output=True, text=True, timeout=TIMEOUT)
    return done.returncode == 0, _tail(done.stdout + done.stderr)


def _check_command(ctx, rule):
    repo = ctx.repo(rule.get("variant"))
    done = subprocess.run(["bash", "-c", rule["cmd"]], cwd=repo, env={**tool_env(), **rule.get("env", {})}, text=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT)
    want = rule.get("exit", 0)
    ok = done.returncode != 0 if want == "nonzero" else done.returncode == want
    if not ok:
        expected = "an error" if want == "nonzero" else want
        return False, f"`{rule['cmd']}` ended with exit code {done.returncode}, expected {expected}\n{_tail(done.stdout)}"
    if "output" in rule and not re.search(rule["output"], done.stdout, re.M):
        return False, f"`{rule['cmd']}` ran, but its output is not what this check looks for:\n{_tail(done.stdout)}"
    return True, ""


def _check_triggers(ctx, rule):
    got = triggers(read_data(ctx.repo() / ctx.target), rule["event"], rule.get("branch", ""), rule.get("tag", ""),
                   rule.get("files", []))
    case = ", ".join(f"{k} {rule[k]}" for k in ("event", "branch", "tag", "files") if k in rule)
    return got == rule["expect"], f"for {case} the workflow {'starts' if got else 'does not start'}"


def _check_workflow(ctx, rule):
    repo = ctx.repo(rule.get("variant"), fresh=True)
    env = tool_env()
    if "fake_bin" in rule:  # stand-ins for tools that need GitHub, such as gh
        env["PATH"] = f"{FIXTURES / rule['fake_bin']}{os.pathsep}{env['PATH']}"
        env["COURSE_FIXTURES"] = str(FIXTURES)
    runs = run_workflow(load_workflow(repo / ctx.target), repo, event=rule.get("event", "push"),
                        ref=rule.get("ref"), secrets=rule.get("secrets"), env=env)
    for job, want in rule.get("expect", {}).items():
        if job not in runs:
            return False, f"there is no job named `{job}`"
        if runs[job].result != want:
            detail = f" at step `{runs[job].failed_step}`\n{_tail(runs[job].log)}" if runs[job].failed_step else ""
            return False, f"job `{job}` ended as {runs[job].result}, expected {want}{detail}"
    for key, wanted in (("log", True), ("not_log", False)):
        for job, pattern in rule.get(key, {}).items():
            log = re.sub(r"\x1b\[[0-9;]*m", "", runs[job].log) if job in runs else ""
            if (re.search(pattern, log, re.M) is not None) != wanted:
                return False, f"the log of `{job}` should {'' if wanted else 'not '}contain {_shown(rule, pattern)}\n{_tail(log)}"
    for job, names in rule.get("uploads", {}).items():
        got = runs[job].uploads if job in runs else []
        if sorted(got) != sorted(names):
            return False, f"job `{job}` uploaded {got}, expected {names}"
    return True, ""


def _check_query(ctx, rule):
    import duckdb

    path = ctx.repo() / rule["db"]
    if not path.exists():
        return False, f"{rule['db']} does not exist"
    with duckdb.connect(str(path), read_only=True) as con:
        try:
            rows = [[str(v) for v in row] for row in con.execute(rule["sql"]).fetchall()]
        except duckdb.Error as e:
            return False, str(e)
    want = [[str(v) for v in row] for row in rule["expected"]]
    return rows == want, f"expected {want}, found {rows}"


def _check_answers(ctx, rule):
    given = read_data(ctx.repo() / ctx.target) or {}
    for tool in rule.get("versions", []):
        if not given.get(tool):
            return False, f"run `{tool} --version` and write the number next to `{tool}`"
        try:
            out = subprocess.run([tool, "--version"], env=tool_env(), capture_output=True, text=True, timeout=60).stdout
        except OSError:
            return False, f"`{tool}` is not installed"
        real = re.search(r"\d+\.\d+(\.\d+)?", out)
        if not real or str(given.get(tool, "")) != real.group():
            return False, f"{tool}: `{tool} --version` does not say {given[tool]!r}"
    for key, want in rule.get("expected", {}).items():
        found = given.get(key)
        if isinstance(want, list) and isinstance(found, list) and found != want and sorted(map(str, found)) == sorted(want):
            return False, f"`{key}` has the right names, but not in the order the task asks for"
        if found != want:
            return False, f"the answer for `{key}` is not right yet (found {found!r})"
    return True, ""


def _act_problem() -> str:
    if not shutil.which("act") or not shutil.which("docker"):
        return "act and Docker are needed here. See the lesson for the install commands, or press s to skip."
    if subprocess.run(["docker", "image", "inspect", RUNNER_IMAGE], capture_output=True).returncode:
        return f"Start Docker, then build the image: docker build -t {RUNNER_IMAGE} docker/runner"
    return ""


def _check_act_script(ctx, rule):
    problem = _act_problem()
    return (False, problem) if problem else _check_command(ctx, rule)


def _check_act(ctx, rule):
    problem = _act_problem()
    if problem:
        return False, problem
    # .actrc in the practice repo picks the image, turns the network off and swaps setup-uv for a local copy
    cmd = ["act", rule.get("event", "push"), "-W", ctx.target, "--trust-project-actrc"]
    if "job" in rule:
        cmd += ["-j", rule["job"]]
    env = tool_env()
    for name, value in rule.get("secrets", {}).items():
        cmd += ["-s", name]
        env[name] = value
    done = subprocess.run(cmd, cwd=ctx.repo(rule.get("variant"), fresh=True), env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=TIMEOUT)
    if (done.returncode == 0) != (rule.get("expect", "success") == "success"):
        return False, f"act ended with exit code {done.returncode}\n{_tail(done.stdout)}"
    for key, wanted in (("log", True), ("not_log", False)):
        if key in rule and (re.search(rule[key], done.stdout, re.M) is not None) != wanted:
            return False, f"the act log should {'' if wanted else 'not '}contain {_shown(rule, rule[key])}\n{_tail(done.stdout)}"
    return True, ""


RULES = {name[7:]: fn for name, fn in list(globals().items()) if name.startswith("_check_")}


class RepoVerifier(BaseVerifier):
    def verify(self, exercise_path: str) -> VerifyResult:
        result = VerifyResult(exercise_path=exercise_path, syntax_ok=True)
        item = find_item_spec(ROOT, exercise_path)
        with tempfile.TemporaryDirectory() as tmp:
            ctx = Context(item, Path(tmp).resolve())
            for rule in item["repo_checks"]["rules"]:
                try:
                    ok, detail = RULES[rule["type"]](ctx, rule)
                except (yaml.YAMLError, tomllib.TOMLDecodeError, configparser.Error) as e:
                    ok, detail = False, f"the file cannot be read: {e}"
                    result.tests.append(TestResult("file can be read", ok, detail))
                    return result
                except Unsupported as e:
                    ok, detail = False, f"this exercise cannot check that: {e}"
                except subprocess.TimeoutExpired:
                    ok, detail = False, f"took longer than {TIMEOUT} seconds"
                except (AttributeError, TypeError, KeyError) as e:
                    ok, detail = False, f"the file does not have the expected shape ({type(e).__name__}: {e})"
                message = "" if ok else f"{rule.get('message', '')} {detail}".strip()
                result.tests.append(TestResult(rule.get("name", rule["type"]), ok, message))
        return result
