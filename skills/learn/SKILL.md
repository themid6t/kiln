---
name: learn
description: Turn a mistake or correction from a kiln run into a lasting fix (a check, test, lint rule or handbook line) so it can't recur. Use when the user types /kiln:learn or corrects the same thing twice.
disable-model-invocation: true
argument-hint: <the mistake or correction>
---

# Kiln learn

Lesson: $ARGUMENTS (if empty, use the most recent correction in this conversation).

Choose the strongest fix that works, in this order:
1. **Make it impossible**: change the code or types so the mistake can't be written.
2. **Make it fail loudly**: a test, a lint rule or a script in CI.
3. **Block it**: a hook in the project's `.claude/settings.json`.
4. **Write it down**: one line in the project's `CLAUDE.md`. Use this only when 1 to 3 don't fit.

Never add a paragraph where a check would do.

If the lesson applies to every project rather than this one, don't edit the project. Instead, draft the change to kiln itself (agent or skill file) and show it to the user.

Apply the fix, prove it works (the new check must fail on the old mistake), and tell the user in two lines what you added.
