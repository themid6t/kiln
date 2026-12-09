# kiln

Central AI software factory. Generic agents, skills and pipelines live here.
Project-specific knowledge (`CLAUDE.md`, tests, CI) stays in each project repo.

## Layout
- `agents/` — agent roles (`*.md`, Claude Code subagent format)
- `skills/` — shared skills
- `.claude-plugin/` — plugin + marketplace manifests

## Use in a project
```
/plugin marketplace add themid6t/kiln
/plugin install kiln@kiln
```
