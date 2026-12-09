---
name: init
description: Set up a project for kiln by writing the Kiln section of its CLAUDE.md (commands, protected paths, autonomy) and ignoring .kiln/. Use when the user types /kiln:init or kiln runs in a project with no Kiln section.
disable-model-invocation: true
---

# Kiln init

Give kiln's agents the handbook they read before every task.

1. Detect the stack and commands from the project's files (package.json scripts, pyproject.toml, Makefile, Cargo.toml, CI workflows, README). Run each command once to confirm it works.
2. Ask the user only what you can't detect: protected paths, autonomy level, whether kiln should open PRs.
3. Add this section to `CLAUDE.md` (create the file if missing; replace an existing Kiln section rather than duplicating it):

```
## Kiln
- build: <command or "none">
- lint: <command or "none">
- test: <command>
- run: <how to see the app working: start command, URL, or CLI example>
- protected: <paths agents must not edit, or "none">
- credentials: <env var names live checks need, e.g. ANTHROPIC_API_KEY, or "none">  # names only, never values
- live-check: <one cheap command that calls the real external service, or "none">
- autonomy: plan-approval   # or: high (no stop after planning)
- pr: no                    # or: yes (push the branch and open a PR at the end)
```

4. If `CLAUDE.md` has nothing else, add a short project map above it: what the project is, the main folders and their purpose. Keep the whole file under 200 lines.
5. Add `.kiln/` to `.gitignore`.
6. Show the user the section you wrote.
