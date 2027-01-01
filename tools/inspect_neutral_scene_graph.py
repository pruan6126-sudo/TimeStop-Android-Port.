#!/usr/bin/env python3
"""Recover a safe structural graph of neutral Unity gameplay objects.

Only GameObjects carrying an allow-listed neutral gameplay component, plus their
ancestors, are emitted. No textures, meshes, audio, or explicit-content objects
are exported.
"""
from __future__ import annotations

import os
import struct
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import UnityPy

SAFE_CLASSES = {
    "Gravity", "Movement", "MouseLook", "InputProvider", "InputActions",
    "JumpHandler", "StopTime", "TimeManager", "SaveManager", "SaveData",
    "PlayerSystems", "PauseManager", "SimpleSceneLoader", "FocusedMovement",
    "Watch", "PlayerInput", "Raycaster", "FocusedRaycaster", "FocusHandler",
}
SAFE_COMPONENTS = {
    "Transform", "RectTransform", "CharacterController", "Camera",
    "AudioListener", "Canvas", "CanvasGroup", "CanvasRenderer",
    "BoxCollider", "CapsuleCollider", "Rigidbody",
}
TARGET_NAMES = {"player", "main camera", "camera", "scripts", "focus",
                "watch", "pausecanvas", "eventsystem", "gamelogic"}


def asset_name(obj):
    af = getattr(obj, "assets_file", None)
    return str(getattr(af, "name", "") or getattr(af, "path", "") or "<unknown>")


def ptr_id(ptr):
    return getattr(ptr, "path_id", None)


def safe_extract(z, dst):
    root = dst.resolve()
    for info in z.infolist():
        target = (dst / info.filename).resolve()
        if target != root and root not in target.parents:
            raise SystemExit(f"Unsafe ZIP path: {info.filename}")
    z.extractall(dst)


def raw_pptr(obj, offset):
    try:
        raw = obj.get_raw_data()
        if len(raw) < offset + 12:
            return None
        file_id, path_id = struct.unpack_from("<iq", raw, offset)
        return SimpleNamespace(file_id=file_id, path_id=path_id)
    except Exception:
        return None


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_neutral_scene_graph.py <game.zip>")

    with zipfile.ZipFile(sys.argv[1]) as z, tempfile.TemporaryDirectory(prefix="unity-safe-graph-") as temp:
        safe_extract(z, Path(temp))
        env = UnityPy.load(temp)
        objects = list(env.objects)

        by_file = defaultdict(dict)
        aliases = defaultdict(set)
        for obj in objects:
            by_file[asset_name(obj)][obj.path_id] = obj
        assets = {}
        for key, value in getattr(env, "files", {}).items():
            if value is None:
                continue
            name = str(getattr(value, "name", "") or key)
            assets[name] = value
            aliases[name].add(name)
            aliases[os.path.basename(name)].add(name)
            aliases[str(key)].add(name)
            aliases[os.path.basename(str(key))].add(name)

        def resolve(ptr, source):
            if ptr is None:
                return None
            try:
                found = ptr.get_obj()
                if found is not None:
                    return found
            except Exception:
                pass
            file_id = getattr(ptr, "file_id", None)
            path_id = getattr(ptr, "path_id", None)
            if file_id is None or path_id is None:
                return None
            source_asset = getattr(source, "assets_file", None)
            if file_id == 0:
                target_name = asset_name(source)
            else:
                ext = getattr(source_asset, "externals", None) or []
                if file_id - 1 >= len(ext):
                    return None
                raw = str(getattr(ext[file_id - 1], "path", "") or getattr(ext[file_id - 1], "name", "") or ext[file_id - 1])
                base = os.path.basename(raw.replace("\\\\", "/"))
                candidates = aliases.get(raw, set()) | aliases.get(base, set())
                if len(candidates) != 1:
                    return None
                target_name = next(iter(candidates))
            return by_file.get(target_name, {}).get(path_id)

        scripts = {}
        scripts_by_path_id = {}
        mono_script_inventory = []
        for obj in objects:
            if obj.type.name != "MonoScript":
                continue
            try:
                d = obj.read()
                cls = str(getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "") or "")
                scripts[(asset_name(obj), obj.path_id)] = cls
                scripts_by_path_id[obj.path_id] = cls
                if cls in SAFE_CLASSES:
                    mono_script_inventory.append((asset_name(obj), obj.path_id, cls))
            except Exception:
                continue

        gameobjects = {}
        transforms = {}
        parent = {}
        components = defaultdict(list)
        mono_diagnostics = []
        raw_header_samples = 0
        for obj in objects:
            try:
                d = obj.read()
            except Exception:
                continue
            if obj.type.name == "GameObject":
                gameobjects[(asset_name(obj), obj.path_id)] = str(getattr(d, "m_Name", "") or "<unnamed>")
            elif obj.type.name in {"Transform", "RectTransform"}:
                go = resolve(getattr(d, "m_GameObject", None), obj)
                if go is not None:
                    go_key = (asset_name(go), go.path_id)
                    tr_key = (asset_name(obj), obj.path_id)
                    transforms[tr_key] = go_key
                    p = resolve(getattr(d, "m_Father", None), obj)
                    if p is not None:
                        parent[go_key] = transforms.get((asset_name(p), p.path_id))
            elif obj.type.name == "MonoBehaviour":
                # MonoBehaviour has no usable type tree in this build; read its serialized PPtr header directly.
                if asset_name(obj) == "level1" and raw_header_samples < 24:
                    raw = obj.get_raw_data()
                    offsets = {off: (raw_pptr(obj, off).file_id, raw_pptr(obj, off).path_id) if raw_pptr(obj, off) else None for off in (0, 4, 8, 12, 16, 20, 24, 28, 32)}
                    print(f"LEVEL1_MONO_RAW object={obj.path_id} bytes={raw[:72].hex()} pptrs={offsets}")
                    raw_header_samples += 1
                script_ptr = raw_pptr(obj, 16)
                script_obj = resolve(script_ptr, obj)
                cls = ""
                if script_obj is not None:
                    cls = scripts.get((asset_name(script_obj), script_obj.path_id), "")
                if not cls and script_ptr is not None:
                    cls = scripts.get((asset_name(obj), ptr_id(script_ptr)), "")
                if not cls and script_ptr is not None:
                    # MonoScript objects live in globalgamemanagers.assets; the path ID is global.
                    cls = scripts_by_path_id.get(ptr_id(script_ptr), "")
                if cls not in SAFE_CLASSES:
                    mono_diagnostics.append((asset_name(obj), obj.path_id,
                                             getattr(script_ptr, "file_id", None),
                                             ptr_id(script_ptr), cls or "<unresolved>"))
                    continue
                go_ptr = raw_pptr(obj, 0)
                go_obj = resolve(go_ptr, obj)
                if go_obj is not None:
                    components[(asset_name(go_obj), go_obj.path_id)].append(cls)
            elif obj.type.name in SAFE_COMPONENTS:
                go_obj = resolve(getattr(d, "m_GameObject", None), obj)
                if go_obj is not None:
                    components[(asset_name(go_obj), go_obj.path_id)].append(obj.type.name)

        # Resolve Transform parents after all Transform->GameObject entries exist.
        for tr_key, go_key in transforms.items():
            tr_obj = by_file[tr_key[0]].get(tr_key[1])
            if tr_obj is None:
                continue
            try:
                d = tr_obj.read()
                p_obj = resolve(getattr(d, "m_Father", None), tr_obj)
                if p_obj is not None:
                    parent[go_key] = transforms.get((asset_name(p_obj), p_obj.path_id))
            except Exception:
                pass

        selected = set()
        for key, name in gameobjects.items():
            safe = set(components.get(key, [])) & SAFE_CLASSES
            if safe or name.strip().lower() in TARGET_NAMES:
                selected.add(key)
                cur = key
                seen = set()
                while cur in parent and cur not in seen:
                    seen.add(cur)
                    cur = parent[cur]
                    if cur in gameobjects:
                        selected.add(cur)

        def path_for(key):
            chain, seen, cur = [], set(), key
            while cur in gameobjects and cur not in seen and len(chain) < 40:
                seen.add(cur)
                chain.append(gameobjects[cur])
                cur = parent.get(cur)
                if cur is None:
                    break
            return " / ".join(reversed(chain))

        print("SAFE NEUTRAL UNITY SCENE GRAPH")
        print("Scope: allow-listed neutral gameplay components and their ancestor GameObjects only.")
        print("No asset payloads are exported.")
        for key in sorted(selected, key=lambda k: (asset_name(by_file[k[0]][k[1]]), path_for(k).lower())):
            name = gameobjects.get(key, "<unnamed>")
            comps = sorted(set(components.get(key, [])))
            print(f"asset={key[0]} gameobject_path_id={key[1]} name={name}")
            print(f"hierarchy={path_for(key)}")
            print(f"components={','.join(comps) if comps else 'ancestor/target only'}")
        print(f"selected_gameobjects={len(selected)}")
        print(f"safe_component_objects={sum(1 for k,v in components.items() if set(v) & SAFE_CLASSES)}")
        print(f"mono_behaviours_not_mapped={len(mono_diagnostics)}")
        print(f"allowlisted_monoscripts_found={len(mono_script_inventory)}")
        for source, script_id, cls in mono_script_inventory:
            print(f"allowlisted_monoscript asset={source} script_path_id={script_id} class={cls}")
        unresolved_ids = sorted({x[3] for x in mono_diagnostics if x[3] is not None})
        print(f"unresolved_script_path_ids={unresolved_ids}")
        for asset_key, asset in assets.items():
            ext = getattr(asset, "externals", None) or []
            if ext:
                print(f"asset_externals asset={asset_key} entries={[str(getattr(e, 'path', '') or getattr(e, 'name', '') or e) for e in ext]}")
        for source, object_id, file_id, script_id, _ in mono_diagnostics[:40]:
            print(f"unmapped_monobehaviour asset={source} object_path_id={object_id} script_file_id={file_id} script_path_id={script_id}")


if __name__ == "__main__":
    main()
