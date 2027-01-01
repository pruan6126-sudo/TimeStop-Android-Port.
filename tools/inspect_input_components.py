#!/usr/bin/env python3
"""Inspect neutral PlayerSystems and PlayerInput components across Unity serialized files."""
from __future__ import annotations
import sys, tempfile, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import UnityPy

TARGETS = {"PlayerSystems", "PlayerInput"}

def safe_extract(z, dst):
    root = dst.resolve()
    for info in z.infolist():
        target = (dst / info.filename).resolve()
        if target != root and root not in target.parents:
            raise SystemExit(f"Unsafe ZIP path: {info.filename}")
    z.extractall(dst)

def asset_name(obj):
    af = getattr(obj, "assets_file", None)
    return str(getattr(af, "name", "") or getattr(af, "path", "") or "<unknown-assets-file>")

def ptr_id(value):
    return getattr(value, "path_id", None)

def resolve(ptr):
    if ptr is None:
        return None
    try:
        return ptr.get_obj()
    except Exception:
        return None

def read_ptr(ptr):
    obj = resolve(ptr)
    if obj is None:
        return None
    try:
        return obj.read()
    except Exception:
        return None

def script_class(script_obj):
    if script_obj is None:
        return ""
    try:
        data = script_obj.read()
        ns = str(getattr(data, "m_Namespace", "") or "")
        cls = str(getattr(data, "m_ClassName", "") or getattr(data, "m_Name", "") or "")
        return (ns + "." if ns else "") + cls
    except Exception:
        return ""

def compact(value):
    if value is None:
        return "null"
    if hasattr(value, "path_id"):
        return f"PPtr(file_id={getattr(value, 'file_id', '?')}, path_id={getattr(value, 'path_id', '?')})"
    if isinstance(value, (str, int, float, bool)):
        return repr(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(compact(x) for x in value[:12]) + (", ..." if len(value) > 12 else "") + "]"
    return type(value).__name__

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_input_components.py <game.zip>")
    with zipfile.ZipFile(sys.argv[1]) as z, tempfile.TemporaryDirectory(prefix="unity-input-") as temp:
        safe_extract(z, Path(temp))
        env = UnityPy.load(temp)
        objects = list(env.objects)

        scripts_by_key = {}
        scripts_by_path = defaultdict(set)
        script_total = 0
        for obj in objects:
            if obj.type.name != "MonoScript":
                continue
            cls = script_class(obj)
            if cls:
                script_total += 1
                scripts_by_key[(asset_name(obj), obj.path_id)] = cls
                scripts_by_path[obj.path_id].add(cls)

        hits = []
        errors = Counter()
        mb_by_file = Counter()
        class_counts = Counter()
        for obj in objects:
            if obj.type.name != "MonoBehaviour":
                continue
            source_file = asset_name(obj)
            mb_by_file[source_file] += 1
            try:
                data = obj.read()
                ptr = getattr(data, "m_Script", None)
                direct = resolve(ptr)
                cls = script_class(direct)
                if not cls and ptr is not None:
                    cls = scripts_by_key.get((source_file, ptr_id(ptr)), "")
                    if not cls:
                        choices = scripts_by_path.get(ptr_id(ptr), set())
                        if len(choices) == 1:
                            cls = next(iter(choices))
                cls = cls or "<unresolved>"
                class_counts[cls] += 1
                if cls.rsplit(".", 1)[-1] not in TARGETS:
                    continue
                go_ptr = getattr(data, "m_GameObject", None)
                go_data = read_ptr(go_ptr)
                go_name = str(getattr(go_data, "m_Name", "") or "") if go_data else "<unresolved>"
                hits.append((obj, data, cls, go_name, go_ptr, source_file))
            except Exception as exc:
                errors[f"{type(exc).__name__}: {exc}"] += 1

        print("SERIALIZED INPUT COMPONENT INSPECTION")
        print("Targets: PlayerSystems, UnityEngine.InputSystem.PlayerInput")
        print(f"known_monoscripts={script_total}")
        print(f"monobehaviours_scanned={sum(mb_by_file.values())}")
        print(f"matched_components={len(hits)}")
        print(f"monobehaviour_files={len(mb_by_file)}")
        for filename, count in sorted(mb_by_file.items()):
            print(f"file={filename} monobehaviours={count}")
        print("\nMONOBEHAVIOUR CLASS COUNTS (top 60)")
        for cls, count in class_counts.most_common(60):
            print(f"class={cls} count={count}")
        print("\nPARSE WARNINGS")
        for warning, count in errors.most_common(12):
            print(f"warning_count={count} warning={warning}")

        for obj, data, cls, go_name, go_ptr, source_file in hits:
            print(f"\nCOMPONENT class={cls} component_path_id={obj.path_id} source_file={source_file} gameobject={go_name} gameobject_ref={compact(go_ptr)}")
            values = getattr(data, "__dict__", {})
            for key in sorted(values):
                if key.startswith("m_") or any(t in key.lower() for t in ("input", "action", "scheme", "notification", "camera", "movement")):
                    print(f"  {key}={compact(values[key])}")
            if cls.rsplit(".", 1)[-1] == "PlayerSystems":
                for field in ("_worldInput", "_focusedInput", "worldInput", "focusedInput"):
                    ptr = values.get(field)
                    if ptr is None:
                        continue
                    pdata = read_ptr(ptr)
                    print(f"  LINK {field}={compact(ptr)} resolved_type={type(pdata).__name__ if pdata else 'unresolved'}")
                    if pdata:
                        for key, value in sorted(getattr(pdata, "__dict__", {}).items()):
                            if key.startswith("m_") or any(t in key.lower() for t in ("action", "scheme", "notification")):
                                print(f"    {key}={compact(value)}")

        if not hits:
            print("\nNo PlayerSystems/PlayerInput components resolved. Use class counts and per-file totals to diagnose missing script references.")

if __name__ == "__main__":
    main()
