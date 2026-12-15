"""Read the workflow definitions from workflow-router's references/workflows.md.

Each `## Workflow N · slug: goal` section has a step table (skills in backticks in
the second column) and free notes that name related skills. A workflow server
serves the skills its steps and notes name, limited to the skills that are in the
bundle, so mods and plugins mentioned in the notes are left out.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

HEADING = re.compile(r"^## Workflow (\d+) · ([a-z0-9-]+): (.+)$")
TICKED = re.compile(r"`([a-z0-9][a-z0-9-]*)`")


@dataclass
class Workflow:
    number: int
    slug: str
    goal: str
    steps: list[tuple[list[str], bool]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        return f"Workflow {self.number} · {self.slug}"

    def step_skills(self) -> list[str]:
        return [name for names, _ in self.steps for name in names]

    def skills(self, available: set[str]) -> list[str]:
        """Step skills first, in order, then skills the notes name, all limited to `available`."""
        named = self.step_skills() + [n for line in self.notes for n in TICKED.findall(line)]
        out: list[str] = []
        for name in named:
            if name in available and name not in out:
                out.append(name)
        return out


def workflows_file(skills_dir: Path) -> Path:
    return skills_dir / "workflow-router" / "references" / "workflows.md"


def load_workflows(skills_dir: Path) -> dict[str, Workflow]:
    path = workflows_file(skills_dir)
    if not path.is_file():
        return {}
    flows: dict[str, Workflow] = {}
    current: Workflow | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = HEADING.match(line)
        if heading:
            current = Workflow(int(heading.group(1)), heading.group(2), heading.group(3).strip())
            flows[current.slug] = current
            continue
        if current is None or not line.strip():
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|"):
            if cells[0].isdigit() and len(cells) > 1:
                current.steps.append((TICKED.findall(cells[1]), "(optional)" in cells[1]))
        else:
            current.notes.append(line.strip())
    return flows


def resolve(flows: dict[str, Workflow], key: str) -> Workflow:
    """Find a workflow by slug or number ("launch-safely", "3", "workflow-3")."""
    key = key.strip().lower().removeprefix("workflow-")
    if key[:1] == "w" and key[1:].isdigit():
        key = key[1:]
    if key in flows:
        return flows[key]
    for flow in flows.values():
        if key == str(flow.number):
            return flow
    known = ", ".join(f"{f.number}={f.slug}" for f in sorted(flows.values(), key=lambda f: f.number))
    raise SystemExit(f"Unknown workflow {key!r}. Known: {known}")
