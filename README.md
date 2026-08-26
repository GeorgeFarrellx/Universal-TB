# Universal TB

Working repo for the **universal trial balance** — one TB that pastes correctly into all four
IRIS Elements entity types (Sole Trader, Partnership, LLP, Limited Company) instead of four
separate templates.

**Review tool:** https://georgefarrellx.github.io/Universal-TB/

## Layout

| Path | What it is |
|---|---|
| `PROJECT.md` | Shared project context and instructions for both agents. |
| `AGENTS.md` | Thin Codex-specific entry point; points to `PROJECT.md`. |
| `CLAUDE.md` | Thin Claude-specific entry point; points to `PROJECT.md`. |
| `index.html` | The review tool. **Generated — never hand-edit.** Served by GitHub Pages from `main` / root. |
| `tools/build_universal_tb_review.py` | Generates `index.html` from the reconciliation CSV. |
| `tools/build_universal_tb_reconciliation.py` | Generates the reconciliation CSV from the four IRIS heading lists. |
| `Iris TBs/Iris Example TBs.csv` | Source: the four entity heading lists (706 headings). |
| `Iris TBs/Universal TB Reconciliation.csv` | The 271-row reconciliation. |
| `Iris TBs/universal-tb-progress.json` | Live decision progress, written by the tool's GitHub sync. |
| `Iris TBs/universal-tb-progress-backup-2026-07-26.json` | Reference backup (70/74). Do not restore without asking. |
| `ledger/CURRENT_STATE.md` | Imported handoff state, approved cross-landings, and mapping backlog. |
| `ledger/INDEX.md` | Shared Claude/Codex Phase 1 batch status. |
| `ledger/README.md` | Two-agent proposal, review, approval, and PR protocol. |

## Rebuild

```
python tools/build_universal_tb_reconciliation.py   # only after editing Iris Example TBs.csv
python tools/build_universal_tb_review.py           # writes index.html
```

Both generators reproduce their output byte for byte, so a rebuild with no source change must
leave `git status` clean. If it doesn't, something drifted — see `PROJECT.md`.

Validate the collaboration ledger and saved progress metadata with:

```
python tools/validate_ledger.py
```

See [PROJECT.md](PROJECT.md) for the design, stable-numbering scheme, and shared working rules.
