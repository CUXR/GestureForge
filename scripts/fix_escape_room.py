"""Patch the imported Escape Room sample so it works in Unity 6.6. Safe to run more than once.

Run after every import of the sample: python scripts/fix_escape_room.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "unity"
BATCHING = [(b"m_SupportsDynamicBatching: 1", b"m_SupportsDynamicBatching: 0")]
FIXES = {
    # Unity 6.6 replaced int instance IDs with EntityId.
    "Scripts/Editor/CCDatabaseEditor.cs": [
        (b"HandleDblClick(int instanceID, int line)", b"HandleDblClick(EntityId entityId, int line)"),
        (b"EditorUtility.InstanceIDToObject(instanceID)", b"EditorUtility.EntityIdToObject(entityId)"),
    ],
    # Dynamic Batching was removed; leaving it on logs an error.
    "Data/UniversalRenderPipelineAssetDesktop.asset": BATCHING,
    "Data/UniversalRenderPipelineAssetMobile.asset": BATCHING,
}


def fix_gesture_bus_parent(data):
    """Keep GestureBus active when the sample hides its teleport anchors.

    Scenes without a GestureBus, and buses already at the root, are unchanged.
    Read IDs from the scene because each teammate creates their own objects.
    """
    blocks = re.split(rb"(?=^--- !u!)", data, flags=re.MULTILINE)
    for obj in blocks:
        if not re.search(rb"^  m_Name: GestureBus\r?$", obj, re.MULTILINE):
            continue
        header = re.match(rb"--- !u!1 &(\d+)\r?\n", obj)
        if header is None:
            continue
        game_object = header[1]
        for index, transform in enumerate(blocks):
            header = re.match(rb"--- !u!4 &(\d+)\r?\n", transform)
            if header is None or b"  m_GameObject: {fileID: " + game_object + b"}" not in transform:
                continue
            transform_id = header[1]
            parent = re.search(rb"^  m_Father: \{fileID: (\d+)\}", transform, re.MULTILINE)
            if parent is None:
                raise ValueError("GestureBus transform has no parent field")
            if parent[1] == b"0":
                break
            parent_index = next((i for i, block in enumerate(blocks)
                                 if block.startswith(b"--- !u!4 &" + parent[1] + b"\n")
                                 or block.startswith(b"--- !u!4 &" + parent[1] + b"\r\n")), None)
            roots_index = next((i for i, block in enumerate(blocks)
                                if block.startswith(b"--- !u!1660057539 &")), None)
            if parent_index is None or roots_index is None:
                raise ValueError("GestureBus parent or SceneRoots block not found")
            newline = b"\r\n" if b"\r\n" in transform else b"\n"
            child = b"  - {fileID: " + transform_id + b"}" + newline
            if blocks[parent_index].count(child) != 1:
                raise ValueError("GestureBus not listed once in its parent's children")
            blocks[parent_index] = blocks[parent_index].replace(child, b"")
            blocks[parent_index] = blocks[parent_index].replace(b"  m_Children:" + newline + b"  m_Father:",
                                                                b"  m_Children: []" + newline + b"  m_Father:")
            roots = blocks[roots_index]
            marker = b"  m_Roots:" + newline
            if roots.count(marker) != 1 or child in roots:
                raise ValueError("Unexpected SceneRoots list")
            blocks[roots_index] = roots.replace(marker, marker + child)
            blocks[index] = transform[:parent.start(1)] + b"0" + transform[parent.end(1):]
            break
    return b"".join(blocks)


def main(unity):
    sample = Path(unity) / "Assets" / "VR Beginner"
    if not sample.is_dir():
        sys.exit(f"Sample not found at {sample}. Import it in Unity first (see unity/README.md).")
    for name, pairs in FIXES.items():
        path = sample / name
        before = data = path.read_bytes()
        for old, new in pairs:
            if old not in data and new not in data:
                sys.exit(f"{name}: expected text not found; the sample version may have changed.")
            data = data.replace(old, new)
        if data != before:
            path.write_bytes(data)
        print(f"{'fixed' if data != before else 'already ok'}: {name}")

    scene = sample / "Scenes/Final/EscapeRoom.unity"
    if scene.exists():
        before = scene.read_bytes()
        data = fix_gesture_bus_parent(before)
        if data != before:
            scene.write_bytes(data)
        print(f"{'fixed' if data != before else 'already ok / no GestureBus'}: GestureBus scene parent")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT)
