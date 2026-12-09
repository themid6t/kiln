---
name: root-cause
description: Debugging discipline for kiln's builder. Reproduce, trace to the first point where things went wrong, fix there, and check every other caller. Use when a test or check fails unexpectedly.
---

# Fix the root cause

1. Reproduce the failure with one command. Read the whole error.
2. Trace back to the first place the state went wrong. The line that crashed is often not it.
3. Fix it there. Before editing a shared function, search for all its callers; one fix in the shared place beats a guard in each caller.
4. Two fixes that share one assumption have both failed? Stop patching. Write the assumption down and test it directly.
5. Re-run the reproduction and the related tests.
