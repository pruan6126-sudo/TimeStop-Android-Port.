#!/usr/bin/env python3
"""Map only neutral player, camera, pause and time-control objects in a Unity build."""
from __future__ import annotations

import sys
import tempfile
import zipfile
from pathlib import Path

import UnityPy

SAFE_CLASSES = {
    "Gravity", "Movement", "MouseLook", "InputProvider", "InputActions",
    "JumpHandler", "StopTime", "TimeManager", "SaveManager", "SaveData",
    "PlayerSystems", "PauseManager", "SimpleSceneLoader", "FocusedMovement",
    "Watch", "PlayerInput",
}
TARGET_NAMES = {
    "player", "main camera", "camera", "pause", "pausecanvas",
    "eventsystem", "gamelogic", "watch", "jump",
}

def ptr_id(value):
    return getattr(value, "path_id", None)

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_neutral_scene_hierarchy.py <game.zip>")
    with zipfile.ZipFile(sys.argv[1]) as archive, tempfile.TemporaryDirectory() as temp:
        archive.extractall(temp)
        env = UnityPy.load(temp)
        gameobjects = {}
        transform_to_gameobject = {}
        parent_transform = {}
        components = {}
        object_type_by_go = {}

        objects = list(env.objects)
        script_names = {}
        for obj in objects:
            if obj.type.name == "MonoScript":
                try:
                    data = obj.read()
                    script_names[obj.path_id] = str(
                        getattr(data, "m_ClassName", "") or getattr(data, "m_Name", "")
                    )
                except Exception:
                    pass

        for obj in objects:
            try:
                data = obj.read()
                if obj.type.name == "GameObject":
                    gameobjects[obj.path_id] = str(getattr(data, "m_Name", "") or "<unnamed>")
                elif obj.type.name in {"Transform", "RectTransform"}:
                    go_id = ptr_id(getattr(data, "m_GameObject", None))
                    if go_id is not None:
                        transform_to_gameobject[obj.path_id] = go_id
                        parent_transform[obj.path_id] = ptr_id(getattr(data, "m_Father", None)) or 0
                else:
                    go_id = ptr_id(getattr(data, "m_GameObject", None))
                    if go_id is not None:
                        type_name = obj.type.name
                        if type_name == "MonoBehaviour":
                            script_id = ptr_id(getattr(data, "m_Script", None))
                            class_name = script_names.get(script_id, "")
                            if class_name not in SAFE_CLASSES:
                                continue
                            type_name = class_name
                        elif type_name not in {
                            "Camera", "AudioListener", "CharacterController",
                            "CapsuleCollider", "BoxCollider", "Rigidbody",
                        }:
                            continue
                        components.setdefault(go_id, []).append(type_name)
            except Exception:
                continue

        go_to_transform = {go: tr for tr, go in transform_to_gameobject.items()}
        parent_go = {}
        for tr, go in transform_to_gameobject.items():
            pgo = transform_to_gameobject.get(parent_transform.get(tr, 0))
            if pgo is not None:
                parent_go[go] = pgo

        def hierarchy(go_id):
            names = []
            seen = set()
            cur = go_id
            while cur in gameobjects and cur not in seen and len(names) < 16:
                seen.add(cur)
                names.append(gameobjects[cur])
                cur = parent_go.get(cur)
                if cur is None:
                    break
            return " / ".join(reversed(names))

        print("NEUTRAL PLAYER / CAMERA / CONTROL OBJECTS")
        found = 0
        for go_id, name in sorted(gameobjects.items(), key=lambda item: item[1].lower()):
            normalized = name.strip().lower()
            if normalized not in TARGET_NAMES:
                continue
            found += 1
            print(f"gameobject_id={go_id} name={name}")
            print(f"hierarchy={hierarchy(go_id)}")
            print(f"components={','.join(sorted(set(components.get(go_id, [])))) or 'not resolved'}")
        print(f"matched_objects={found}")

        print("\nNEUTRAL GAMEPLAY COMPONENT OBJECTS")
        count = 0
        for go_id, names in sorted(components.items()):
            neutral = sorted(set(names) & SAFE_CLASSES)
            if neutral and go_id in gameobjects:
                print(f"gameobject_id={go_id} name={gameobjects[go_id]} hierarchy={hierarchy(go_id)} components={','.join(neutral)}")
                count += 1
        print(f"neutral_component_objects={count}")

if __name__ == "__main__":
    main()
