#!/usr/bin/env python3
"""Diagnose Unity MonoBehaviour parsing without dumping gameplay-specific fields."""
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


def get_size(obj):
    for name in ("byte_size", "size"):
        value = getattr(obj, name, None)
        if isinstance(value, int):
            return value
    try:
        return len(obj.get_raw_data())
    except Exception:
        return None


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: diagnose_unity_monobehaviour.py <game.zip>")
    with zipfile.ZipFile(sys.argv[1]) as z, tempfile.TemporaryDirectory(prefix="unity-diag-") as temp:
        safe_extract(z, Path(temp))
        env = UnityPy.load(temp)
        print("UNITYPY MONOBEHAVIOUR PARSER DIAGNOSTIC")
        print(f"unitypy_version={getattr(UnityPy, '__version__', 'unknown')}")
        print(f"environment_files={len(getattr(env, 'files', {}))}")
        counts = {}
        examples = []
        examples_per_file = {}
        for obj in env.objects:
            if obj.type.name != "MonoBehaviour":
                continue
            key = str(getattr(getattr(obj, "assets_file", None), "name", "<unknown>"))
            counts[key] = counts.get(key, 0) + 1
            if examples_per_file.get(key, 0) < 5:
                examples_per_file[key] = examples_per_file.get(key, 0) + 1
                try:
                    data = obj.read()
                    result = f"read_ok fields={len(getattr(data, '__dict__', {}))}"
                    script = getattr(data, "m_Script", None)
                    script_ref = f"file_id={getattr(script, 'file_id', '?')},path_id={getattr(script, 'path_id', '?')}" if script is not None else "none"
                except Exception as exc:
                    result = f"read_error={type(exc).__name__}: {exc}"
                    script_ref = "unavailable"
                raw_len = get_size(obj)
                reader_methods = [m for m in dir(obj) if any(s in m.lower() for s in ("read", "raw", "tree", "type"))]
                tt = getattr(obj, "typetree", None)
                if tt is None:
                    tt = getattr(obj, "type_tree", None)
                tt_desc = type(tt).__name__ if tt is not None else "none"
                tt_count = len(tt) if isinstance(tt, (list, tuple)) else "n/a"
                tree_result = "not_tried"
                try:
                    tree = obj.read_typetree()
                    tree_result = f"ok:{type(tree).__name__}:{len(tree) if hasattr(tree, '__len__') else 'n/a'}"
                except Exception as exc:
                    tree_result = f"error:{type(exc).__name__}:{exc}"
                examples.append((key, obj.path_id, raw_len, tt_desc, tt_count, result, script_ref, tree_result, ",".join(reader_methods)))
        print(f"monobehaviour_total={sum(counts.values())}")
        for name, count in sorted(counts.items()):
            print(f"file={name} count={count}")
        for name, path_id, raw_len, tt_desc, tt_count, result, script_ref, tree_result, methods in examples:
            print(f"\nOBJECT file={name} path_id={path_id} raw_size={raw_len} typetree={tt_desc} typetree_count={tt_count}")
            print(f"  read={result}")
            print(f"  script_ref={script_ref}")
            print(f"  read_typetree={tree_result}")
            print(f"  methods={methods}")


if __name__ == "__main__":
    main()
