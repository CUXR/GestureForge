"""Regression checks for the scene repair; no Unity install or sample required."""
import importlib.util
from pathlib import Path
import unittest

script = Path(__file__).resolve().parents[1] / "scripts/fix_escape_room.py"
spec = importlib.util.spec_from_file_location("fix_escape_room", script)
repair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repair)

SCENE = b"""%YAML 1.1
--- !u!1 &10
GameObject:
  m_Name: GestureBus
--- !u!4 &11
Transform:
  m_GameObject: {fileID: 10}
  m_Children: []
  m_Father: {fileID: 22}
--- !u!4 &22
Transform:
  m_GameObject: {fileID: 20}
  m_Children:
  - {fileID: 33}
  - {fileID: 11}
  m_Father: {fileID: 0}
--- !u!1660057539 &99
SceneRoots:
  m_ObjectHideFlags: 0
  m_Roots:
  - {fileID: 22}
"""


class SceneRepairTests(unittest.TestCase):
    def test_reparents_bus_and_preserves_other_children(self):
        result = repair.fix_gesture_bus_parent(SCENE)
        self.assertIn(b"  m_Children: []\n  m_Father: {fileID: 0}\n", result)
        self.assertIn(b"  m_Children:\n  - {fileID: 33}\n  m_Father:", result)
        self.assertIn(b"  m_Roots:\n  - {fileID: 11}\n  - {fileID: 22}\n", result)
        self.assertEqual(result.count(b"  - {fileID: 11}\n"), 1)
        self.assertEqual(repair.fix_gesture_bus_parent(result), result)

    def test_scene_without_bus_is_unchanged(self):
        data = SCENE.replace(b"m_Name: GestureBus", b"m_Name: OtherObject")
        self.assertEqual(repair.fix_gesture_bus_parent(data), data)

    def test_preserves_windows_line_endings(self):
        self.assertEqual(repair.fix_gesture_bus_parent(SCENE.replace(b"\n", b"\r\n")),
                         repair.fix_gesture_bus_parent(SCENE).replace(b"\n", b"\r\n"))

    def test_only_child_leaves_valid_empty_list(self):
        result = repair.fix_gesture_bus_parent(SCENE.replace(b"  - {fileID: 33}\n", b""))
        self.assertIn(b"  m_GameObject: {fileID: 20}\n  m_Children: []\n  m_Father:", result)

    def test_inconsistent_scene_is_rejected(self):
        with self.assertRaises(ValueError):
            repair.fix_gesture_bus_parent(SCENE.replace(b"  - {fileID: 11}\n", b""))


if __name__ == "__main__":
    unittest.main()
