#!/usr/bin/env node
/**
 * Build src/catalog.generated.json from:
 * - skillsmith.tech discovery index, llms.txt, SKILL.md and run.txt
 * - workflow-router's references/workflows.md (same heading/table rules as mcp/)
 * - local plugins/caffeinity/skills when a live fetch fails
 */
import { mkdir, readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const REPO = path.resolve(ROOT, "..");
const ORIGIN = "https://skillsmith.tech";
const OUT = path.join(ROOT, "src", "catalog.generated.json");
const WORKFLOWS_MD = path.join(
  REPO,
  "plugins",
  "workflow-router",
  "skills",
  "workflow-router",
  "references",
  "workflows.md",
);
const LOCAL_SKILLS = path.join(REPO, "plugins", "caffeinity", "skills");
const SKILL_INDEX = path.join(REPO, "plugins", "caffeinity", "overlap", "skill-index.json");

const HEADING = /^## Workflow (\d+) · ([a-z0-9-]+): (.+)$/;
const TICKED = /`([a-z0-9][a-z0-9-]*)`/g;
const BUNDLED_IN_REPO = new Set([
  "paper-trail",
  "course-builder",
  "skill-estate",
  "tune-and-ship",
  "agent-audit",
  "x-client-calendar",
  "workflow-router",
]);

const MODS = [
  {
    name: "tune-skill-mod",
    title: "Tune Skill Mod",
    pageUrl: `${ORIGIN}/tune-skill-mod/`,
    automates: "Arms when Claude edits a SKILL.md, then holds git push, PRs and releases until tune-skill has validated the change.",
    install: "/plugin install tune-skill-mod --marketplace arm-pz/caffeinity-skills",
  },
  {
    name: "skill-release-mod",
    title: "Skill Release Mod",
    pageUrl: `${ORIGIN}/skill-release-mod/`,
    automates: "Holds gh release create and npm publish in Claude Code until prompts-to-skill-release has run the skill's test cases since the last edit.",
    install: "/plugin install skill-release-mod --marketplace arm-pz/caffeinity-skills",
  },
  {
    name: "ship-sentinel",
    title: "Ship Sentinel",
    pageUrl: `${ORIGIN}/ship-sentinel/`,
    automates: "Holds git push, PR, publish and deploy commands until pre-ship check skills have run since the last edit.",
    install: "/plugin install ship-sentinel --marketplace arm-pz/ship-sentinel",
  },
  {
    name: "release-gate-mod",
    title: "Release Gate Mod",
    pageUrl: `${ORIGIN}/release-gate-mod/`,
    automates: "Holds production deploys and PR merges until the release-gate chair has run web-preflight, the security red team and the performance audit since the last edit.",
    install: "/plugin install release-gate-mod --marketplace arm-pz/caffeinity-skills",
  },
  {
    name: "web-preflight-mod",
    title: "Web Preflight Mod",
    pageUrl: `${ORIGIN}/web-preflight-mod/`,
    automates: "Reminds Claude Code to run web-preflight before a production deploy.",
    install: "/plugin install web-preflight-mod --marketplace arm-pz/caffeinity-skills",
  },
  {
    name: "pre-ship-security-red-team-mod",
    title: "Security Red Team Mod",
    pageUrl: `${ORIGIN}/pre-ship-security-red-team-mod/`,
    automates: "Holds production deploys until the pre-ship security red team has run since the last edit.",
    install: "/plugin install pre-ship-security-red-team-mod --marketplace arm-pz/caffeinity-skills",
  },
  {
    name: "pre-ship-performance-audit-mod",
    title: "Performance Audit Mod",
    pageUrl: `${ORIGIN}/pre-ship-performance-audit-mod/`,
    automates: "Reminds Claude Code to run the pre-ship performance audit before a production deploy.",
    install: "/plugin install pre-ship-performance-audit-mod --marketplace arm-pz/caffeinity-skills",
  },
];

function parseWorkflows(markdown) {
  const flows = [];
  let current = null;
  for (const line of markdown.split(/\r?\n/)) {
    const heading = HEADING.exec(line);
    if (heading) {
      current = {
        number: Number(heading[1]),
        slug: heading[2],
        goal: heading[3].trim(),
        pageUrl: `${ORIGIN}/workflows/${heading[2]}/`,
        steps: [],
        notes: [],
      };
      flows.push(current);
      continue;
    }
    if (!current || !line.trim()) continue;
    if (line.startsWith("|")) {
      const cells = line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
      if (/^\d+$/.test(cells[0]) && cells.length > 1) {
        current.steps.push({
          step: Number(cells[0]),
          skills: [...cells[1].matchAll(TICKED)].map((m) => m[1]),
          optional: cells[1].includes("(optional)"),
          receives: cells[2] || "",
          handsOn: cells[3] || "",
          stopsWhen: cells[4] || "",
        });
      }
    } else if (!line.startsWith("#") && !line.startsWith("| ---")) {
      current.notes.push(line.trim());
    }
  }
  return flows;
}

function parseFrontmatter(text) {
  if (!text.startsWith("---")) return null;
  const end = text.indexOf("\n---", 3);
  if (end === -1) return null;
  const block = text.slice(3, end);
  const data = {};
  let key = null;
  let folded = false;
  for (const raw of block.split("\n")) {
    const line = raw.replace(/\t/g, "  ");
    const match = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line);
    if (match) {
      key = match[1];
      const value = match[2];
      if (value === ">" || value === "|") {
        data[key] = "";
        folded = true;
      } else {
        data[key] = value.replace(/^["']|["']$/g, "");
        folded = false;
      }
      continue;
    }
    if (key && (folded || /^\s/.test(line))) {
      data[key] = `${data[key]} ${line.trim()}`.trim();
    }
  }
  return data;
}

function splitBoundaries(description) {
  const text = String(description || "").replace(/\s+/g, " ").trim();
  const notFor = text.match(/\bNot for\b[:\s]+(.+)$/i);
  const useWhen = text.match(/\bUse (?:when|whenever|this when)\b[:\s]+(.+?)(?=\s+Not for\b|$)/i);
  return {
    description: text,
    useWhen: useWhen ? useWhen[1].trim() : "",
    notFor: notFor ? notFor[1].trim() : "",
  };
}

function npxInstall(name) {
  if (BUNDLED_IN_REPO.has(name)) {
    return `npx skills add arm-pz/caffeinity-skills --skill ${name}`;
  }
  return `npx skills add arm-pz/${name}`;
}

function repoUrl(name) {
  if (BUNDLED_IN_REPO.has(name)) {
    return `https://github.com/arm-pz/caffeinity-skills/tree/main/plugins/${name}`;
  }
  return `https://github.com/arm-pz/${name}`;
}

async function fetchText(url) {
  const response = await fetch(url, { headers: { "user-agent": "skillsmith-mcp-catalog-build" } });
  if (!response.ok) throw new Error(`${url} -> ${response.status}`);
  return response.text();
}

async function mapPool(items, limit, fn) {
  const out = new Array(items.length);
  let next = 0;
  async function worker() {
    while (next < items.length) {
      const i = next++;
      out[i] = await fn(items[i], i);
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return out;
}

function filesFromRunTxt(text, skill) {
  const files = new Set(["SKILL.md"]);
  const prefix = `${ORIGIN}/raw/${skill}/`;
  const section = text.split(/^## Files the skill uses\s*$/m)[1] || "";
  const body = section.split(/^## /m)[0] || "";
  for (const line of body.split(/\r?\n/)) {
    const idx = line.indexOf(prefix);
    if (idx === -1) continue;
    const file = line.slice(idx + prefix.length).trim().replace(/[).,]+$/, "");
    if (file && !file.includes("..") && !file.startsWith("/") && file !== "scripts/x.py") files.add(file);
  }
  return [...files];
}

function parseLlmsWorkflows(llms) {
  const workflows = [];
  const section = llms.split(/^## Workflows\s*$/m)[1] || "";
  for (const line of section.split(/\r?\n/)) {
    const match = /\(Workflow (\d+) · ([a-z0-9-]+)\): (.+)$/.exec(line);
    if (match) {
      workflows.push({
        number: Number(match[1]),
        slug: match[2],
        summary: match[3].trim(),
      });
    }
  }
  return workflows;
}

async function localSkill(name) {
  const skillMd = path.join(LOCAL_SKILLS, name, "SKILL.md");
  try {
    const text = await readFile(skillMd, "utf8");
    const files = ["SKILL.md"];
    async function walk(dir, prefix) {
      let entries = [];
      try {
        entries = await readdir(dir, { withFileTypes: true });
      } catch {
        return;
      }
      for (const entry of entries) {
        const rel = prefix ? `${prefix}/${entry.name}` : entry.name;
        if (entry.isDirectory()) await walk(path.join(dir, entry.name), rel);
        else if (entry.isFile() && entry.name !== "SKILL.md") files.push(rel);
      }
    }
    await walk(path.join(LOCAL_SKILLS, name), "");
    return { text, files };
  } catch {
    return null;
  }
}

async function main() {
  const workflows = parseWorkflows(await readFile(WORKFLOWS_MD, "utf8"));
  if (workflows.length !== 12) {
    throw new Error(`expected 12 workflows, found ${workflows.length}`);
  }

  let index;
  try {
    index = JSON.parse(await fetchText(`${ORIGIN}/.well-known/agent-skills/index.json`));
  } catch (error) {
    console.warn(`live index unavailable (${error.message}); using local skills`);
    const names = (await readdir(LOCAL_SKILLS, { withFileTypes: true }))
      .filter((e) => e.isDirectory())
      .map((e) => e.name)
      .sort();
    index = {
      skills: names.map((name) => ({
        name,
        description: name,
        type: "archive",
        url: `${ORIGIN}/agent-skills/${name}.tar.gz`,
        digest: "",
      })),
    };
  }

  let llms = "";
  try {
    llms = await fetchText(`${ORIGIN}/llms.txt`);
  } catch (error) {
    console.warn(`llms.txt unavailable (${error.message})`);
  }

  let skillIndex = { skills: [] };
  try {
    skillIndex = JSON.parse(await readFile(SKILL_INDEX, "utf8"));
  } catch {
    // optional local enrichment
  }
  const indexByName = new Map(
    (skillIndex.skills || [])
      .filter((s) => s.source === "skillsmith")
      .map((s) => [s.name, s]),
  );

  const workflowBySkill = new Map();
  for (const flow of workflows) {
    const named = [
      ...flow.steps.flatMap((s) => s.skills),
      ...flow.notes.flatMap((line) => [...line.matchAll(TICKED)].map((m) => m[1])),
    ];
    for (const name of named) {
      const list = workflowBySkill.get(name) || [];
      if (!list.includes(flow.slug)) list.push(flow.slug);
      workflowBySkill.set(name, list);
    }
  }

  const skills = await mapPool(index.skills, 8, async (entry) => {
    const name = entry.name;
    let skillText = "";
    let runText = "";
    let files = ["SKILL.md"];
    try {
      skillText = await fetchText(`${ORIGIN}/raw/${name}/SKILL.md`);
    } catch {
      const local = await localSkill(name);
      if (local) {
        skillText = local.text;
        files = local.files;
      }
    }
    try {
      runText = await fetchText(`${ORIGIN}/${name}/run.txt`);
      files = filesFromRunTxt(runText, name);
    } catch {
      const local = await localSkill(name);
      if (local) files = local.files.includes("SKILL.md") ? local.files : ["SKILL.md", ...local.files];
    }

    const fm = parseFrontmatter(skillText) || {};
    const localMeta = indexByName.get(name) || {};
    const full = splitBoundaries(fm.description || entry.description || localMeta.text || name);
    const oneLine = String(entry.description || full.description).replace(/\s+/g, " ").trim();
    const license = fm.license || localMeta.license || "MIT";
    const sourceMatch = runText.match(/^Source:\s+(https:\/\/github\.com\/\S+)/m);
    return {
      name,
      description: oneLine,
      fullDescription: full.description,
      useWhen: full.useWhen,
      notFor: full.notFor,
      workflows: workflowBySkill.get(name) || [],
      pageUrl: `${ORIGIN}/${name}/`,
      repoUrl: sourceMatch ? sourceMatch[1].replace(/\/$/, "") : repoUrl(name),
      license,
      digest: entry.digest || "",
      archiveUrl: entry.url || `${ORIGIN}/agent-skills/${name}.tar.gz`,
      runTxtUrl: `${ORIGIN}/${name}/run.txt`,
      rawBaseUrl: `${ORIGIN}/raw/${name}/`,
      files,
      install: {
        npx: localMeta.install || npxInstall(name),
        noInstall: `Fetch ${ORIGIN}/${name}/run.txt and follow it.`,
        claudeCode: localMeta.install || npxInstall(name),
        codex: localMeta.install || npxInstall(name),
      },
    };
  });

  const catalog = {
    generatedAt: new Date().toISOString(),
    origin: ORIGIN,
    source: {
      index: `${ORIGIN}/.well-known/agent-skills/index.json`,
      llms: `${ORIGIN}/llms.txt`,
      workflows: "plugins/workflow-router/skills/workflow-router/references/workflows.md",
    },
    installAll: {
      claudeCode: [
        "/plugin marketplace add arm-pz/caffeinity-skills",
        "/plugin install caffeinity@caffeinity-skills",
      ],
      codex: ["codex plugin marketplace add arm-pz/caffeinity-skills"],
      npx: ["npx skills add arm-pz/caffeinity-skills"],
      noInstall: [`Fetch ${ORIGIN}/llms.txt and open a skill's run.txt.`],
    },
    llmsWorkflows: parseLlmsWorkflows(llms),
    skills,
    workflows,
    mods: MODS,
  };

  await mkdir(path.dirname(OUT), { recursive: true });
  await writeFile(OUT, `${JSON.stringify(catalog, null, 2)}\n`);
  console.log(`wrote ${OUT} (${skills.length} skills, ${workflows.length} workflows, ${MODS.length} mods)`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
