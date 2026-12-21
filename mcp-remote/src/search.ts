import type { Catalog, CatalogSkill, CatalogWorkflow } from "./types";

function tokens(text: string): string[] {
  return text
    .toLowerCase()
    .split(/[^a-z0-9]+/)
    .filter((token) => token.length > 1);
}

function scoreText(queryTokens: string[], haystack: string): number {
  const hay = haystack.toLowerCase();
  let score = 0;
  for (const token of queryTokens) {
    if (hay.includes(token)) score += token.length > 4 ? 3 : 2;
  }
  return score;
}

export function searchSkills(
  catalog: Catalog,
  query: string,
  workflow: string | undefined,
  limit: number,
): CatalogSkill[] {
  const queryTokens = tokens(query);
  const workflowKey = workflow?.trim().toLowerCase();
  const ranked = catalog.skills
    .filter((skill) => !workflowKey || skill.workflows.includes(workflowKey))
    .map((skill) => {
      let score = 0;
      const name = skill.name.toLowerCase();
      if (name === query.trim().toLowerCase()) score += 50;
      if (name.includes(query.trim().toLowerCase())) score += 20;
      score += scoreText(queryTokens, skill.name) * 4;
      score += scoreText(queryTokens, skill.description);
      score += scoreText(queryTokens, skill.fullDescription);
      score += scoreText(queryTokens, skill.workflows.join(" "));
      return { skill, score };
    })
    .filter((row) => row.score > 0 || queryTokens.length === 0)
    .sort((a, b) => b.score - a.score || a.skill.name.localeCompare(b.skill.name));
  return ranked.slice(0, limit).map((row) => row.skill);
}

export function matchWorkflows(catalog: Catalog, goal: string, limit = 3): CatalogWorkflow[] {
  const query = goal.trim().toLowerCase();
  const queryTokens = tokens(goal);
  return catalog.workflows
    .map((flow) => {
      let score = 0;
      score += scoreText(queryTokens, flow.slug) * 8;
      score += scoreText(queryTokens, flow.goal) * 6;
      score += scoreText(queryTokens, flow.notes.join(" "));
      for (const step of flow.steps) {
        score += scoreText(queryTokens, step.skills.join(" "));
      }
      if (flow.slug === query || String(flow.number) === query) score += 80;
      if (query.includes(flow.goal.toLowerCase()) || flow.goal.toLowerCase().includes(query)) score += 60;
      const goalTokens = tokens(flow.goal);
      const overlap = goalTokens.filter((token) => queryTokens.includes(token)).length;
      if (goalTokens.length > 0) score += Math.round((overlap / goalTokens.length) * 40);
      return { flow, score };
    })
    .filter((row) => row.score > 0)
    .sort((a, b) => b.score - a.score || a.flow.number - b.flow.number)
    .slice(0, limit)
    .map((row) => row.flow);
}
