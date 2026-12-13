"""Автопроверки согласованности репозитория (BS-84, BS-94, BS-95, BS-98)."""

import json
import re
from pathlib import Path

from blueos import config

ROOT = Path(__file__).resolve().parent.parent


def test_context_map_matches_real_imports():
    """BS-94: context_map.json совпадает с реальными импортами blueos/*.py."""
    nodes = json.loads((ROOT / "context_map.json").read_text(encoding="utf-8"))["nodes"]
    for rel, info in nodes.items():
        src = (ROOT / rel).read_text(encoding="utf-8")
        real = {
            f"blueos/{m}.py"
            for m in re.findall(r"^from \.(\w+) import", src, re.M)
            + re.findall(r"^from \. import (\w+)", src, re.M)
        }
        assert real == set(info["imports"]), f"{rel}: реальные импорты {sorted(real)}"


def test_markdown_relative_links_resolve():
    """BS-95: относительные ссылки в docs/*.md и корневых *.md не битые."""
    files = list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md"))
    pattern = re.compile(r"\]\((?!https?://|#|mailto:)([^)\s#]+)")
    broken = []
    for md in files:
        for target in pattern.findall(md.read_text(encoding="utf-8")):
            if not (md.parent / target).exists():
                broken.append(f"{md.name} -> {target}")
    assert not broken, broken


def test_tilt_table_matches_engineering_review():
    """BS-98: TILT_THRUST_TABLE согласована с таблицей в engineering_review.md."""
    text = (ROOT / "docs" / "engineering_review.md").read_text(encoding="utf-8")
    for deg, (horiz, vert) in config.TILT_THRUST_TABLE.items():
        if deg == 0:
            continue
        row = re.search(rf"^\s*{deg}°\s+([\d.]+) кгс\s+([\d.]+) кгс", text, re.M)
        assert row, f"нет строки {deg}° в engineering_review.md"
        assert float(row.group(1)) == horiz
        assert float(row.group(2)) == vert


def test_pyproject_declares_project_metadata():
    """BS-84: pyproject.toml содержит секцию [project] с версией и python."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "[project]" in text
    assert 'requires-python = ">=3.11"' in text
