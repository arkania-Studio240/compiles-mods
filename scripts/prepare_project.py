#!/usr/bin/env python3
"""Safely extract a Gradle Minecraft project ZIP and locate its root."""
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
        raise SystemExit("Uncompressed ZIP is larger than 500 MB.")

    for item in entries:
        name = item.filename.replace("\\", "/")
        member_path = PurePosixPath(name)
        if member_path.is_absolute() or ".." in member_path.parts:
            raise SystemExit(f"Unsafe ZIP path rejected: {item.filename}")
        target = (destination / Path(*member_path.parts)).resolve()
        if target != destination and destination not in target.parents:
            raise SystemExit(f"ZIP path escapes destination: {item.filename}")

    zf.extractall(destination)

candidates = []
for wrapper in destination.rglob("gradlew"):
    if not wrapper.is_file():
        continue
    parent = wrapper.parent
    if (parent / "build.gradle").is_file() or (parent / "build.gradle.kts").is_file():
        candidates.append(parent)

if not candidates:
    raise SystemExit(
        "No Gradle project found. ZIP must include gradlew and "
        "build.gradle or build.gradle.kts."
    )

project_root = min(candidates, key=lambda folder: len(folder.relative_to(destination).parts))
if project_root != destination:
    for child in list(project_root.iterdir()):
        target = destination / child.name
        if target.exists():
            raise SystemExit(f"Cannot flatten project: duplicate path {child.name}")
        child.rename(target)

    current = project_root
    while current != destination:
        parent = current.parent
        try:
            current.rmdir()
        except OSError:
            break
        current = parent

print(f"Project prepared at: {destination}")
for filename in (
    "settings.gradle",
    "settings.gradle.kts",
    "build.gradle",
    "build.gradle.kts",
    "gradle.properties",
):
    if (destination / filename).exists():
        print(f" - {filename}")
