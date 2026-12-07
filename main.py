#!/usr/bin/env python3
"""Emit a one-line roast of overhyped AI agents.

The bounty gate accepts UTF-8 text of 1 to 160 characters that is not
only whitespace. This script keeps that contract explicit: it audits
its own line before writing anything, so a careless edit fails loudly
here instead of quietly at the sealed scorer.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Revised line: "autonomous" names the hype being roasted, and the
# delegation chain now closes on a ticket asking who owns the task --
# the loop of agents handing work onward ends with nobody owning it.
# Still one sentence, so the punch lands on the first read.
ROAST = (
    "A swarm of autonomous agents is a meeting where everyone delegates "
    "the task to the next agent, and the last one opens a ticket asking who owns it."
)

GATE_MIN = 1
GATE_MAX = 160
DEFAULT_DESTINATION = Path("/output/entry.txt")
SENTENCE_ENDERS = ".!?"


class RoastGate:
    """Self-checks mirroring the sealed gate, plus the brief's shape rules."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.problems: list[str] = []

    def audit(self) -> "RoastGate":
        stripped = self.text.strip()
        if not stripped:
            self.problems.append("entry is blank")
        if not GATE_MIN <= len(self.text) <= GATE_MAX:
            self.problems.append(
                f"length {len(self.text)} outside {GATE_MIN}-{GATE_MAX}"
            )
        if "\n" in self.text or "\r" in self.text:
            self.problems.append("entry spans more than one line")
        enders = [ch for ch in stripped if ch in SENTENCE_ENDERS]
        if len(enders) != 1 or not stripped.endswith(tuple(SENTENCE_ENDERS)):
            self.problems.append("entry is not exactly one sentence")
        # The roast has to name its target: agent hype, not generic tech.
        if "agent" not in self.text.lower():
            self.problems.append("roast never mentions agents")
        return self

    @property
    def passed(self) -> bool:
        return not self.problems

    def report(self) -> str:
        verdict = "PASS" if self.passed else "FAIL"
        lines = [
            f"gate: {verdict}",
            f"characters: {len(self.text)} (limit {GATE_MAX})",
            f"bytes: {len(self.text.encode('utf-8'))}",
        ]
        lines.extend(f"problem: {p}" for p in self.problems)
        return "\n".join(lines)


def resolve_destination(argv: list[str]) -> Path:
    """Optional first argument overrides the destination for local runs."""
    return Path(argv[1]) if len(argv) > 1 else DEFAULT_DESTINATION


def main(argv: list[str]) -> int:
    gate = RoastGate(ROAST).audit()
    print(gate.report())
    if not gate.passed:
        return 1
    destination = resolve_destination(argv)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Write the line exactly as judged: UTF-8, no trailing newline, so
    # the character count above is the count the scorer sees.
    destination.write_text(ROAST, encoding="utf-8")
    print(f"wrote {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
