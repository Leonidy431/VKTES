"""Опись песочницы и дев-сервера «Борея»: что установлено и где лежит.

Только читает систему: ничего не удаляет и не меняет (ТАБУ №1 CLAUDE.md).
Запуск: python3 scripts/sandbox/inventory.py > docs/SANDBOX_INVENTORY.json
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path("/home/user")
PACKAGES = ("openfoam", "gmsh", "openscad", "xvfb", "paraview")
TOOLS = ("simpleFoam", "gmsh", "openscad", "xvfb-run", "ruff", "mypy", "pytest", "gh", "git")


def run(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def git_info(path: Path) -> dict[str, str]:
    return {
        "branch": run(["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"]),
        "head": run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"]),
        "remote": run(["git", "-C", str(path), "remote", "get-url", "origin"]),
    }


def dir_size_mb(path: Path) -> float:
    out = run(["du", "-sm", str(path)])
    return float(out.split()[0]) if out else 0.0


def main() -> None:
    inv: dict[str, object] = {}
    inv["apt_packages"] = {
        p: (run(["dpkg-query", "-W", "-f=${Version}", p]) or "не установлен") for p in PACKAGES
    }
    inv["tools"] = {t: shutil.which(t) or "нет" for t in TOOLS}
    inv["repos"] = {str(p): git_info(p) for p in sorted(HOME.iterdir()) if (p / ".git").exists()}
    inv["skills_installed"] = sorted(
        d.name for d in (Path.home() / ".claude/skills").iterdir() if d.is_dir()
    )
    inv["skills_sources"] = (
        sorted(d.name for d in (HOME / "skills-src").iterdir() if d.is_dir())
        if (HOME / "skills-src").exists()
        else []
    )
    inv["dirs_mb"] = {str(p): dir_size_mb(p) for p in sorted(HOME.iterdir()) if p.is_dir()}
    inv["runner"] = {
        "path": str(HOME / "actions-runner-vktes"),
        "exists": (HOME / "actions-runner-vktes").exists(),
    }
    inv["python"] = sys.version.split()[0]
    inv["user"] = os.environ.get("USER", "")
    json.dump(inv, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
