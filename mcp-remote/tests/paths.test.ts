import { describe, expect, it } from "vitest";
import catalog from "../src/catalog.generated.json";
import { isAllowedSkillsmithUrl, isSafeSkillFile, isSafeSkillName, rawSkillUrl } from "../src/paths";
import { parseWorkflows, resolveWorkflow } from "../src/workflows";

describe("path validation", () => {
  it("accepts catalog skill names and relative files", () => {
    expect(isSafeSkillName("harness-audit")).toBe(true);
    expect(isSafeSkillFile("SKILL.md")).toBe(true);
    expect(isSafeSkillFile("references/checks.md")).toBe(true);
    expect(rawSkillUrl("https://skillsmith.tech", "harness-audit", "SKILL.md")).toBe(
      "https://skillsmith.tech/raw/harness-audit/SKILL.md",
    );
  });

  it("rejects path traversal and SSRF shapes", () => {
    for (const file of [
      "../secrets",
      "..%2fetc/passwd",
      "/etc/passwd",
      "references/../../SKILL.md",
      "https://evil.example/SKILL.md",
      "SKILL.md?x=1",
      "foo\\bar",
      "foo//bar",
    ]) {
      expect(isSafeSkillFile(file), file).toBe(false);
    }
    expect(isSafeSkillName("../harness-audit")).toBe(false);
    expect(isSafeSkillName("harness-audit/../x")).toBe(false);
    expect(rawSkillUrl("https://skillsmith.tech", "harness-audit", "../llms.txt")).toBeNull();
    expect(isAllowedSkillsmithUrl("https://evil.example/raw/harness-audit/SKILL.md", "https://skillsmith.tech")).toBe(
      false,
    );
    expect(isAllowedSkillsmithUrl("https://skillsmith.tech/raw/harness-audit/SKILL.md", "https://skillsmith.tech")).toBe(
      true,
    );
  });
});

describe("workflow parsing", () => {
  it("loads the 12 workflows with the Python server resolve rules", () => {
    expect(catalog.workflows).toHaveLength(12);
    expect(catalog.workflows[2]?.slug).toBe("launch-safely");
    expect(resolveWorkflow(catalog.workflows, "3")?.slug).toBe("launch-safely");
    expect(resolveWorkflow(catalog.workflows, "workflow-3")?.slug).toBe("launch-safely");
    expect(resolveWorkflow(catalog.workflows, "w3")?.slug).toBe("launch-safely");
    expect(catalog.workflows[1]?.steps.map((step) => step.skills[0])).toContain("listing-drift");
  });

  it("parses workflow headings and step tables", () => {
    const markdown = `## Workflow 3 · launch-safely: Decide whether a site is safe to launch

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | \`web-preflight\` | the live URL | one verdict per host | never |
`;
    const flows = parseWorkflows(markdown);
    expect(flows).toHaveLength(1);
    expect(flows[0]?.steps[0]?.skills).toEqual(["web-preflight"]);
    expect(flows[0]?.steps[0]?.receives).toBe("the live URL");
  });
});
