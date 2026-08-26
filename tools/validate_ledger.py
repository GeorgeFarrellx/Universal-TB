#!/usr/bin/env python3
"""Validate the two-agent ledger and its saved Phase 1 progress metadata."""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RECONCILIATION = ROOT / "Iris TBs" / "Universal TB Reconciliation.csv"
PROGRESS = ROOT / "Iris TBs" / "universal-tb-progress.json"
INDEX = ROOT / "ledger" / "INDEX.md"
PROJECT = ROOT / "PROJECT.md"

STATUS_PATTERN = re.compile(
    r"(?:OPEN|PROPOSED by (?:claude|codex)|DISPUTED by (?:claude|codex)|"
    r"CONTESTED|TESTED by codex|AWAITING APPROVAL|"
    r"CHANGES REQUESTED by George|APPROVED|APPLIED)"
)
BATCH_LINE_PATTERN = re.compile(r"^\|\s*(\d{2})\s*\|")


def validate_instruction_entrypoints(errors: list[str]) -> None:
    shared_markers = (
        "## Settled design",
        "## The reconciliation",
        "## Hard rules and gotchas",
        "## Roadmap",
    )
    try:
        project_text = PROJECT.read_text(encoding="utf-8")
    except OSError as exc:
        fail(errors, f"cannot read shared PROJECT.md: {exc}")
        project_text = ""

    for marker in shared_markers:
        if marker not in project_text:
            fail(errors, f"PROJECT.md is missing shared section {marker!r}")

    for filename in ("AGENTS.md", "CLAUDE.md"):
        path = ROOT / filename
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            fail(errors, f"cannot read {filename}: {exc}")
            continue
        if "[`PROJECT.md`](PROJECT.md)" not in text:
            fail(errors, f"{filename} must point to the shared PROJECT.md")
        duplicated = [marker for marker in shared_markers if marker in text]
        if duplicated:
            fail(
                errors,
                f"{filename} duplicates shared sections {duplicated!r}; move them to PROJECT.md",
            )


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def load_decision_rows(errors: list[str]) -> tuple[list[int], dict[int, int]]:
    rows: list[int] = []
    spellings: dict[int, int] = {}
    try:
        with RECONCILIATION.open(encoding="utf-8-sig", newline="") as handle:
            for item in csv.DictReader(handle):
                if item["Decision Needed"].strip().upper() != "YES":
                    continue
                row = int(item["Row"])
                rows.append(row)
                spellings[row] = int(item["Spellings"])
    except (OSError, KeyError, ValueError) as exc:
        fail(errors, f"cannot read reconciliation decision rows: {exc}")
    return rows, spellings


def parse_index(errors: list[str]) -> dict[str, tuple[str, list[int]]]:
    batches: dict[str, tuple[str, list[int]]] = {}
    try:
        lines = INDEX.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail(errors, f"cannot read ledger index: {exc}")
        return batches

    for line in lines:
        match = BATCH_LINE_PATTERN.match(line)
        if not match:
            continue
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) != 5:
            fail(errors, f"malformed batch table row: {line}")
            continue
        number = match.group(1)
        status = parts[1].strip("`")
        if not STATUS_PATTERN.fullmatch(status):
            fail(errors, f"batch {number} has invalid status {status!r}")
        try:
            row_numbers = [int(value.strip()) for value in parts[2].split(",")]
        except ValueError:
            fail(errors, f"batch {number} has invalid row list {parts[2]!r}")
            continue
        if number in batches:
            fail(errors, f"batch {number} appears more than once in INDEX.md")
        batches[number] = (status, row_numbers)
    return batches


def validate_batch_coverage(
    errors: list[str], expected_rows: list[int], batches: dict[str, tuple[str, list[int]]]
) -> None:
    expected_batches = [f"{number:02d}" for number in range(1, 11)]
    if sorted(batches) != expected_batches:
        fail(
            errors,
            f"INDEX.md batches are {sorted(batches)!r}; expected {expected_batches!r}",
        )

    actual_rows = [row for number in sorted(batches) for row in batches[number][1]]
    if actual_rows != expected_rows:
        missing = sorted(set(expected_rows) - set(actual_rows))
        extra = sorted(set(actual_rows) - set(expected_rows))
        duplicates = sorted({row for row in actual_rows if actual_rows.count(row) > 1})
        fail(
            errors,
            "batch coverage/order differs from reconciliation "
            f"(missing={missing}, extra={extra}, duplicates={duplicates})",
        )

    for number in expected_batches:
        if number not in batches:
            continue
        expected_size = 2 if number == "10" else 8
        actual_size = len(batches[number][1])
        if actual_size != expected_size:
            fail(errors, f"batch {number} has {actual_size} rows; expected {expected_size}")


def validate_batch_files(
    errors: list[str], batches: dict[str, tuple[str, list[int]]]
) -> None:
    ledger = ROOT / "ledger"
    found: set[str] = set()
    for path in sorted(ledger.glob("batch-[0-9][0-9].md")):
        number = path.stem.removeprefix("batch-")
        found.add(number)
        text = path.read_text(encoding="utf-8")
        status_match = re.search(r"^Status:\s*`([^`]+)`\s*$", text, re.MULTILINE)
        rows_match = re.search(r"^Rows:\s*([0-9, ]+)\s*$", text, re.MULTILINE)
        if not status_match or not rows_match:
            fail(errors, f"{path.name} is missing a machine-readable Status or Rows line")
            continue
        if number not in batches:
            fail(errors, f"{path.name} has no matching INDEX.md batch")
            continue
        status = status_match.group(1)
        rows = [int(value.strip()) for value in rows_match.group(1).split(",")]
        index_status, index_rows = batches[number]
        if status != index_status:
            fail(errors, f"{path.name} status {status!r} != INDEX.md {index_status!r}")
        if rows != index_rows:
            fail(errors, f"{path.name} rows {rows!r} != INDEX.md {index_rows!r}")

    for number, (status, _) in batches.items():
        if status == "OPEN" and number in found:
            fail(errors, f"batch {number} is OPEN but ledger/batch-{number}.md exists")
        if status != "OPEN" and number not in found:
            fail(errors, f"batch {number} is {status!r} but its batch file is missing")


def validate_progress(
    errors: list[str], decision_rows: list[int], spellings: dict[int, int]
) -> tuple[int, int]:
    try:
        payload = json.loads(PROGRESS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(errors, f"cannot read progress JSON: {exc}")
        return 0, 0

    if payload.get("totalGroups") != len(decision_rows):
        fail(
            errors,
            f"progress totalGroups={payload.get('totalGroups')!r}; expected {len(decision_rows)}",
        )
    state = payload.get("state")
    if not isinstance(state, dict):
        fail(errors, "progress state must be an object")
        return 0, 0

    decided = 0
    removed = 0
    for row in decision_rows:
        row_state = state.get(str(row), {})
        if not isinstance(row_state, dict):
            fail(errors, f"state[{row!r}] must be an object")
            continue
        choice = row_state.get("choice")
        dropped = row_state.get("del") is True
        note = row_state.get("note", "")
        if choice not in (None, "collapse", "keep"):
            fail(errors, f"row {row} has invalid Phase 1 choice {choice!r}")
        if not isinstance(note, str):
            fail(errors, f"row {row} note must be a string")
            note = ""
        if note.strip() and not choice and not dropped:
            fail(
                errors,
                f"row {row} has a note but no collapse/keep choice; this is not a Phase 1 decision",
            )
        if dropped and spellings[row] < 2:
            fail(errors, f"row {row} is marked near-duplicate but has {spellings[row]} spelling")
        if choice or dropped:
            decided += 1
        if dropped:
            removed += spellings[row]
        elif choice == "collapse":
            removed += spellings[row] - 1

    if payload.get("decidedGroups") != decided:
        fail(
            errors,
            f"progress decidedGroups={payload.get('decidedGroups')!r}; computed {decided}",
        )
    return decided, removed


def validate_index_progress(errors: list[str], decided: int, removed: int) -> None:
    try:
        text = INDEX.read_text(encoding="utf-8")
    except OSError as exc:
        fail(errors, f"cannot read INDEX.md progress counters: {exc}")
        return

    decided_match = re.search(
        r"Applied Phase 1 decisions:\s*\*\*(\d+)\s*/\s*(\d+)\*\*", text
    )
    removed_match = re.search(
        r"Net physical rows removed by applied Phase 1 decisions:\s*\*\*(\d+)\*\*",
        text,
    )
    if not decided_match:
        fail(errors, "INDEX.md is missing the applied Phase 1 decision counter")
    else:
        shown_decided, shown_total = map(int, decided_match.groups())
        if shown_decided != decided or shown_total != 74:
            fail(
                errors,
                f"INDEX.md decision counter is {shown_decided}/{shown_total}; expected {decided}/74",
            )
    if not removed_match:
        fail(errors, "INDEX.md is missing the applied physical-row reduction counter")
    elif int(removed_match.group(1)) != removed:
        fail(
            errors,
            f"INDEX.md row reduction is {removed_match.group(1)}; expected {removed}",
        )


def main() -> int:
    errors: list[str] = []
    validate_instruction_entrypoints(errors)
    decision_rows, spellings = load_decision_rows(errors)
    batches = parse_index(errors)
    validate_batch_coverage(errors, decision_rows, batches)
    validate_batch_files(errors, batches)
    decided, removed = validate_progress(errors, decision_rows, spellings)
    validate_index_progress(errors, decided, removed)

    if errors:
        for message in errors:
            print(f"ERROR: {message}", file=sys.stderr)
        print(f"Ledger validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(
        f"Ledger valid: {len(decision_rows)} decision rows in {len(batches)} batches; "
        "progress metadata is consistent."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
