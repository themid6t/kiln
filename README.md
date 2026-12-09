# kiln

A central AI software factory for Claude Code. One plugin, any project: kiln holds the agents, skills and process; each project keeps its own handbook (the `## Kiln` section of its `CLAUDE.md`).

## Install

You need [Claude Code](https://claude.com/claude-code) and git. `gh` is only needed if you want kiln to open PRs.

In any project, inside Claude Code:

```
/plugin marketplace add themid6t/kiln
/plugin install kiln@kiln
```

Pin a version with `/plugin marketplace add themid6t/kiln#v0.3.0`. Update later with `claude plugin update kiln@kiln`.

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
/kiln:run ─► lane? ─ fast ─► builder ──────────────────────────────► verifier ───────────► record ─► hand over
                  └─ full ─► scout ─► planner ─► you approve ─► builder ×N ─► verifier ┐
                                                  (independent tasks in parallel)        ├─► record ─► hand over
                                                                                  reviewer ┘
                                    fix: one builder with all findings, max 2 rounds ◄──┘
```

The main session is the foreman (`skills/run`). Agents never call each other; they hand work over through files in `.kiln/<slug>/` (plan, progress), and every agent returns a short summary.

| Agent | Job | Model | Edits code |
|---|---|---|---|
| `scout` | Maps files, reusable code, tests, commands | haiku | no |
| `planner` | Writes a plan of 1–6 small, checkable tasks | opus | plan file only |
| `builder` | Does one task test-first, commits it | sonnet | yes |
| `verifier` | Runs build, lint, tests and a real repro; PASS/FAIL with evidence | sonnet | no |
| `reviewer` | Reviews the whole diff: spec gaps, bugs, needless code; SHIP/FIX | opus | no |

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

## Releasing a change to kiln

Projects only pick up a new version when `version` in `.claude-plugin/plugin.json` goes up. Bump it on every release, then run `claude plugin update kiln@kiln` in a project.

Each run leaves `.kiln/<slug>/record.md` (stages, models, tokens, fix rounds), also used as the PR body.

A project can override any kiln agent by putting a file with the same name in its own `.claude/agents/`.

## Credits

Ideas (no code copied) from [superpowers](https://github.com/obra/superpowers), [pstack](https://github.com/cursor/plugins/tree/main/pstack), [gstack](https://github.com/garrytan/gstack), [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD), [spec-kit](https://github.com/github/spec-kit) and Anthropic's engineering posts.

## License

MIT. See [LICENSE](LICENSE).
