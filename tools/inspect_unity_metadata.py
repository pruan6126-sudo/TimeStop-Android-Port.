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

            print("\\nMONOSCRIPT INVENTORY")
            script_rows = []
            script_ids = {}
            gameobject_rows = []
            mono_rows = []
            objects = list(env.objects)
            for obj in objects:
                if obj.type.name != "MonoScript":
                    continue
                try:
                    data = obj.read()
                    row = (
                        str(getattr(data, "m_AssemblyName", "") or ""),
                        str(getattr(data, "m_Namespace", "") or ""),
                        str(getattr(data, "m_ClassName", "") or ""),
                        str(getattr(data, "m_Name", "") or ""),
                    )
                    script_rows.append(row)
                    script_ids[obj.path_id] = row
                except Exception:
                    continue

            for obj in objects:
                try:
                    data = obj.read()
                    if obj.type.name == "GameObject":
                        gameobject_rows.append(str(getattr(data, "m_Name", "") or ""))
                    elif obj.type.name == "MonoBehaviour":
                        script_ptr = getattr(data, "m_Script", None)
                        game_ptr = getattr(data, "m_GameObject", None)
                        script_id = getattr(script_ptr, "path_id", None)
                        game_id = getattr(game_ptr, "path_id", None)
                        script = script_ids.get(script_id, ("", "", "", ""))
                        mono_rows.append((
                            str(getattr(obj, "path_id", "")),
                            str(game_id or ""),
                            str(script[2] or script[3] or "unresolved"),
                        ))
                except Exception:
                    continue

            for assembly, namespace, class_name, name in sorted(set(script_rows)):
                print(f"script assembly={assembly} namespace={namespace} class={class_name} name={name}")
            print(f"unique_monoscripts={len(set(script_rows))}")

            print("\\nMONOBEHAVIOUR SCRIPT REFERENCES")
            for component_id, gameobject_id, class_name in mono_rows:
                print(f"monobehaviour path_id={component_id} gameobject_path_id={gameobject_id} class={class_name}")
            print(f"monobehaviour_references={len(mono_rows)}")

            print("\\nGAMEOBJECT NAME SAMPLE (first 500 unique names)")
            unique_names = sorted(set(name for name in gameobject_rows if name))
            for name in unique_names[:500]:
                print(f"gameobject={name}")
            print(f"unique_named_gameobjects={len(unique_names)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
