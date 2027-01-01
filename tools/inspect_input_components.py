#!/usr/bin/env python3
"""Inspect serialized PlayerSystems and PlayerInput wiring in Unity scenes."""
from __future__ import annotations
import sys, tempfile, zipfile
from pathlib import Path
import UnityPy


def safe_extract(z, dst):
    root = dst.resolve()
    for info in z.infolist():
        target = (dst / info.filename).resolve()
        if target != root and root not in target.parents:
            raise SystemExit(f"Unsafe ZIP path: {info.filename}")
    z.extractall(dst)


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


def name_of(ptr):
    data = read_ptr(ptr)
    return str(getattr(data, "m_Name", "") or "") if data else ""


def script_of(data):
    script = read_ptr(getattr(data, "m_Script", None))
    if not script:
        return ""
    ns = str(getattr(script, "m_Namespace", "") or "")
    cls = str(getattr(script, "m_ClassName", "") or getattr(script, "m_Name", "") or "")
    return (ns + "." if ns else "") + cls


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
        # Resolve MonoBehaviour script references by MonoScript path_id, as the
        # neutral-scene inspector does. PPtr.get_obj() can fail for external
        # serialized references even when the MonoScript is present in the env.
        script_names = {}
        for script_obj in objects:
            if script_obj.type.name == "MonoScript":
                try:
                    script_data = script_obj.read()
                    ns = str(getattr(script_data, "m_Namespace", "") or "")
                    cls = str(getattr(script_data, "m_ClassName", "") or getattr(script_data, "m_Name", "") or "")
                    if cls:
                        script_names[script_obj.path_id] = (ns + "." if ns else "") + cls
                except Exception:
                    pass
        print("SERIALIZED INPUT COMPONENT INSPECTION")
        print("Targets: PlayerSystems, UnityEngine.InputSystem.PlayerInput")
        hits = []
        for obj in objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                data = obj.read()
                script_ptr = getattr(data, "m_Script", None)
                cls = script_names.get(ptr_id(script_ptr), "") or script_of(data)
                if cls.endswith(".PlayerSystems") or cls == "PlayerSystems" or cls.endswith(".PlayerInput") or cls == "PlayerInput":
                    go_ptr = getattr(data, "m_GameObject", None)
                    go_data = read_ptr(go_ptr)
                    go_name = str(getattr(go_data, "m_Name", "") or "") if go_data else "unresolved"
                    hits.append((obj, data, cls, go_name, go_ptr))
            except Exception as exc:
                if len(hits) < 3:
                    print(f"component_parse_warning object_path_id={getattr(obj, 'path_id', '?')} error={type(exc).__name__}: {exc}")
                continue
        print(f"known_monoscripts={len(script_names)}")
        print(f"matched_components={len(hits)}")
        for obj, data, cls, go_name, go_ptr in hits:
            print(f"\nCOMPONENT class={cls} component_path_id={obj.path_id} gameobject={go_name} gameobject_ref={compact(go_ptr)}")
            values = getattr(data, "__dict__", {})
            for key in sorted(values):
                if key.startswith("m_") or any(token in key.lower() for token in ("input", "action", "scheme", "notification", "camera", "movement")):
                    print(f"  {key}={compact(values[key])}")
            if cls.endswith(".PlayerSystems") or cls == "PlayerSystems":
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
            print("No target MonoBehaviour references resolved. See metadata report for limitations.")

if __name__ == "__main__":
    main()
