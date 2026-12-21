import bundled from "./catalog.generated.json";
import { isAllowedSkillsmithUrl } from "./paths";
import type { Catalog, CatalogSkill, LiveIndex } from "./types";

const ORIGIN = "https://skillsmith.tech";
const INDEX_URL = `${ORIGIN}/.well-known/agent-skills/index.json`;
const LLMS_URL = `${ORIGIN}/llms.txt`;
const CATALOG_TTL_SECONDS = 300;
const RAW_TTL_SECONDS = 300;
const MAX_RAW_CHARS = 20_000;

const bundledCatalog = bundled as Catalog;

let memoryCatalog: { expires: number; catalog: Catalog } | null = null;

function cacheStore(): Cache | null {
  try {
    return caches.default;
  } catch {
    return null;
  }
}

async function cachedFetch(url: string, ttlSeconds: number): Promise<Response> {
  if (!isAllowedSkillsmithUrl(url, ORIGIN)) {
    throw new Error("blocked fetch");
  }
  const cache = cacheStore();
  const cacheKey = new Request(url, { method: "GET" });
  if (cache) {
    const hit = await cache.match(cacheKey);
    if (hit) return hit;
  }
  const response = await fetch(url, {
    headers: { accept: "application/json, text/plain, text/markdown;q=0.9, */*;q=0.1" },
    redirect: "manual",
  });
  if (response.status >= 300 && response.status < 400) {
    throw new Error("redirect blocked");
  }
  const finalUrl = response.url || url;
  if (!isAllowedSkillsmithUrl(finalUrl, ORIGIN) && finalUrl !== url) {
    throw new Error("redirect host blocked");
  }
  if (cache && response.ok) {
    const stored = new Response(response.clone().body, response);
    stored.headers.set("Cache-Control", `public, max-age=${ttlSeconds}`);
    await cache.put(cacheKey, stored);
  }
  return response;
}

function cloneCatalog(catalog: Catalog): Catalog {
  return structuredClone(catalog);
}

function mergeLiveIndex(base: Catalog, live: LiveIndex): Catalog {
  const next = cloneCatalog(base);
  const byName = new Map(next.skills.map((skill) => [skill.name, skill]));
  for (const entry of live.skills ?? []) {
    if (!entry?.name) continue;
    const existing = byName.get(entry.name);
    if (existing) {
      if (entry.description) existing.description = entry.description;
      if (entry.digest) existing.digest = entry.digest;
      if (entry.url) existing.archiveUrl = entry.url;
      continue;
    }
    const created: CatalogSkill = {
      name: entry.name,
      description: entry.description || entry.name,
      fullDescription: entry.description || entry.name,
      useWhen: "",
      notFor: "",
      workflows: [],
      pageUrl: `${ORIGIN}/${entry.name}/`,
      repoUrl: `https://github.com/arm-pz/${entry.name}`,
      license: "MIT",
      digest: entry.digest || "",
      archiveUrl: entry.url || `${ORIGIN}/agent-skills/${entry.name}.tar.gz`,
      runTxtUrl: `${ORIGIN}/${entry.name}/run.txt`,
      rawBaseUrl: `${ORIGIN}/raw/${entry.name}/`,
      files: ["SKILL.md"],
      install: {
        npx: `npx skills add arm-pz/${entry.name}`,
        noInstall: `Fetch ${ORIGIN}/${entry.name}/run.txt and follow it.`,
        claudeCode: `npx skills add arm-pz/${entry.name}`,
        codex: `npx skills add arm-pz/${entry.name}`,
      },
    };
    next.skills.push(created);
    byName.set(created.name, created);
  }
  next.skills.sort((a, b) => a.name.localeCompare(b.name));
  return next;
}

export function getBundledCatalog(): Catalog {
  return bundledCatalog;
}

export async function loadCatalog(): Promise<Catalog> {
  const now = Date.now();
  if (memoryCatalog && memoryCatalog.expires > now) return memoryCatalog.catalog;

  let catalog = bundledCatalog;
  try {
    const [indexResponse, llmsResponse] = await Promise.all([
      cachedFetch(INDEX_URL, CATALOG_TTL_SECONDS),
      cachedFetch(LLMS_URL, CATALOG_TTL_SECONDS),
    ]);
    if (!indexResponse.ok) throw new Error(`index ${indexResponse.status}`);
    const live = (await indexResponse.json()) as LiveIndex;
    if (!Array.isArray(live.skills) || live.skills.length === 0) {
      throw new Error("empty live index");
    }
    catalog = mergeLiveIndex(bundledCatalog, live);
    if (llmsResponse.ok) {
      // llms.txt is fetched so install text stays current at the edge; parsing
      // stays on the bundled snapshot if the live body is unused here.
      await llmsResponse.text();
    }
  } catch {
    catalog = bundledCatalog;
  }

  memoryCatalog = { expires: now + CATALOG_TTL_SECONDS * 1000, catalog };
  return catalog;
}

export function findSkill(catalog: Catalog, name: string): CatalogSkill | undefined {
  const key = name.trim().toLowerCase();
  return catalog.skills.find((skill) => skill.name === key);
}

export async function readSkillFile(
  catalog: Catalog,
  name: string,
  file: string,
): Promise<{ text: string; url: string; truncated: boolean; chars: number }> {
  const skill = findSkill(catalog, name);
  if (!skill) throw new Error(`Unknown skill: ${name}`);
  const url = `${ORIGIN}/raw/${skill.name}/${file}`;
  const response = await cachedFetch(url, RAW_TTL_SECONDS);
  if (!response.ok) {
    throw new Error(`Could not read ${url} (${response.status})`);
  }
  const full = await response.text();
  const truncated = full.length > MAX_RAW_CHARS;
  const text = truncated ? full.slice(0, MAX_RAW_CHARS) : full;
  return { text, url, truncated, chars: full.length };
}

export function resetCatalogCache(): void {
  memoryCatalog = null;
}
