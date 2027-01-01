#!/usr/bin/env python3
"""Inspect neutral PlayerSystems and PlayerInput components across Unity serialized files.

PPtr resolution is file-aware: path_id values are only unique within an asset file.
"""
from __future__ import annotations

import os
import struct
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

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


def ptr_id(ptr):
    return getattr(ptr, "path_id", None)


def ptr_description(ptr):
    if ptr is None:
        return "null"
    return f"file_id={getattr(ptr, 'file_id', '?')},path_id={getattr(ptr, 'path_id', '?')}"


def compact(value):
    if value is None:
        return "null"
    if hasattr(value, "path_id"):
        return f"PPtr({ptr_description(value)})"
    if isinstance(value, (str, int, float, bool)):
        return repr(value)
    if isinstance(value, (list, tuple)):
        vals = [compact(x) for x in value[:12]]
        if len(value) > 12:
            vals.append("...")
        return "[" + ", ".join(vals) + "]"
    return type(value).__name__


def build_asset_indexes(env, objects):
    """Index serialized files and their objects without assuming path_id is global."""
    assets = {}
    by_asset_path = defaultdict(dict)
    for obj in objects:
        name = asset_name(obj)
        assets[name] = getattr(obj, "assets_file", None)
        by_asset_path[name][obj.path_id] = obj

    # Also index environment file keys and basenames for external path matching.
    file_aliases = defaultdict(set)
    for key, value in getattr(env, "files", {}).items():
        if value is None:
            continue
        name = str(getattr(value, "name", "") or key)
        file_aliases[name].add(name)
        file_aliases[os.path.basename(name)].add(name)
        file_aliases[str(key)].add(name)
        file_aliases[os.path.basename(str(key))].add(name)
        assets.setdefault(name, value)
    return assets, by_asset_path, file_aliases


def external_target_name(source_asset, file_id, assets, aliases):
    if file_id == 0:
        return str(getattr(source_asset, "name", "") or getattr(source_asset, "path", "") or "")
    externals = getattr(source_asset, "externals", None) or []
    index = file_id - 1
    if index < 0 or index >= len(externals):
        return None
    ext = externals[index]
    raw = str(getattr(ext, "path", "") or getattr(ext, "name", "") or ext)
    base = os.path.basename(raw.replace("\\\\", "/"))
    candidates = set(aliases.get(raw, set())) | set(aliases.get(base, set()))
    if len(candidates) == 1:
        return next(iter(candidates))
    # Unity external paths often carry a relative directory; suffix matching helps.
    suffix = [name for name in assets if name.endswith(base) or os.path.basename(name) == base]
    if len(suffix) == 1:
        return suffix[0]
    return None


def resolve_ptr(ptr, source_obj, assets, by_asset_path, aliases):
    if ptr is None:
        return None, "null"
    # UnityPy's resolver handles many cases, but confirm with file-aware lookup below.
    try:
        found = ptr.get_obj()
        if found is not None:
            return found, "UnityPy"
    except Exception:
        pass

    source_asset = getattr(source_obj, "assets_file", None)
    file_id = getattr(ptr, "file_id", None)
    path_id = getattr(ptr, "path_id", None)
    if file_id is None or path_id is None:
        return None, "invalid-pointer"
    target_name = external_target_name(source_asset, file_id, assets, aliases)
    if target_name is None:
        return None, f"unmapped-file_id-{file_id}"
    target = by_asset_path.get(target_name, {}).get(path_id)
    if target is None:
        return None, f"missing-path_id-{path_id}-in-{target_name}"
    return target, "file-aware"


def read_ptr(ptr, source_obj, assets, by_asset_path, aliases):
    obj, method = resolve_ptr(ptr, source_obj, assets, by_asset_path, aliases)
    if obj is None:
        return None, method
    try:
        return obj.read(), method
    except Exception as exc:
        return None, f"read-error-{type(exc).__name__}"


def raw_pptr(obj, offset):
    """Read a serialized Unity PPtr directly from MonoBehaviour base bytes."""
    try:
        raw = obj.get_raw_data()
        if len(raw) < offset + 12:
            return None
        file_id, path_id = struct.unpack_from("<iq", raw, offset)
        return SimpleNamespace(file_id=file_id, path_id=path_id)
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


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_input_components.py <game.zip>")

    with zipfile.ZipFile(sys.argv[1]) as z, tempfile.TemporaryDirectory(prefix="unity-input-") as temp:
        safe_extract(z, Path(temp))
        env = UnityPy.load(temp)
        objects = list(env.objects)
        assets, by_asset_path, aliases = build_asset_indexes(env, objects)

        # Index MonoScripts by (asset file, path_id), not path_id alone.
        scripts_by_key = {}
        script_total = 0
        for obj in objects:
            if obj.type.name != "MonoScript":
                continue
            cls = script_class(obj)
            if cls:
                script_total += 1
                scripts_by_key[(asset_name(obj), obj.path_id)] = cls

        hits = []
        parse_errors = Counter()
        unresolved_scripts = Counter()
        unresolved_examples = []
        mb_by_file = Counter()
        class_counts = Counter()
        resolver_counts = Counter()

        for obj in objects:
            if obj.type.name != "MonoBehaviour":
                continue
            source_file = asset_name(obj)
            mb_by_file[source_file] += 1
            data = None
            try:
                data = obj.read()
            except Exception as exc:
                parse_errors[f"{type(exc).__name__}: {exc}"] += 1

            # MonoBehaviour base layout: GameObject PPtr at 0, enabled/padding
            # at 12, and MonoScript PPtr at 16.
            ptr = getattr(data, "m_Script", None) if data is not None else None
            if ptr is None:
                ptr = raw_pptr(obj, 16)
            script_obj, how = resolve_ptr(ptr, obj, assets, by_asset_path, aliases)
            resolver_counts[how] += 1
            cls = script_class(script_obj)
            if not cls and ptr is not None:
                # Same-file fallback only. Never match a path_id from an unrelated file.
                cls = scripts_by_key.get((source_file, ptr_id(ptr)), "")
            if not cls:
                reason = how if ptr is None else f"{how} [{ptr_description(ptr)}]"
                unresolved_scripts[reason] += 1
                if len(unresolved_examples) < 30:
                    unresolved_examples.append((source_file, obj.path_id, ptr_description(ptr), reason))
                cls = "<unresolved>"

            class_counts[cls] += 1
            if cls.rsplit(".", 1)[-1] not in TARGETS:
                continue

            go_ptr = getattr(data, "m_GameObject", None) if data is not None else None
            if go_ptr is None:
                go_ptr = raw_pptr(obj, 0)
            go_data, go_how = read_ptr(go_ptr, obj, assets, by_asset_path, aliases)
            go_name = str(getattr(go_data, "m_Name", "") or "") if go_data else "<unresolved>"
            hits.append((obj, data, cls, go_name, go_ptr, source_file, go_how))

        print("SERIALIZED INPUT COMPONENT INSPECTION")
        print("Targets: PlayerSystems, UnityEngine.InputSystem.PlayerInput")
        print(f"known_monoscripts={script_total}")
        print(f"monobehaviours_scanned={sum(mb_by_file.values())}")
        print(f"matched_components={len(hits)}")
        print(f"monobehaviour_files={len(mb_by_file)}")
        print(f"serialized_assets_indexed={len(assets)}")
        for filename, count in sorted(mb_by_file.items()):
            print(f"file={filename} monobehaviours={count}")

        print("\\nPPtr RESOLUTION METHODS")
        for method, count in resolver_counts.most_common():
            print(f"method={method} count={count}")

        print("\\nMONOBEHAVIOUR CLASS COUNTS (top 60)")
        for cls, count in class_counts.most_common(60):
            print(f"class={cls} count={count}")

        print("\\nUNRESOLVED SCRIPT REFERENCES (top 30)")
        for reason, count in unresolved_scripts.most_common(30):
            print(f"count={count} reason={reason}")
        for source_file, path_id, ptr, reason in unresolved_examples:
            print(f"example source={source_file} component_path_id={path_id} script={ptr} reason={reason}")

        print("\\nPARSE WARNINGS")
        for warning, count in parse_errors.most_common(12):
            print(f"warning_count={count} warning={warning}")

        for obj, data, cls, go_name, go_ptr, source_file, go_how in hits:
            print(f"\\nCOMPONENT class={cls} component_path_id={obj.path_id} source_file={source_file} gameobject={go_name} gameobject_ref={compact(go_ptr)} gameobject_resolution={go_how}")
            values = getattr(data, "__dict__", {}) if data is not None else {}
            for key in sorted(values):
                if key.startswith("m_") or any(t in key.lower() for t in ("input", "action", "scheme", "notification", "camera", "movement")):
                    print(f"  {key}={compact(values[key])}")

        if not hits:
            print("\\nNo PlayerSystems/PlayerInput components resolved. Check unresolved script references before concluding that components are absent.")


if __name__ == "__main__":
    main()
