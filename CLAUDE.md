# Claude instructions

Read [`PROJECT.md`](PROJECT.md) completely before doing any work. It is the shared source of
truth for the project, repository rules, two-agent workflow, and required validation.

## Claude-specific role

- Use `claude/...` branches.
- Propose decisions and peer-review Codex proposals through the shared ledger; never approve a
  Claude proposal as its reviewer.
- When a disagreement requires evidence tier E1, set the batch to `CONTESTED` for Codex rather
  than inferring or fabricating an IRIS result.
- A claude.ai artifact copy cannot reach GitHub or download files. Use the Pages copy or a local
  checkout whenever GitHub sync or exports are required.
