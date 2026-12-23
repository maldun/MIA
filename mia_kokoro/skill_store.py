# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Skill files (ui/REQUIREMENTS_CORE.md 3).

One Markdown file per skill in `skills/`, YAML front matter for the settings, sections
for the texts:

  ## prompts    ### <stage>   the prompt of a model node (variables as {{name}})
  ## schemas    ### <name>    a fenced ```json block with the JSON schema of an answer
  ## lines      ### <node id or node kind>   bullets: playful status lines (the
                accurate text is added by the runner)
  ## examples   ### <stage>   short examples appended to the prompt of the stage

SkillStore loads the folder, remembers broken files in `errors` (they do not stop MIA)
and reloads files that changed (S1).
"""

import json
import os

import yaml

from .json_types import Json, is_dict
from .skill_store_constants import (
    BULLET,
    DEFAULT_BUDGET,
    FENCE,
    FRONT_MATTER,
    PART_MARK,
    SCHEMA_BLOCK,
    SECTION_MARK,
    SKILL_NAME,
)

__all__ = [
    "DEFAULT_BUDGET",
    "SkillError",
    "SkillStore",
    "load_skill",
    "parse_skill",
]


class SkillError(Exception):
    """A skill file cannot be used: the text of the error names the file."""


def _front_matter(text: str, path: str) -> tuple[Json, str]:
    """The settings of the front matter and the text after it."""
    match = FRONT_MATTER.match(text)
    if not match:
        raise SkillError(
            f"{path}: the file must start with a front matter block between --- lines"
        )
    try:
        meta: object = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        raise SkillError(f"{path}: front matter is not valid YAML ({exc})") from exc
    if not is_dict(meta) or not meta.get("name") or not meta.get("pipeline"):
        raise SkillError(f"{path}: the front matter needs 'name' and 'pipeline'")
    if not SKILL_NAME.fullmatch(str(meta["name"])):
        raise SkillError(f"{path}: the name must be lower case letters, digits and _")
    return meta, match.group(2)


def _schemas(blocks: dict[str, str], path: str) -> Json:
    """The JSON schema in the fenced block of each part of the schemas section."""
    schemas: Json = {}
    for key, block in blocks.items():
        found = SCHEMA_BLOCK.search(block)
        if not found:
            raise SkillError(f"{path}: schema '{key}' needs a fenced json block")
        try:
            schemas[key] = json.loads(found.group(1))
        except ValueError as exc:
            raise SkillError(
                f"{path}: schema '{key}' is not valid JSON ({exc})"
            ) from exc
    return schemas


def parse_skill(text: str, path: str = "") -> Json:
    """Read a skill file.

    Args:
        text: The content of the file.
        path: Its path, named in the errors and kept as `path` of the skill.

    Returns:
        The front matter settings with defaults, and `prompts`, `examples`, `lines`
        and `schemas` from the sections.

    Raises:
        SkillError: If the front matter or a schema is not usable.
    """
    meta, body = _front_matter(text, path)
    sections = _sections(body)
    skill = dict(meta)
    skill["name"] = str(meta["name"])
    skill["version"] = meta.get("version", 1)
    skill["triggers"] = list(meta.get("triggers") or [])
    skill["tools"] = list(meta.get("tools") or [])
    skill["budget"] = {**DEFAULT_BUDGET, **(meta.get("budget") or {})}
    skill["model"] = meta.get("model") or {}
    skill["status_block"] = bool(meta.get("status_block", True))
    # a conversation of a person: prompts and answers not kept in full (LG3, D-128)
    skill["personal"] = bool(meta.get("personal", False))
    skill["prompts"] = {k: v.strip() for k, v in sections.get("prompts", {}).items()}
    skill["examples"] = {k: v.strip() for k, v in sections.get("examples", {}).items()}
    skill["lines"] = {k: _bullets(v) for k, v in sections.get("lines", {}).items()}
    skill["schemas"] = _schemas(sections.get("schemas", {}), path)
    skill["path"] = path
    return skill


def _sections(body: str) -> dict[str, dict[str, str]]:
    """Split the body: ## starts a section, ### a part of it.

    Lines inside a fenced block are never headings.

    Returns:
        {"prompts": {"plan": text, ...}, ...}
    """
    result: dict[str, dict[str, str]] = {}
    section, part, fenced = None, None, False
    for line in body.splitlines():
        if line.lstrip().startswith(FENCE):
            fenced = not fenced
        if not fenced and line.startswith(SECTION_MARK):
            section, part = line.removeprefix(SECTION_MARK).strip().lower(), None
            result.setdefault(section, {})
        elif not fenced and line.startswith(PART_MARK) and section:
            part = line.removeprefix(PART_MARK).strip()
            result[section][part] = ""
        elif section and part:
            result[section][part] += line + "\n"
    return result


def _bullets(text: str) -> list[str]:
    return [m.group(1).strip() for m in BULLET.finditer(text)]


def load_skill(path: str) -> Json:
    """Read the skill file at `path` (see `parse_skill`)."""
    with open(path, encoding="utf-8") as fp:
        return parse_skill(fp.read(), path)


class SkillStore:
    """The skills of a folder, reloaded when a file changed."""

    def __init__(self, folder: str) -> None:
        """Load the skill files of `folder` (it need not exist)."""
        self.folder = folder
        self.skills: dict[str, Json] = {}
        self.errors: dict[str, str] = {}  # path -> message of files that did not load
        self._stamps: dict[str, int] = {}
        self.reload()

    def _paths(self) -> list[str]:
        if not os.path.isdir(self.folder):
            return []
        return sorted(
            os.path.join(self.folder, n)
            for n in os.listdir(self.folder)
            if n.endswith(".md")
        )

    def _forget(self, path: str) -> None:
        for name in [n for n, s in self.skills.items() if s["path"] == path]:
            del self.skills[name]

    def _load(self, path: str) -> None:
        self._forget(path)
        try:
            skill = load_skill(path)
            self.skills[skill["name"]] = skill
            self.errors.pop(path, None)
        except (SkillError, OSError) as exc:
            self.errors[path] = str(exc)

    def reload(self) -> bool:
        """Load new and changed files, forget removed ones.

        Returns:
            True when something changed.
        """
        paths, changed = self._paths(), False
        for path in list(self._stamps):
            if path not in paths:
                self._stamps.pop(path)
                self.errors.pop(path, None)
                self._forget(path)
                changed = True
        for path in paths:
            stamp = os.stat(path).st_mtime_ns
            if self._stamps.get(path) == stamp:
                continue
            self._stamps[path] = stamp
            changed = True
            self._load(path)
        return changed

    def get(self, name: str) -> Json | None:
        """The skill `name` after a reload, or None."""
        self.reload()
        return self.skills.get(name)

    def names(self) -> list[str]:
        """The names of the loaded skills, sorted."""
        return sorted(self.skills)
