# kiln

A central AI software factory for Claude Code. One plugin, any project: kiln holds the agents, skills and process; each project keeps its own handbook (the `## Kiln` section of its `CLAUDE.md`).

## Use it in a project

```
/plugin marketplace add themid6t/kiln
/plugin install kiln@kiln
/kiln:init                     # once per project: writes the handbook section
/kiln:run add rate limiting to the login endpoint
```

## The line

```
/kiln:run ─► lane? ─ fast ─────────────────────► builder ─► verifier ─► hand over
                  └─ full ─► scout ─► planner ─► you approve ─► builder ×N ─► verifier ─► reviewer ─► hand over
                                                                    ▲             │            │
                                                                    └── fix (max 2 rounds) ◄───┘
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

## Token budget

- Strong models only where judgment pays off: opus plans and reviews (short outputs), sonnet builds, haiku scouts.
- Fast lane skips scout, planner and reviewer for small changes.
- Fresh builder per task, so context never piles up; agents pass paths, not file contents.
- Review once on the whole diff, not per task. Fix loops stop after 2 rounds.
- Skills are a few dozen lines each and only preloaded into the agents that use them.

## Releasing a change to kiln

Projects only pick up a new version when `version` in `.claude-plugin/plugin.json` goes up. Bump it on every release, then run `claude plugin update kiln@kiln` in a project.

A project can override any kiln agent by putting a file with the same name in its own `.claude/agents/`.

## Credits

Ideas (no code copied) from [superpowers](https://github.com/obra/superpowers), [pstack](https://github.com/cursor/plugins/tree/main/pstack), [gstack](https://github.com/garrytan/gstack), [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD), [spec-kit](https://github.com/github/spec-kit) and Anthropic's engineering posts.
