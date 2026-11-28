## Working style (important)

- The task description and the docstrings in the repository are the complete specification. Do not look for extra context: do not inspect `.opencode/`, agent or plugin configuration, or git history, and do not search the web.
- Write early. Within your first few tool calls, put a complete implementation into the repository file that the task names. An imperfect implementation in the file is worth far more than a perfect one that is never written.
- Verify after writing, not before. Once the code is in place, run the existing tests if there are any, or one short check script that covers the edge cases the docstring lists. Keep any scratch scripts inside the repository directory, and keep each run under about 30 seconds.
- Do at most one round of fixes after verification. Do not run repeated stress tests or 'adversarial rounds' once the implementation passes a reasonable check. Then finish.
- Keep your reasoning between tool calls brief. Do not plan the entire solution at length before your first edit.
