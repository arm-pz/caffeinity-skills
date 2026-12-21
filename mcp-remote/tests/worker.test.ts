import { exports } from "cloudflare:workers";
import { describe, expect, it } from "vitest";
import { challengeResponse } from "../src/http";
import { SERVER_INSTRUCTIONS } from "../src/server";
import { mcpRpc, toolPayload } from "./helpers";

const TOOLS = [
  "search_skills",
  "get_skill",
  "read_skill",
  "list_workflows",
  "get_workflow",
  "get_install_command",
  "list_mods",
] as const;

async function workerFetch(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  return exports.default.fetch(input, init);
}

describe("HTTP routes", () => {
  it("serves GET / with Skillsmith info and policy links", async () => {
    const html = await workerFetch("https://mcp.skillsmith.tech/");
    expect(html.status).toBe(200);
    const page = await html.text();
    expect(page).toContain("Skillsmith by Caffeinity");
    expect(page).toContain("https://skillsmith.tech/mcp/");
    expect(page).toContain("https://skillsmith.tech/privacy/");
    expect(page).toContain("https://skillsmith.tech/terms/");
    expect(page).toContain("https://skillsmith.tech/support/");

    const json = await workerFetch("https://mcp.skillsmith.tech/", {
      headers: { accept: "application/json" },
    });
    expect(json.status).toBe(200);
    const body = (await json.json()) as { endpoint: string; auth: string };
    expect(body.endpoint).toBe("https://mcp.skillsmith.tech/mcp");
    expect(body.auth).toBe("none");
  });

  it("returns 404 for the OpenAI challenge when the token is unset", async () => {
    const response = await workerFetch("https://mcp.skillsmith.tech/.well-known/openai-apps-challenge");
    expect(response.status).toBe(404);
  });

  it("serves the OpenAI challenge token as plain text when set", async () => {
    const response = challengeResponse({ OPENAI_APPS_CHALLENGE: "challenge-token-123" });
    expect(response.status).toBe(200);
    expect(response.headers.get("content-type")).toContain("text/plain");
    expect(await response.text()).toBe("challenge-token-123");
  });
});

describe("MCP Streamable HTTP", () => {
  it("initializes and lists the read-only tool surface", async () => {
    const initialized = await mcpRpc(workerFetch, "initialize", {
      protocolVersion: "2025-03-26",
      capabilities: {},
      clientInfo: { name: "skillsmith-test", version: "1.0.0" },
    });
    expect(initialized.status).toBe(200);
    expect(initialized.body.result.serverInfo.name).toBe("skillsmith");
    expect(initialized.body.result.instructions).toBe(SERVER_INSTRUCTIONS);
    expect(SERVER_INSTRUCTIONS.length).toBeLessThanOrEqual(512);

    const listed = await mcpRpc(workerFetch, "tools/list", {}, 2);
    expect(listed.status).toBe(200);
    const tools = listed.body.result.tools as Array<{
      name: string;
      title?: string;
      description: string;
      annotations?: Record<string, unknown>;
      outputSchema?: unknown;
    }>;
    expect(tools.map((tool) => tool.name).sort()).toEqual([...TOOLS].sort());
    expect(tools.some((tool) => tool.name === "harness_inventory")).toBe(false);
    for (const tool of tools) {
      expect(tool.name.length).toBeLessThanOrEqual(64);
      expect(tool.title || tool.annotations?.title).toBeTruthy();
      expect(tool.annotations?.readOnlyHint).toBe(true);
      expect(tool.annotations?.destructiveHint).toBe(false);
      expect(tool.annotations?.openWorldHint).toBe(false);
      expect(tool.outputSchema).toBeTruthy();
      expect(tool.description.toLowerCase()).not.toMatch(/ignore previous|always call|best skill/);
    }
  });

  it("runs every tool", async () => {
    const search = await mcpRpc(workerFetch, "tools/call", {
      name: "search_skills",
      arguments: { query: "harness audit", limit: 3 },
    });
    const searchPayload = toolPayload(search.body);
    expect(searchPayload.matches.length).toBeGreaterThan(0);
    expect(searchPayload.matches[0].name).toBe("harness-audit");
    expect(searchPayload.matches[0].install).toContain("npx skills add");

    const skill = await mcpRpc(workerFetch, "tools/call", {
      name: "get_skill",
      arguments: { name: "harness-audit" },
    });
    const skillPayload = toolPayload(skill.body);
    expect(skillPayload.name).toBe("harness-audit");
    expect(skillPayload.license).toBe("MIT");
    expect(skillPayload.digest).toMatch(/^sha256:/);
    expect(skillPayload.runTxtUrl).toBe("https://skillsmith.tech/harness-audit/run.txt");
    expect(skillPayload.notFor).toMatch(/portable-harness/);

    const read = await mcpRpc(workerFetch, "tools/call", {
      name: "read_skill",
      arguments: { name: "harness-audit" },
    });
    const readPayload = toolPayload(read.body);
    expect(readPayload.file).toBe("SKILL.md");
    expect(readPayload.text).toContain("name: harness-audit");
    expect(readPayload.url).toBe("https://skillsmith.tech/raw/harness-audit/SKILL.md");

    const traversal = await mcpRpc(workerFetch, "tools/call", {
      name: "read_skill",
      arguments: { name: "harness-audit", file: "../llms.txt" },
    });
    expect(traversal.body.result.isError).toBe(true);

    const workflows = await mcpRpc(workerFetch, "tools/call", {
      name: "list_workflows",
      arguments: {},
    });
    const workflowPayload = toolPayload(workflows.body);
    expect(workflowPayload.workflows).toHaveLength(12);

    const ranked = await mcpRpc(workerFetch, "tools/call", {
      name: "list_workflows",
      arguments: { goal: "decide whether a site is safe to launch" },
    });
    const rankedPayload = toolPayload(ranked.body);
    expect(rankedPayload.workflows[0].slug).toBe("launch-safely");
    expect(rankedPayload.workflows[0].steps.length).toBeGreaterThan(0);

    const one = await mcpRpc(workerFetch, "tools/call", {
      name: "get_workflow",
      arguments: { slug: "3" },
    });
    const onePayload = toolPayload(one.body);
    expect(onePayload.slug).toBe("launch-safely");
    expect(onePayload.steps[0].receives).toBeTruthy();
    expect(onePayload.steps[0].handsOn).toBeTruthy();

    const install = await mcpRpc(workerFetch, "tools/call", {
      name: "get_install_command",
      arguments: { target: "all", platform: "claude-code" },
    });
    const installPayload = toolPayload(install.body);
    expect(installPayload.commands).toEqual([
      "/plugin marketplace add arm-pz/caffeinity-skills",
      "/plugin install caffeinity@caffeinity-skills",
    ]);

    const mods = await mcpRpc(workerFetch, "tools/call", {
      name: "list_mods",
      arguments: {},
    });
    const modsPayload = toolPayload(mods.body);
    expect(modsPayload.mods).toHaveLength(7);
    expect(modsPayload.mods.map((mod: { name: string }) => mod.name)).toContain("ship-sentinel");
  });
});
