#!/usr/bin/env python3
"""Inspect serialized type-tree metadata for neutral movement, camera, and control components only."""
from __future__ import annotations

import os
import struct
import sys
import tempfile
import zipfile
from pathlib import Path
from types import SimpleNamespace

import UnityPy


TARGETS = {"PlayerSystems", "PlayerInput", "Movement", "Gravity", "JumpHandler", "MouseLook", "FocusedMovement", "StopTime", "PauseManager", "Watch"}


def safe_extract(archive, destination):
    root = destination.resolve()
    for info in archive.infolist():
        target = (destination / info.filename).resolve()
        if target != root and root not in target.parents:
            raise SystemExit(f"Unsafe ZIP path: {info.filename}")
    archive.extractall(destination)


def asset_name(obj):
    af = getattr(obj, "assets_file", None)
    return str(getattr(af, "name", "") or getattr(af, "path", "") or "<unknown>")


def raw_pptr(obj, offset):
    try:
        raw = obj.get_raw_data()
        if len(raw) < offset + 12:
            return None
        file_id, path_id = struct.unpack_from("<iq", raw, offset)
        return SimpleNamespace(file_id=file_id, path_id=path_id)
    except Exception:
        return None


def ptr_text(ptr):
    if ptr is None:
        return "null"
    return f"file_id={getattr(ptr, 'file_id', '?')},path_id={getattr(ptr, 'path_id', '?')}"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_target_component_typetrees.py <game.zip>")

    with zipfile.ZipFile(sys.argv[1]) as archive, tempfile.TemporaryDirectory(prefix="unity-target-tree-") as temp:
        safe_extract(archive, Path(temp))
        env = UnityPy.load(temp)
        objects = list(env.objects)
        by_asset_path = {}
        aliases = {}
        for obj in objects:
            name = asset_name(obj)
            by_asset_path.setdefault(name, {})[obj.path_id] = obj
        for key, value in getattr(env, "files", {}).items():
            if value is None:
                continue
            name = str(getattr(value, "name", "") or key)
            aliases[str(key)] = name
            aliases[os.path.basename(str(key))] = name
            aliases[name] = name
            aliases[os.path.basename(name)] = name

        scripts = {}
        for obj in objects:
            if obj.type.name != "MonoScript":
                continue
            try:
                data = obj.read()
                cls = str(getattr(data, "m_ClassName", "") or getattr(data, "m_Name", "") or "")
                ns = str(getattr(data, "m_Namespace", "") or "")
                if cls:
                    scripts[(asset_name(obj), obj.path_id)] = (ns + "." if ns else "") + cls
            except Exception:
                pass

        hits = 0
        for obj in objects:
            if obj.type.name != "MonoBehaviour":
                continue
            raw = obj.get_raw_data()
            script_ptr = raw_pptr(obj, 16)
            if script_ptr is None:
                continue
            source = getattr(obj, "assets_file", None)
            file_id = script_ptr.file_id
            if file_id == 0:
                target_name = asset_name(obj)
            else:
                externals = getattr(source, "externals", None) or []
                idx = file_id - 1
                if idx < 0 or idx >= len(externals):
                    continue
                ext = externals[idx]
                ext_path = str(getattr(ext, "path", "") or getattr(ext, "name", "") or ext)
                base = os.path.basename(ext_path.replace("\\", "/"))
                target_name = aliases.get(ext_path) or aliases.get(base)
                if not target_name:
                    matches = [n for n in by_asset_path if os.path.basename(n) == base]
                    if len(matches) == 1:
                        target_name = matches[0]
            if not target_name:
                continue
            cls = scripts.get((target_name, script_ptr.path_id), "")
            if cls.rsplit(".", 1)[-1] not in TARGETS:
                continue

            hits += 1
            go_ptr = raw_pptr(obj, 0)
            print(f"\nCOMPONENT class={cls} file={asset_name(obj)} path_id={obj.path_id}")
            print(f"  gameobject_ptr={ptr_text(go_ptr)} script_ptr={ptr_text(script_ptr)} raw_size={len(raw)}")
            print(f"  raw_hex_first_256={raw[:256].hex()}")
            print(f"  raw_hex_full={raw.hex()}")
            # MonoBehaviour header occupies bytes 0..27. Dump aligned PPtr candidates
            # after it; only candidates resolving to known objects are useful evidence.
            for offset in range(28, len(raw) - 11, 4):
                file_id, path_id = struct.unpack_from("<iq", raw, offset)
                if file_id == 0 and path_id == 0:
                    print(f"    pptr_candidate offset={offset} null")
                    continue
                if file_id < 0 or file_id > 64 or path_id <= 0:
                    continue
                if file_id == 0:
                    target_asset = asset_name(obj)
                else:
                    exts = getattr(getattr(obj, "assets_file", None), "externals", None) or []
                    idx = file_id - 1
                    if idx >= len(exts):
                        continue
                    ext_path = str(getattr(exts[idx], "path", "") or getattr(exts[idx], "name", "") or exts[idx])
                    base = os.path.basename(ext_path.replace("\\\\", "/"))
                    target_asset = aliases.get(ext_path) or aliases.get(base)
                target_obj = by_asset_path.get(target_asset, {}).get(path_id) if target_asset else None
                if target_obj is not None:
                    print(f"    pptr_candidate offset={offset} file_id={file_id} path_id={path_id} target_type={target_obj.type.name} target_file={target_asset}")

            serialized_type = getattr(obj, "serialized_type", None)
            nodes = getattr(serialized_type, "nodes", None) if serialized_type is not None else None
            if nodes is None:
                print("  typetree_nodes=unavailable")
            else:
                print(f"  typetree_node_count={len(nodes)}")
                for i, node in enumerate(nodes[:180]):
                    name = getattr(node, "m_Name", getattr(node, "name", "?"))
                    typ = getattr(node, "m_Type", getattr(node, "type", "?"))
                    level = getattr(node, "m_Level", getattr(node, "level", "?"))
                    byte_size = getattr(node, "m_ByteSize", getattr(node, "byte_size", "?"))
                    meta = getattr(node, "m_MetaFlag", getattr(node, "meta_flag", "?"))
                    print(f"    node[{i}] level={level} type={typ} name={name} byte_size={byte_size} meta={meta}")

            try:
                tree = obj.read_typetree()
                print(f"  read_typetree=success type={type(tree).__name__}")
                if isinstance(tree, dict):
                    for key, value in tree.items():
                        print(f"    field={key} value_type={type(value).__name__} value={str(value)[:180]}")
            except Exception as exc:
                print(f"  read_typetree=error {type(exc).__name__}: {exc}")

        print(f"\nmatched_target_components={hits}")


if __name__ == "__main__":
    main()
