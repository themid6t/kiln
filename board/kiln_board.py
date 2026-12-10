#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""kiln board: drive kiln from GitHub issue labels via `gh` and `claude -p`."""
import argparse
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

LABELS = {
    "kiln": ("0e8a16", "Requested: kiln will plan it"),
    "kiln:planning": ("fbca04", "kiln is writing a plan"),
    "kiln:waiting": ("1d76db", "Plan posted, waiting for approval"),
    "kiln:approved": ("5319e7", "Plan approved: kiln will build it"),
    "kiln:building": ("fbca04", "kiln is building"),
    "kiln:pr": ("0e8a16", "PR opened by kiln"),
    "kiln:needs-you": ("d93f0b", "kiln is stuck and needs a human"),
}


class RunError(Exception):
    def __init__(self, args, stderr):
        super().__init__(f"{' '.join(map(str, args))}: {stderr}")
        self.args_, self.stderr = args, stderr


class Runner:
    def run(self, args, cwd=None, stdin=None):
        p = subprocess.run(args, cwd=cwd, input=stdin, capture_output=True, text=True, check=False)
        if p.returncode:
            raise RunError(args, p.stderr.strip())
        return p.stdout

    def spawn(self, args, cwd, log_path):
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        log = open(log_path, "ab")  # noqa: SIM115 (child owns it)
        return subprocess.Popen(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL)


@dataclass
class Config:
    plugin_dir: Path
    repos: dict
    poll_seconds: int
    max_runs: int
    state_dir: Path
    port: int
    claude_args: list | None


def load_config(path):
    path = Path(path).expanduser()
    try:
        raw = tomllib.loads(path.read_text())
    except OSError as e:
        raise SystemExit(f"cannot read config {path}: {e}")
    for k in ("plugin_dir", "repos"):
        if not raw.get(k):
            raise SystemExit(f"config {path}: missing required key '{k}'")
    ex = lambda v: Path(v).expanduser()
    return Config(
        plugin_dir=ex(raw["plugin_dir"]),
        repos={r: ex(c) for r, c in raw["repos"].items()},
        poll_seconds=raw.get("poll_seconds", 60),
        max_runs=raw.get("max_runs", 2),
        state_dir=ex(raw.get("state_dir", "~/.local/state/kiln-board")),
        port=raw.get("port", 7878),
        claude_args=raw.get("claude_args"),
    )


def set_state(runner, repo, issue, new):
    """One gh call: add `new`, remove the other kiln* labels the issue has."""
    have = [x["name"] for x in issue["labels"]]
    drop = [n for n in have if n in LABELS and n != new]
    args = ["gh", "issue", "edit", str(issue["number"]), "--repo", repo, "--add-label", new]
    if drop:
        args += ["--remove-label", ",".join(drop)]
    runner.run(args)
    issue["labels"] = [x for x in issue["labels"] if x["name"] not in drop]
    if new not in have:
        issue["labels"].append({"name": new})


def setup(runner, cfg):
    for repo in cfg.repos:
        for name, (color, desc) in LABELS.items():
            runner.run(["gh", "label", "create", name, "--repo", repo, "--color", color,
                        "--description", desc, "--force"])
        try:
            runner.run(["gh", "label", "create", "bug", "--repo", repo, "--color", "d73a4a"])
        except RunError as e:
            if "already exists" not in e.stderr:
                raise


def _state_path(state_dir):
    return Path(state_dir) / "state.json"


def load_state(state_dir):
    try:
        return json.loads(_state_path(state_dir).read_text())
    except (OSError, ValueError):
        return {}


def save_state(state_dir, data):
    Path(state_dir).mkdir(parents=True, exist_ok=True)
    _state_path(state_dir).write_text(json.dumps(data, indent=1))


def status(runner, state_dir, repo, n, text):
    """Create or edit the one status comment for an issue (by stored id)."""
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    key = f"{repo}#{n}"
    f = state_dir / f"status-{repo.replace('/', '-')}-{n}.md"
    f.write_text(f"<!-- kiln-status -->\n{text}\n")
    data = load_state(state_dir)
    cid = data.get(key, {}).get("comment")
    if cid:
        runner.run(["gh", "api", "-X", "PATCH", f"repos/{repo}/issues/comments/{cid}",
                    "-F", f"body=@{f}"])
        return
    out = runner.run(["gh", "api", "-X", "POST", f"repos/{repo}/issues/{n}/comments",
                      "-F", f"body=@{f}", "-q", ".id"])
    data.setdefault(key, {})["comment"] = out.strip()
    save_state(state_dir, data)


def claude_argv(cfg, prompt, handbook_text):
    if cfg.claude_args is not None:
        return ["claude", "-p", prompt, *cfg.claude_args]
    allowed = ["Bash(git:*)"]
    m = re.search(r"^## Kiln\s*$(.*?)(?=^## |\Z)", handbook_text, re.MULTILINE | re.DOTALL)
    if m:
        vals = {}
        for k, v in re.findall(r"^- (\w[\w-]*):\s*(.*)$", m.group(1), re.MULTILINE):
            vals[k] = v
        for k in ("build", "lint", "test", "run"):
            cmd = vals.get(k, "").split(",")[0].strip()
            if cmd and cmd != "none":
                allowed.append(f"Bash({cmd}:*)")
    return ["claude", "-p", prompt, "--plugin-dir", str(cfg.plugin_dir),
            "--permission-mode", "acceptEdits", "--allowedTools", *allowed]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="kiln_board", description=__doc__)
    ap.add_argument("--config", default="~/.config/kiln/board.toml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup", help="create kiln labels in each configured repo")
    sub.add_parser("watch", help="poll GitHub and serve the local web view")
    sub.add_parser("once", help="one poll cycle, wait for its runs")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    runner = Runner()
    if args.cmd == "setup":
        setup(runner, cfg)
    else:
        raise SystemExit(f"{args.cmd}: not implemented yet")


if __name__ == "__main__":
    sys.exit(main())
