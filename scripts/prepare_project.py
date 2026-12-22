#!/usr/bin/env python3
"""Safely extract a ZIP and locate a Gradle Minecraft project."""
from pathlib import Path, PurePosixPath
import sys
import zipfile

if len(sys.argv) != 3:
    raise SystemExit("Usage: prepare_project.py <zip-file> <destination>")

archive = Path(sys.argv[1])
destination = Path(sys.argv[2]).resolve()
if not archive.is_file():
    raise SystemExit(f"ZIP not found: {archive}")

destination.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(archive) as zf:
    entries = zf.infolist()
    if len(entries) > 10000:
        raise SystemExit("ZIP contains too many entries (limit: 10000).")
    if sum(item.file_size for item in entries) > 500 * 1024 * 1024:
        raise SystemExit("Uncompressed ZIP exceeds 500 MB.")
    for item in entries:
        name = item.filename.replace("\\", "/")
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts:
            raise SystemExit(f"Unsafe ZIP path rejected: {item.filename}")
        target = (destination / Path(*rel.parts)).resolve()
        if target != destination and destination not in target.parents:
            raise SystemExit(f"ZIP path escapes destination: {item.filename}")
    zf.extractall(destination)

# Find a build file. A Gradle wrapper is optional; GitHub Actions installs Gradle.
candidates = []
for pattern in ("build.gradle", "build.gradle.kts"):
    candidates.extend(p.parent for p in destination.rglob(pattern) if p.is_file())

if not candidates:
    raise SystemExit(
        "No Gradle project found. ZIP must contain build.gradle or build.gradle.kts."
    )

project_root = min(candidates, key=lambda p: len(p.relative_to(destination).parts))
if project_root != destination:
    for child in list(project_root.iterdir()):
        target = destination / child.name
        if target.exists():
            raise SystemExit(f"Cannot move project to workspace root: duplicate {child.name}")
        child.rename(target)
    current = project_root
    while current != destination:
        parent = current.parent
        try:
            current.rmdir()
        except OSError:
            break
        current = parent

print(f"Gradle project detected at: {destination}")
for name in ("settings.gradle", "settings.gradle.kts", "build.gradle",
             "build.gradle.kts", "gradle.properties"):
    if (destination / name).exists():
        print(f" - {name}")
if (destination / "gradlew").exists():
    print(" - gradlew (wrapper found; workflow still uses selected Gradle version)")
else:
    print(" - No Gradle wrapper; workflow will use the Gradle version installed by Actions")
