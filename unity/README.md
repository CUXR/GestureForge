# Unity client

Week 1 demo: a key pressed in Python freezes a spinning cube in Unity.

- **Editor:** Unity 6000.6.11f1 (use this exact version)
- **Packages:** URP, XR Interaction Toolkit 3.6.1, OpenXR (versions are in `Packages/`)
- **Headset:** not chosen yet; the demo runs in the Editor without one

Keep project-owned scenes, scripts, and prefabs under `Assets/GestureForge/`, with their
`.meta` files. Git ignores everything else in `Assets/`.

## Setup

The room comes from Unity's free Escape Room sample. This repo is public and the sample is
licensed per person, so it is not committed. Everyone imports their own copy.

> These steps have not been tested on a fresh checkout yet. Please report problems.

1. Add [The Escape Room sample](https://assetstore.unity.com/packages/templates/packs/the-escape-room-3d-vr-sample-project-163264)
   to your Unity account.
2. In Unity Hub, choose **Add > Add project from disk** and pick this `unity/` folder. If
   Unity offers Safe Mode because of compile errors, choose **Ignore**.
3. In **Window > Package Manager > My Assets**, download and import the sample.
4. If Unity asks for TextMesh Pro, choose **Import TMP Essentials**.
5. Close Unity, then run these from the repo root. Importing the sample can overwrite the
   project settings and adds two Unity 6.6 errors:

   ```
   git restore unity/ProjectSettings unity/Packages
   python scripts/fix_escape_room.py
   ```

   Repeat this step whenever you re-import the sample.
6. Reopen the project and open `Assets/VR Beginner/Scenes/Final/EscapeRoom.unity`.

## Scene objects

The scene belongs to the sample, so add these yourself (a prefab will replace this step):

1. Create an empty object **at the scene root** and add `GestureBus`. Keep it outside
   `TeleportAnchors`: the sample disables that group at startup, which also disables
   keyboard input and the service connection on any children. If you already placed
   `GestureBus` there, exit Play Mode, close Unity, and run `python scripts/fix_escape_room.py`
   from the repo root to move it to the scene root. The script also disables Dynamic
   Batching in both URP assets and fixes the sample's obsolete editor API.
2. Create a cube as a child of **XR Origin (VR) > Camera Offset > Main Camera**, at position
   (0, 0, 2) and scale 0.3. Add `FreezeTarget`.
3. Create a **UI > Text - TextMeshPro** object and add `GestureHUD`.

## Run

From the repo root (Windows):

```
python -m venv .venv
.venv\Scripts\pip install -e .
.venv\Scripts\python -m gestureforge.bridge.server --source fake
```

Press Play in Unity, then press 1 in the terminal. The cube stops for 3 seconds and the HUD
shows `Freeze 1.00 fake`. Keys 2 and 3 send ReverseGravity and Rewind, which have no effect yet.

The fake source reads keys through a Windows-only module. On a Mac, press 1 in Unity's Game
view instead; the HUD then shows the source as `keyboard`.

Messages are described in [contracts.md](../docs/contracts.md). Without a headset, the camera
stays still and OpenXR logs that no runtime is available. Both are expected.
