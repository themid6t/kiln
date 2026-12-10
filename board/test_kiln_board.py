import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import kiln_board as kb

ROOT = Path(__file__).parent.parent


class Fake:
    """Records argv; `handler(args) -> str` supplies canned output."""

    def __init__(self, handler=None):
        self.calls, self.spawned, self.handler = [], [], handler

    def run(self, args, cwd=None, stdin=None):
        self.calls.append(list(args))
        out = self.handler(list(args)) if self.handler else ""
        return "" if out is None else out

    def spawn(self, args, cwd, log_path):
        self.spawned.append((list(args), cwd, log_path))
        self.calls.append(list(args))


def write_cfg(tmp_path, body):
    p = tmp_path / "board.toml"
    p.write_text(body)
    return p


def test_config_defaults(tmp_path):
    p = write_cfg(tmp_path, 'plugin_dir = "~/kiln"\n[repos]\n"o/r" = "~/code/r"\n')
    cfg = kb.load_config(p)
    assert cfg.plugin_dir == Path.home() / "kiln"
    assert cfg.repos == {"o/r": Path.home() / "code/r"}
    assert (cfg.poll_seconds, cfg.max_runs, cfg.port) == (60, 2, 7878)
    assert cfg.state_dir == Path.home() / ".local/state/kiln-board"
    assert cfg.claude_args is None


def test_config_required_keys(tmp_path):
    with pytest.raises(SystemExit, match="plugin_dir"):
        kb.load_config(write_cfg(tmp_path, '[repos]\n"o/r" = "x"\n'))
    with pytest.raises(SystemExit, match="repos"):
        kb.load_config(write_cfg(tmp_path, 'plugin_dir = "x"\n'))


def test_set_state_one_call_removes_only_present(tmp_path):
    f = Fake()
    issue = {"number": 7, "labels": [{"name": "kiln"}, {"name": "bug"}, {"name": "kiln:approved"}]}
    kb.set_state(f, "o/r", issue, "kiln:planning")
    assert len(f.calls) == 1
    assert f.calls[0] == ["gh", "issue", "edit", "7", "--repo", "o/r", "--add-label", "kiln:planning",
                          "--remove-label", "kiln,kiln:approved"]
    assert f.calls[0][:3] == ["gh", "issue", "edit"]
    assert f.calls[0][-1] == "kiln,kiln:approved"
    assert sorted(x["name"] for x in issue["labels"]) == ["bug", "kiln:planning"]


def test_set_state_twice_on_same_dict():
    f = Fake()
    issue = {"number": 7, "labels": [{"name": "kiln"}]}
    kb.set_state(f, "o/r", issue, "kiln:planning")
    kb.set_state(f, "o/r", issue, "kiln:building")
    assert f.calls[0][-1] == "kiln"
    assert f.calls[1][-1] == "kiln:planning"
    assert f.calls[1][f.calls[1].index("--add-label") + 1] == "kiln:building"


def test_set_state_no_remove_flag_when_nothing_to_remove():
    f = Fake()
    kb.set_state(f, "o/r", {"number": 1, "labels": []}, "kiln:waiting")
    assert "--remove-label" not in f.calls[0]


def test_setup_argv(tmp_path):
    def h(a):
        if a[:3] == ["gh", "label", "create"] and a[3] == "bug":
            raise kb.RunError(a, "label already exists")

    f = Fake(h)
    cfg = kb.Config(Path("p"), {"o/r": Path("c")}, 60, 2, tmp_path, 7878, None)
    kb.setup(f, cfg)
    names = [c[3] for c in f.calls]
    assert names == list(kb.LABELS) + ["bug"]
    c = f.calls[0]
    assert c[:3] == ["gh", "label", "create"] and "--force" in c and "--repo" in c and "--color" in c
    assert "--description" in c


def test_status_post_then_patch(tmp_path):
    def h(a):
        return "555\n" if "POST" in a else ""

    f = Fake(h)
    kb.status(f, tmp_path, "o/r", 3, "planning")
    kb.status(f, tmp_path, "o/r", 3, "building")
    assert f.calls[0][:5] == ["gh", "api", "-X", "POST", "repos/o/r/issues/3/comments"]
    assert any(x.startswith("body=@") for x in f.calls[0])
    assert f.calls[1][:5] == ["gh", "api", "-X", "PATCH", "repos/o/r/issues/comments/555"]
    assert any(x.startswith("body=@") for x in f.calls[1])
    assert json.loads((tmp_path / "state.json").read_text())["o/r#3"]["comment"] == "555"
    body = next(x for x in f.calls[1] if x.startswith("body=@"))[6:]
    assert Path(body).read_text().startswith("<!-- kiln-status -->")
    assert all("--edit-last" not in c for c in f.calls)


def test_claude_argv_for_own_handbook(tmp_path):
    cfg = kb.Config(Path("/k"), {}, 60, 2, tmp_path, 7878, None)
    argv = kb.claude_argv(cfg, "PROMPT", (ROOT / "CLAUDE.md").read_text())
    assert argv == [
        "claude", "-p", "PROMPT", "--plugin-dir", "/k", "--permission-mode", "acceptEdits",
        "--allowedTools", "Bash(git:*)",
        "Bash(uv run --with ruff ruff check board:*)",
        "Bash(uv run --with pytest pytest -q board:*)",
        "Bash(uv run board/kiln_board.py --help:*)",
    ]


def test_claude_argv_override_and_no_handbook(tmp_path):
    cfg = kb.Config(Path("/k"), {}, 60, 2, tmp_path, 7878, ["--x", "y"])
    assert kb.claude_argv(cfg, "P", "") == ["claude", "-p", "P", "--x", "y"]
    cfg.claude_args = None
    assert kb.claude_argv(cfg, "P", "")[-1] == "Bash(git:*)"
