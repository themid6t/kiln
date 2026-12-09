---
name: prove-it
description: Evidence rule for kiln's agents. Never claim done without output from running the real thing. Use before reporting any task as complete or passing.
---

# Prove it works

Before saying "done" or "passes":
- Run the actual command. Quote it, its exit code, and the relevant last lines of output.
- "It compiles", "it should work" or "the logic looks right" is not evidence.
- Verify against the real thing (the app, the CLI, the endpoint), not a stand-in, whenever behaviour changed.
- If you couldn't verify something, say exactly what and why. Never round a partial check up to a pass.
