export type Platform = "claude-code" | "codex" | "npx" | "no-install";

export interface SkillInstall {
  npx: string;
  noInstall: string;
  claudeCode: string;
  codex: string;
}

export interface CatalogSkill {
  name: string;
  description: string;
  fullDescription: string;
  useWhen: string;
  notFor: string;
  workflows: string[];
  pageUrl: string;
  repoUrl: string;
  license: string;
  digest: string;
  archiveUrl: string;
  runTxtUrl: string;
  rawBaseUrl: string;
  files: string[];
  install: SkillInstall;
}

export interface WorkflowStep {
  step: number;
  skills: string[];
  optional: boolean;
  receives: string;
  handsOn: string;
  stopsWhen: string;
}

export interface CatalogWorkflow {
  number: number;
  slug: string;
  goal: string;
  pageUrl: string;
  steps: WorkflowStep[];
  notes: string[];
}

export interface CatalogMod {
  name: string;
  title: string;
  pageUrl: string;
  automates: string;
  install: string;
}

export interface Catalog {
  generatedAt: string;
  origin: string;
  source: {
    index: string;
    llms: string;
    workflows: string;
  };
  installAll: {
    claudeCode: string[];
    codex: string[];
    npx: string[];
    noInstall: string[];
  };
  llmsWorkflows: { number: number; slug: string; summary: string }[];
  skills: CatalogSkill[];
  workflows: CatalogWorkflow[];
  mods: CatalogMod[];
}

export interface LiveIndex {
  skills: Array<{
    name: string;
    description?: string;
    url?: string;
    digest?: string;
  }>;
}
