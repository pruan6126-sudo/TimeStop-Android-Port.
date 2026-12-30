#!/usr/bin/env python3
"""List Unity container paths and serialized object types without exporting assets."""
from __future__ import annotations

import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

import UnityPy


def safe_extract(archive: zipfile.ZipFile, destination: Path) -> None:
    root = destination.resolve()
    for info in archive.infolist():
        target = (destination / info.filename).resolve()
        if target != root and root not in target.parents:
            raise SystemExit(f"Unsafe path in ZIP: {info.filename}")
    archive.extractall(destination)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: inspect_unity_metadata.py <game.zip>", file=sys.stderr)
        return 2

    archive_path = Path(sys.argv[1])
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP integrity failure: {bad}")

        print("ARCHIVE")
        print(f"entries={len(names)}")
        print(f"files={sum(1 for n in names if not n.endswith('/'))}")
        print(f"uncompressed_bytes={sum(i.file_size for i in archive.infolist())}")
        print("\\nUNITY-LIKE FILES")
        for name in names:
            suffix = PurePosixPath(name).suffix.lower()
            if suffix in {".assets", ".ress", ".resource", ".bundle", ".unity3d"} or PurePosixPath(name).name in {
                "globalgamemanagers", "level0", "level1"
            }:
                print(name)

        with tempfile.TemporaryDirectory(prefix="unity-inspection-") as temp:
            extracted = Path(temp)
            safe_extract(archive, extracted)
            print("\\nSERIALIZED OBJECT TYPE COUNTS")
            env = UnityPy.load(str(extracted))
            counts = Counter()
            containers = 0
            for key in env.container:
                containers += 1
                print(f"container={key}")
            for obj in env.objects:
                try:
                    counts[obj.type.name] += 1
                except Exception:
                    counts["Unknown"] += 1
            print(f"container_entries={containers}")
            for type_name, count in sorted(counts.items()):
                print(f"{type_name}={count}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
