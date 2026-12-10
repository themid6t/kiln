# kiln

A central AI software factory for Claude Code. One plugin, any project: kiln holds the agents, skills and process; each project keeps its own handbook (the `## Kiln` section of its `CLAUDE.md`).

## Install

You need [Claude Code](https://claude.com/claude-code) and git. `gh` is needed if you want kiln to open PRs, and for the board below.

In any project, inside Claude Code:

```
/plugin marketplace add themid6t/kiln
/plugin install kiln@kiln
```

### Updating

Claude Code doesn't auto-update third-party plugins, so an installed kiln stays on its version until you update it:

- **Once:** `claude plugin update kiln@kiln`, then restart Claude Code. Or open `/plugin`, go to **Installed**, select kiln and update it.
- **Automatically:** open `/plugin`, go to the **Marketplaces** tab, select `kiln` and choose **Enable auto-update**.
- **Pinned:** `/plugin marketplace add themid6t/kiln#v0.4.0` keeps you on that release. To move, re-add with a newer tag, or without one to track the latest.

`claude plugin list` shows the version you have.

## Quick start

```
/kiln:init                                   # once per project: writes the handbook
/kiln:run add rate limiting to the login endpoint
/kiln:learn the builder forgot to run migrations   # turn a mistake into a check
```

`/kiln:init` adds a section like this to the project's `CLAUDE.md`, which every agent reads first:

```
## Kiln
- build: npm run build
- lint: npm run lint
- test: npm test
- run: npm run dev, then open http://localhost:3000
- protected: migrations/, .github/
- credentials: ANTHROPIC_API_KEY   # names only, never values
- live-check: none
- autonomy: plan-approval          # or: high (no stop after planning)
- pr: no                           # or: yes (push and open a PR at the end)
```

Small changes take the fast lane (builder, then verifier). Bigger ones are planned first and wait for your approval unless `autonomy: high`. Kiln never merges, force-pushes or deploys.

## The line

```
fast lane:  builder ─► verifier ─► record ─► hand over

full lane:  scout ─► planner ─► you approve ─► builder ×N ─► comment-trimmer ─┬─► verifier ─┬─► record ─► hand over
                                    (independent tasks in parallel)            └─► reviewer ─┘
                                                                    fix: one builder, max 2 rounds
```

The main session is the foreman (`skills/run`). Agents never call each other; they hand work over through files in `.kiln/<slug>/` (plan, progress), and every agent returns a short summary.

| Agent | Job | Model | Edits code |
|---|---|---|---|
| `scout` | Maps files, reusable code, tests, commands | haiku | no |
| `planner` | Writes a plan of 1–6 small, checkable tasks | opus | plan file only |
| `builder` | Does one task test-first, commits it | sonnet | yes |
| `verifier` | Runs build, lint, tests and a real repro; PASS/FAIL with evidence | sonnet | no |
| `reviewer` | Reviews the whole diff: spec gaps, bugs, needless code; SHIP/FIX | opus | no |
| `comment-trimmer` | Removes comments that add nothing from the changed lines; keeps the *why* | sonnet | comments only |

| Skill | Used by | Purpose |
|---|---|---|
| `/kiln:run` | you | Runs a task through the line |
| `/kiln:init` | you | Writes a project's handbook section |
| `/kiln:learn` | you | Turns a correction into a check, test or handbook line |
| `tdd`, `root-cause`, `prove-it` | builder, verifier | Short working rules, preloaded into those agents |

## Using it well

- **Install kiln in each project** (`/plugin install kiln@kiln`) rather than imitating its agents with general-purpose ones: only installed agents get their model, their read-only tool limits and their preloaded skills.
- **Start full-lane runs in a fresh session** (`/clear`, or headless `claude -p "/kiln:run ..."`). The foreman's context is re-read every turn; in the first test build, a long chat made the foreman cost more than all the agents together.
- **Give ad-hoc helpers a model.** Research or one-off subagents you spawn outside kiln inherit the session's model; Sonnet is usually enough.
- **Keep secrets out of agent context.** Log in yourself (`! ant auth login`) or export keys in your shell; the handbook lists only the variable *names* (`credentials:`), and agents never read the values.

## Token budget

- Strong models only where judgment pays off: opus plans and reviews (short outputs), sonnet builds, haiku scouts.
- Fast lane skips scout, planner and reviewer for small changes.
- Fresh builder per task, so context never piles up; agents pass paths, not file contents.
- Review once on the whole diff, in parallel with the verifier. One builder fixes all findings per round; at most 2 rounds.
- Plans stay under 150 lines, and each builder reads only its own task.
- Skills are a few dozen lines each and only preloaded into the agents that use them.

## Board

The board lets you send kiln requests from a web page (or from GitHub issues) and have it work through them in the background. A small script, `board/kiln_board.py`, watches your repos and runs kiln for you. It needs `gh` (logged in) and `uv`.

Open **http://127.0.0.1:7878/** while it runs (this address only works on your own computer). The page shows your requests in columns: Requests, Planning, Waiting for you, Building, Ready to review, Done and Needs you. From the page you can:

- add a request or a bug,
- read the plan and press **Approve** to start building, or **Retry** if something went wrong,
- view the changes in a finished pull request.

Config, in `~/.config/kiln/board.toml`:

```toml
plugin_dir = "~/code/kiln"        # where kiln lives on disk
poll_seconds = 60                 # how often to check GitHub
max_runs = 2                      # how many requests run at once
state_dir = "~/.local/state/kiln-board"
port = 7878
# allowed_users = ["alice"]       # optional: may add labels without write access to the repo
# allowed_domains = ["pypi.org", "files.pythonhosted.org"]   # optional: sites the sandbox may reach
# run_timeout_minutes = 60        # optional: a run longer than this is stopped and sent to needs-you
# claude_args = ["--permission-mode", "bypassPermissions"]   # optional, see below

[repos]
"owner/name" = "~/code/name"      # GitHub repo = your local clone
```

```
uv run board/kiln_board.py setup    # once: creates the labels on each repo
uv run board/kiln_board.py watch    # keeps running; Ctrl-C to stop
uv run board/kiln_board.py once     # one pass, handy for testing
```

Underneath, everything is a label on a GitHub issue, so you can also work straight from GitHub:

| Label | Meaning | Who sets it |
|---|---|---|
| `kiln` | Please do this | you |
| `kiln:planning` | A plan is being written | board |
| `kiln:waiting` | Plan posted as a comment, waiting for you | board |
| `kiln:approved` | Plan approved, go build | you |
| `kiln:building` | Being built | board |
| `kiln:pr` | A pull request is open | board |
| `kiln:needs-you` | Something went wrong; the status comment says what | board |

Only people with write access to the repo (or listed in `allowed_users`) can start things: the board checks who added the `kiln` or `kiln:approved` label, and if it was someone else it removes the label and leaves a note on the issue. A `kiln` label is also ignored if the issue was edited after the label was added, and either label if the title was; re-add it to retry. Only one `watch` or `once` can run at a time.

Add `kiln:approved` after reading the plan to start the build; add `kiln` again to retry. Approval only counts once the plan is posted. Board runs always stop for your approval and always open a pull request. Kiln never merges and never force-pushes.

Each issue runs in its own fresh work copy under `state_dir/wt/`: a new repository that gets only your default branch from `origin` (as last fetched), nothing else from your clone, so your unpushed branches, config and hooks are out of reach. Nothing a run does can touch your clone's `.git`, your checkout or your branches. Both stages run with only the project's own Claude settings (your `~/.claude/settings.json` allow rules do not apply) and with Claude Code's Bash sandbox on. Bash can write only inside the work copy and a short private temp dir under `/tmp` (removed when the run ends), and your home folder is hidden from it: it can read only the work copy, that temp dir, `~/.local/bin`, `~/.local/share/uv/python` (uv's Pythons); the rest of `/tmp` is hidden too. Runs get only a short allowlist of environment variables (`PATH`, `HOME`, `LANG`, `LC_ALL`, `TERM`, `USER`, `LOGNAME`, `SHELL`, plus their private temp dir, cache and git-config settings), so your other variables and tokens never reach them. Claude signs in from `~/.claude`, so run `claude auth login` once; `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` are not passed on. When that sign-in expires the watcher stops working (runs end with no result and the issue goes to `kiln:needs-you`); `claude auth login` fixes it. The commit identity is copied into the work copy's own git config. The build stage's package caches (uv, npm) live in that temp dir and die with the run, so nothing a run downloads can be reused by a later one; the plan stage gets none. Test commands like `uv run --with pytest pytest -q` still work. The sandbox can only reach the sites in `allowed_domains` (default `pypi.org` and `files.pythonhosted.org`); every other network request from a run is blocked. Set `allowed_domains` in the config to change that list; for JS projects add `registry.npmjs.org` (`allowed_domains = ["pypi.org", "files.pythonhosted.org", "registry.npmjs.org"]`). Any site you add can receive data from a run (npm's registry accepts uploads, for example), so add only what you need. The build stage runs Bash commands inside the sandbox without asking; the `git push`, `config` and `remote` denies still apply. The sandbox is never skipped: on Linux you need `bubblewrap` and `socat` (`dnf install bubblewrap socat`, or `apt install bubblewrap socat`); without them the issue goes to `kiln:needs-you` saying so.

By default, a planning run may edit files and use `git status` and `git ls-files` (it has Read, Grep and Glob for the rest). A build run may edit files, use a fixed list of local git commands (not `push`, `config` or `remote`) and run the commands from your handbook. Before a build starts, the board resets the clone to its planning-time commit and removes everything planning left outside `.kiln/` and everything in `.kiln/<slug>/` except `request.md` and `plan.md`; if anything else is left, or `HEAD` moved, the issue goes to `kiln:needs-you`. After a build, the board fetches the branch into your clone as `refs/kiln/issue-<n>` (your own branches are never touched; the ref is removed again once the issue reaches `kiln:pr` or `kiln:needs-you`, and leftover `/tmp/kb-*` dirs older than a day are removed at start). If `kiln/issue-<n>` already exists on GitHub the issue goes to `kiln:needs-you` at once (close its PR and delete the branch to rebuild). Otherwise the board checks the diff against `origin/<default>` and pushes from your clone with git hooks switched off. Files a run writes (`stage`, `result`, `plan.md`, `record.md`) are read only if they are regular files with no symlink on the way; otherwise the issue goes to `kiln:needs-you` ("unsafe file"), and what gets posted to GitHub is a board-owned copy. It refuses to push a branch that touches `.kiln/`, `.github/`, `.claude/` or any `CLAUDE.md`; the run is sent to `kiln:needs-you` instead. If these are too tight, `claude_args` replaces them for both stages (including the sandbox and the settings limit); `bypassPermissions` is your own choice to make.

Stopping with Ctrl-C is safe: requests that were in progress move to `kiln:needs-you` the next time you start it, and you re-add `kiln` or `kiln:approved`. Issue text is treated as plain data, never as instructions, and comments are never read as commands.

## Releasing a change to kiln

Projects only pick up a new version when `version` in `.claude-plugin/plugin.json` goes up. Bump it on every release, then run `claude plugin update kiln@kiln` in a project.

Each run leaves `.kiln/<slug>/record.md` (stages, models, tokens, fix rounds), also used as the PR body.

A project can override any kiln agent by putting a file with the same name in its own `.claude/agents/`.

## Credits

Ideas (no code copied) from [superpowers](https://github.com/obra/superpowers), [pstack](https://github.com/cursor/plugins/tree/main/pstack), [gstack](https://github.com/garrytan/gstack), [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD), [spec-kit](https://github.com/github/spec-kit) and Anthropic's engineering posts.

## License

MIT. See [LICENSE](LICENSE).
