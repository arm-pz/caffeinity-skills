import { findSkill } from "./catalog";
import type { Catalog, CatalogSkill, Platform } from "./types";
import { resolveWorkflow } from "./workflows";

const PLATFORMS: Platform[] = ["claude-code", "codex", "npx", "no-install"];

export function isPlatform(value: string): value is Platform {
  return (PLATFORMS as string[]).includes(value);
}

function skillCommands(skill: CatalogSkill, platform: Platform): string[] {
  if (platform === "no-install") return [skill.install.noInstall, skill.runTxtUrl];
  if (platform === "npx") return [skill.install.npx];
  if (platform === "codex") return [skill.install.codex];
  return [skill.install.claudeCode];
}

function allCommands(catalog: Catalog, platform: Platform): string[] {
  if (platform === "claude-code") return catalog.installAll.claudeCode;
  if (platform === "codex") return catalog.installAll.codex;
  if (platform === "npx") return catalog.installAll.npx;
  return catalog.installAll.noInstall;
}

export function installCommands(
  catalog: Catalog,
  target: string,
  platform: Platform,
): { target: string; platform: Platform; commands: string[]; pageUrl?: string } {
  const key = target.trim();
  if (key.toLowerCase() === "all") {
    return { target: "all", platform, commands: allCommands(catalog, platform), pageUrl: "https://skillsmith.tech/" };
  }

  const skill = findSkill(catalog, key);
  if (skill) {
    return { target: skill.name, platform, commands: skillCommands(skill, platform), pageUrl: skill.pageUrl };
  }

  const mod = catalog.mods.find((item) => item.name === key.toLowerCase());
  if (mod) {
    if (platform === "claude-code") {
      return { target: mod.name, platform, commands: [mod.install], pageUrl: mod.pageUrl };
    }
    if (platform === "no-install") {
      return {
        target: mod.name,
        platform,
        commands: [`Read ${mod.pageUrl} before installing. Mods run as Claude Code plugins with hooks.`],
        pageUrl: mod.pageUrl,
      };
    }
    return { target: mod.name, platform, commands: [mod.install], pageUrl: mod.pageUrl };
  }

  const flow = resolveWorkflow(catalog.workflows, key);
  if (flow) {
    const commands: string[] = [];
    if (platform === "claude-code") {
      commands.push(...catalog.installAll.claudeCode);
    } else if (platform === "codex") {
      commands.push(...catalog.installAll.codex);
    }
    for (const step of flow.steps) {
      for (const name of step.skills) {
        const stepSkill = findSkill(catalog, name);
        if (!stepSkill) {
          if (platform === "no-install") commands.push(`https://skillsmith.tech/${name}/run.txt`);
          else commands.push(`npx skills add arm-pz/${name}`);
          continue;
        }
        commands.push(...skillCommands(stepSkill, platform === "claude-code" || platform === "codex" ? "npx" : platform));
      }
    }
    return { target: flow.slug, platform, commands: [...new Set(commands)], pageUrl: flow.pageUrl };
  }

  throw new Error(`Unknown target: ${target}`);
}
