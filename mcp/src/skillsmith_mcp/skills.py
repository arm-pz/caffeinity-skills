"""Skills over MCP (io.modelcontextprotocol/skills, SEP-2640).

Serves every skill directory under a root as `skill://<skill-path>/<file>`
resources and answers `skills/list` and `skills/get` with each skill's
frontmatter and a complete {uri, digest, size} manifest of its files.
"""

from __future__ import annotations

import hashlib
import json
import logging
import mimetypes
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from mcp.server.extension import Extension, MethodBinding, ResourceBinding
from mcp.server.mcpserver.resources import BinaryResource, TextResource
from mcp.shared.exceptions import MCPError
from mcp_types import RequestParams

EXTENSION_ID = "io.modelcontextprotocol/skills"
INVALID_PARAMS = -32602
MAX_FILES = 512
MAX_BYTES = 16 * 1024 * 1024
PAGE_SIZE = 50
SKIP_NAMES = {"__pycache__", ".DS_Store", ".git"}

log = logging.getLogger(__name__)

mimetypes.add_type("text/markdown", ".md")
mimetypes.add_type("text/x-python", ".py")


@dataclass(frozen=True)
class SkillFile:
    uri: str
    path: Path
    data: bytes

    @property
    def digest(self) -> str:
        return "sha256:" + hashlib.sha256(self.data).hexdigest()

    def manifest(self) -> dict[str, Any]:
        return {"uri": self.uri, "digest": self.digest, "size": len(self.data)}


@dataclass(frozen=True)
class Skill:
    skill_path: str
    frontmatter: dict[str, Any]
    files: tuple[SkillFile, ...]

    @property
    def uri(self) -> str:
        return f"skill://{self.skill_path}/SKILL.md"

    def entry(self) -> dict[str, Any]:
        return {
            "uri": self.uri,
            "frontmatter": self.frontmatter,
            "resources": [f.manifest() for f in self.files],
        }


def parse_frontmatter(text: str) -> dict[str, Any] | None:
    """Return SKILL.md's YAML frontmatter as a dict, or None if it has none."""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    data = yaml.safe_load(text[3:end])
    if not isinstance(data, dict):
        return None
    # Render as JSON (dates and other YAML-only types become strings).
    return json.loads(json.dumps(data, default=str))


def _files_under(root: Path) -> list[Path]:
    out = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_NAMES for part in path.relative_to(root).parts):
            continue
        if path.is_file() and path.suffix != ".pyc":
            out.append(path)
    return out


def load_skills(root: Path) -> list[Skill]:
    """Find every directory under `root` that holds a SKILL.md (nested ones too)."""
    skills: list[Skill] = []
    for skill_md in sorted(root.rglob("SKILL.md")):
        skill_dir = skill_md.parent
        rel = skill_dir.relative_to(root)
        if not rel.parts or any(part in SKIP_NAMES for part in rel.parts):
            continue
        skill_path = "/".join(rel.parts)
        try:
            frontmatter = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, yaml.YAMLError) as exc:
            log.warning("skipping %s: unreadable frontmatter (%s)", skill_path, exc)
            continue
        if not frontmatter or "name" not in frontmatter or "description" not in frontmatter:
            log.warning("skipping %s: frontmatter needs name and description", skill_path)
            continue
        if frontmatter["name"] != rel.parts[-1]:
            log.warning("skipping %s: name %r must match its folder", skill_path, frontmatter["name"])
            continue
        files = tuple(
            SkillFile(f"skill://{skill_path}/{'/'.join(p.relative_to(skill_dir).parts)}", p, p.read_bytes())
            for p in _files_under(skill_dir)
        )
        total = sum(len(f.data) for f in files)
        if len(files) > MAX_FILES or total > MAX_BYTES:
            log.warning("skipping %s: %d files / %d bytes is over the per-skill limit", skill_path, len(files), total)
            continue
        skills.append(Skill(skill_path, frontmatter, files))
    return skills


class SkillsListParams(RequestParams):
    cursor: str | None = None


class SkillsGetParams(RequestParams):
    uri: str


class SkillsExtension(Extension):
    """Publishes a folder of Agent Skills over MCP."""

    identifier = EXTENSION_ID

    def __init__(self, root: Path, only: list[str] | None = None) -> None:
        """Serve every skill under `root`, or only the top-level skills named in `only`, in that order."""
        self.root = root
        skills = load_skills(root)
        if only is not None:
            by_name = {s.skill_path: s for s in skills}
            skills = [by_name[name] for name in only if name in by_name]
        self.skills = skills
        self._by_uri = {s.uri: s for s in self.skills}

    def settings(self) -> dict[str, Any]:
        return {}

    def resources(self) -> Sequence[ResourceBinding]:
        bindings = []
        for skill in self.skills:
            for f in skill.files:
                is_skill_md = f.uri == skill.uri
                mime = "text/markdown" if is_skill_md else (mimetypes.guess_type(f.path.name)[0] or "application/octet-stream")
                common = {
                    "uri": f.uri,
                    "name": skill.frontmatter["name"] if is_skill_md else f.path.name,
                    "description": skill.frontmatter["description"] if is_skill_md else None,
                    "mime_type": mime,
                }
                try:
                    resource = TextResource(text=f.data.decode("utf-8"), **common)
                except UnicodeDecodeError:
                    resource = BinaryResource(data=f.data, **common)
                bindings.append(ResourceBinding(resource))
        return bindings

    def methods(self) -> Sequence[MethodBinding]:
        return (
            MethodBinding("skills/list", SkillsListParams, self._list),
            MethodBinding("skills/get", SkillsGetParams, self._get),
        )

    async def _list(self, ctx: Any, params: SkillsListParams) -> dict[str, Any]:
        start = 0
        if params.cursor:
            try:
                start = int(params.cursor)
            except ValueError:
                raise MCPError(INVALID_PARAMS, "Invalid cursor") from None
        page = self.skills[start : start + PAGE_SIZE]
        result: dict[str, Any] = {"skills": [s.entry() for s in page]}
        if start + PAGE_SIZE < len(self.skills):
            result["nextCursor"] = str(start + PAGE_SIZE)
        return result

    async def _get(self, ctx: Any, params: SkillsGetParams) -> dict[str, Any]:
        skill = self._by_uri.get(params.uri)
        if skill is None:
            raise MCPError(INVALID_PARAMS, f"Unknown skill: {params.uri}")
        return {"skill": skill.entry()}
