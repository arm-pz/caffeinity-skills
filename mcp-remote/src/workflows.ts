import type { CatalogWorkflow } from "./types";

const HEADING = /^## Workflow (\d+) · ([a-z0-9-]+): (.+)$/;
const TICKED = /`([a-z0-9][a-z0-9-]*)`/g;

/** Parse workflow-router workflows.md with the same heading and table rules as mcp/src/skillsmith_mcp/workflows.py. */
export function parseWorkflows(markdown: string, origin = "https://skillsmith.tech"): CatalogWorkflow[] {
  const flows: CatalogWorkflow[] = [];
  let current: CatalogWorkflow | null = null;
  for (const line of markdown.split(/\r?\n/)) {
    const heading = HEADING.exec(line);
    if (heading) {
      current = {
        number: Number(heading[1]),
        slug: heading[2],
        goal: heading[3].trim(),
        pageUrl: `${origin}/workflows/${heading[2]}/`,
        steps: [],
        notes: [],
      };
      flows.push(current);
      continue;
    }
    if (!current || !line.trim()) continue;
    if (line.startsWith("|")) {
      const cells = line
        .trim()
        .replace(/^\|/, "")
        .replace(/\|$/, "")
        .split("|")
        .map((cell) => cell.trim());
      if (/^\d+$/.test(cells[0] ?? "") && cells.length > 1) {
        current.steps.push({
          step: Number(cells[0]),
          skills: [...(cells[1] ?? "").matchAll(TICKED)].map((match) => match[1]),
          optional: (cells[1] ?? "").includes("(optional)"),
          receives: cells[2] ?? "",
          handsOn: cells[3] ?? "",
          stopsWhen: cells[4] ?? "",
        });
      }
    } else if (!line.startsWith("#")) {
      current.notes.push(line.trim());
    }
  }
  return flows;
}

/** Find a workflow by slug or number ("launch-safely", "3", "workflow-3", "w3"). */
export function resolveWorkflow(flows: CatalogWorkflow[], key: string): CatalogWorkflow | undefined {
  let normalized = key.trim().toLowerCase().replace(/^workflow-/, "");
  if (normalized.startsWith("w") && /^\d+$/.test(normalized.slice(1))) {
    normalized = normalized.slice(1);
  }
  return flows.find((flow) => flow.slug === normalized || String(flow.number) === normalized);
}
