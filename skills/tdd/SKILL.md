---
name: tdd
description: Test-first loop for kiln's builder. Write a failing test that shows the wanted behaviour, make it pass with the least code, then tidy. Use when implementing or fixing behaviour.
---

# Test first

1. Write one test for the behaviour the task asks for. Test what a user of the code can observe, not its internals.
2. Run it and watch it fail, for the reason you expect. A test that passes before the change proves nothing.
3. Write the least code that makes it pass.
4. Run the whole related test file. Tidy only what you just wrote, then run again.

No test setup in the project? Leave the smallest runnable check instead (an assert script or a one-line command) and name it in your reply.
Pure config, docs or renames need no new test; say so.
