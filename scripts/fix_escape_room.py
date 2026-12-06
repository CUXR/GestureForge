"""Patch the imported Escape Room sample so it works in Unity 6.6. Safe to run more than once.

Run after every import of the sample: python scripts/fix_escape_room.py
"""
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


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT)
