import type { McpServer } from "@modelcontextprotocol/server";
import { z } from "zod";
import { findSkill, loadCatalog, readSkillFile } from "./catalog";
import { installCommands, isPlatform } from "./install";
import { isSafeSkillFile, isSafeSkillName } from "./paths";
import { matchWorkflows, searchSkills } from "./search";
import type { Catalog, CatalogWorkflow, Platform } from "./types";
import { resolveWorkflow } from "./workflows";

const READ_ONLY = {
  readOnlyHint: true,
  destructiveHint: false,
  openWorldHint: false,
} as const;

function textResult(data: unknown) {
  return {
    content: [{ type: "text" as const, text: JSON.stringify(data, null, 2) }],
    structuredContent: data as Record<string, unknown>,
  };
}

function errorResult(message: string) {
  return {
    isError: true,
    content: [{ type: "text" as const, text: message }],
  };
}

function workflowView(catalog: Catalog, flow: CatalogWorkflow) {
  return {
    number: flow.number,
    slug: flow.slug,
    goal: flow.goal,
    pageUrl: flow.pageUrl,
    steps: flow.steps.map((step) => ({
      step: step.step,
      skills: step.skills,
      optional: step.optional,
      receives: step.receives,
      handsOn: step.handsOn,
      stopsWhen: step.stopsWhen,
      install: step.skills.map((name) => {
        const skill = findSkill(catalog, name);
        return {
          skill: name,
          npx: skill?.install.npx ?? `npx skills add arm-pz/${name}`,
          noInstall: skill?.runTxtUrl ?? `https://skillsmith.tech/${name}/run.txt`,
        };
      }),
    })),
  };
}

export function registerTools(server: McpServer): void {
  server.registerTool(
    "search_skills",
    {
      title: "Search skills",
      description: "Search the Skillsmith catalog by keyword. Optionally limit results to one workflow slug.",
      inputSchema: z.object({
        query: z.string().describe("Keyword or phrase to match against skill names and descriptions."),
        workflow: z.string().optional().describe("Optional workflow slug, such as launch-safely."),
        limit: z.number().int().min(1).max(10).optional().describe("Maximum matches to return. Default 5, max 10."),
      }),
      outputSchema: z.object({
        query: z.string(),
        workflow: z.string().nullable(),
        matches: z.array(
          z.object({
            name: z.string(),
            description: z.string(),
            workflow: z.string().nullable(),
            pageUrl: z.string(),
            install: z.string(),
          }),
        ),
      }),
      annotations: { title: "Search skills", ...READ_ONLY },
    },
    async ({ query, workflow, limit }) => {
      const catalog = await loadCatalog();
      const cap = Math.min(Math.max(limit ?? 5, 1), 10);
      const matches = searchSkills(catalog, query, workflow, cap).map((skill) => ({
        name: skill.name,
        description: skill.description,
        workflow: skill.workflows[0] ?? null,
        pageUrl: skill.pageUrl,
        install: skill.install.npx,
      }));
      return textResult({ query, workflow: workflow ?? null, matches });
    },
  );

  server.registerTool(
    "get_skill",
    {
      title: "Get skill",
      description: "Return one catalog skill: description, use and non-use boundaries, workflows, URLs, license, digest, and install commands.",
      inputSchema: z.object({
        name: z.string().describe("Skill name, such as harness-audit."),
      }),
      outputSchema: z.object({
        name: z.string(),
        description: z.string(),
        useWhen: z.string(),
        notFor: z.string(),
        workflows: z.array(z.string()),
        pageUrl: z.string(),
        repoUrl: z.string(),
        license: z.string(),
        digest: z.string(),
        runTxtUrl: z.string(),
        install: z.object({
          npx: z.string(),
          noInstall: z.string(),
          claudeCode: z.string(),
          codex: z.string(),
        }),
      }),
      annotations: { title: "Get skill", ...READ_ONLY },
    },
    async ({ name }) => {
      const catalog = await loadCatalog();
      const skill = findSkill(catalog, name);
      if (!skill) return errorResult(`Unknown skill: ${name}`);
      return textResult({
        name: skill.name,
        description: skill.fullDescription || skill.description,
        useWhen: skill.useWhen,
        notFor: skill.notFor,
        workflows: skill.workflows,
        pageUrl: skill.pageUrl,
        repoUrl: skill.repoUrl,
        license: skill.license,
        digest: skill.digest,
        runTxtUrl: skill.runTxtUrl,
        install: skill.install,
      });
    },
  );

  server.registerTool(
    "read_skill",
    {
      title: "Read skill file",
      description: "Return a skill file from skillsmith.tech/raw. Defaults to SKILL.md. Text is capped at 20000 characters.",
      inputSchema: z.object({
        name: z.string().describe("Skill name, such as harness-audit."),
        file: z.string().optional().describe("Relative file path inside the skill. Default SKILL.md."),
      }),
      outputSchema: z.object({
        name: z.string(),
        file: z.string(),
        url: z.string(),
        text: z.string(),
        truncated: z.boolean(),
        chars: z.number(),
        note: z.string().nullable(),
      }),
      annotations: { title: "Read skill file", ...READ_ONLY },
    },
    async ({ name, file }) => {
      const skillName = name.trim().toLowerCase();
      const skillFile = (file ?? "SKILL.md").trim();
      if (!isSafeSkillName(skillName) || !isSafeSkillFile(skillFile)) {
        return errorResult("Skill name or file path is not allowed.");
      }
      try {
        const catalog = await loadCatalog();
        const result = await readSkillFile(catalog, skillName, skillFile);
        const note = result.truncated
          ? `Truncated at 20000 characters. Full file: ${result.url}`
          : null;
        const text = note ? `${result.text}\n\n[${note}]` : result.text;
        return textResult({
          name: skillName,
          file: skillFile,
          url: result.url,
          text,
          truncated: result.truncated,
          chars: result.chars,
          note,
        });
      } catch (error) {
        return errorResult(error instanceof Error ? error.message : "Could not read skill file.");
      }
    },
  );

  server.registerTool(
    "list_workflows",
    {
      title: "List workflows",
      description: "List the 12 Skillsmith workflows. When goal is set, return the best-matching workflows and their ordered steps.",
      inputSchema: z.object({
        goal: z.string().optional().describe("Optional free-text goal used to rank workflows."),
      }),
      outputSchema: z.object({
        goal: z.string().nullable(),
        workflows: z.array(
          z.object({
            number: z.number(),
            slug: z.string(),
            goal: z.string(),
            pageUrl: z.string(),
            steps: z.array(
              z.object({
                step: z.number(),
                skills: z.array(z.string()),
                optional: z.boolean(),
                receives: z.string(),
                handsOn: z.string(),
                stopsWhen: z.string(),
                install: z.array(
                  z.object({
                    skill: z.string(),
                    npx: z.string(),
                    noInstall: z.string(),
                  }),
                ),
              }),
            ),
          }),
        ),
      }),
      annotations: { title: "List workflows", ...READ_ONLY },
    },
    async ({ goal }) => {
      const catalog = await loadCatalog();
      const flows = goal?.trim() ? matchWorkflows(catalog, goal) : catalog.workflows;
      return textResult({
        goal: goal?.trim() ? goal : null,
        workflows: flows.map((flow) => workflowView(catalog, flow)),
      });
    },
  );

  server.registerTool(
    "get_workflow",
    {
      title: "Get workflow",
      description: "Return one workflow by slug or number, including ordered steps, handoffs, and install commands.",
      inputSchema: z.object({
        slug: z.string().describe("Workflow slug or number, such as launch-safely or 3."),
      }),
      outputSchema: z.object({
        number: z.number(),
        slug: z.string(),
        goal: z.string(),
        pageUrl: z.string(),
        steps: z.array(
          z.object({
            step: z.number(),
            skills: z.array(z.string()),
            optional: z.boolean(),
            receives: z.string(),
            handsOn: z.string(),
            stopsWhen: z.string(),
            install: z.array(
              z.object({
                skill: z.string(),
                npx: z.string(),
                noInstall: z.string(),
              }),
            ),
          }),
        ),
      }),
      annotations: { title: "Get workflow", ...READ_ONLY },
    },
    async ({ slug }) => {
      const catalog = await loadCatalog();
      const flow = resolveWorkflow(catalog.workflows, slug);
      if (!flow) return errorResult(`Unknown workflow: ${slug}`);
      return textResult(workflowView(catalog, flow));
    },
  );

  server.registerTool(
    "get_install_command",
    {
      title: "Get install command",
      description: "Return install commands for a skill, workflow, mod, or all, for claude-code, codex, npx, or no-install.",
      inputSchema: z.object({
        target: z.string().describe('Skill name, workflow slug, mod name, or "all".'),
        platform: z.enum(["claude-code", "codex", "npx", "no-install"]).describe("Install platform."),
      }),
      outputSchema: z.object({
        target: z.string(),
        platform: z.enum(["claude-code", "codex", "npx", "no-install"]),
        commands: z.array(z.string()),
        pageUrl: z.string().nullable(),
      }),
      annotations: { title: "Get install command", ...READ_ONLY },
    },
    async ({ target, platform }) => {
      if (!isPlatform(platform)) return errorResult(`Unknown platform: ${platform}`);
      try {
        const catalog = await loadCatalog();
        const result = installCommands(catalog, target, platform as Platform);
        return textResult({
          target: result.target,
          platform: result.platform,
          commands: result.commands,
          pageUrl: result.pageUrl ?? null,
        });
      } catch (error) {
        return errorResult(error instanceof Error ? error.message : "Unknown target.");
      }
    },
  );

  server.registerTool(
    "list_mods",
    {
      title: "List mods",
      description: "List the 7 Skillsmith Claude Code mods, with page URLs and what each automates.",
      inputSchema: z.object({}),
      outputSchema: z.object({
        mods: z.array(
          z.object({
            name: z.string(),
            title: z.string(),
            pageUrl: z.string(),
            automates: z.string(),
            install: z.string(),
          }),
        ),
      }),
      annotations: { title: "List mods", ...READ_ONLY },
    },
    async () => {
      const catalog = await loadCatalog();
      return textResult({ mods: catalog.mods });
    },
  );
}
