const SKILL_NAME = /^[a-z0-9][a-z0-9-]{0,62}$/;
const FILE_PATH = /^[A-Za-z0-9._-]+(?:\/[A-Za-z0-9._-]+)*$/;

export function isSafeSkillName(name: string): boolean {
  return SKILL_NAME.test(name);
}

export function isSafeSkillFile(file: string): boolean {
  if (!file || file.length > 200) return false;
  if (file.includes("\\") || file.includes("\0") || file.includes("%") || file.includes("?") || file.includes("#")) {
    return false;
  }
  if (file.startsWith("/") || file.includes("..") || file.includes("//")) return false;
  if (!FILE_PATH.test(file)) return false;
  return file.split("/").every((part) => part !== "." && part !== "..");
}

export function rawSkillUrl(origin: string, skill: string, file: string): string | null {
  if (!isSafeSkillName(skill) || !isSafeSkillFile(file)) return null;
  const url = new URL(`/raw/${skill}/${file}`, origin);
  if (url.origin !== new URL(origin).origin) return null;
  if (!url.pathname.startsWith(`/raw/${skill}/`)) return null;
  return url.toString();
}

export function isAllowedSkillsmithUrl(url: string, origin: string): boolean {
  try {
    const parsed = new URL(url);
    const allowed = new URL(origin);
    if (parsed.protocol !== "https:" || parsed.hostname !== allowed.hostname) return false;
    if (parsed.username || parsed.password || parsed.port) return false;
    return (
      parsed.pathname === "/.well-known/agent-skills/index.json" ||
      parsed.pathname === "/llms.txt" ||
      parsed.pathname.startsWith("/raw/")
    );
  } catch {
    return false;
  }
}
