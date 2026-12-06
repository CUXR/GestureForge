# GestureForge message contracts (proposed)

Implemented by `src/gestureforge/bridge/server.py` and `unity/Assets/GestureForge/Scripts/GestureBus.cs`.

**Open question:** `name` currently carries the power (`Freeze`). [architecture.md](architecture.md) and
issue #5 call for sending the wearer's gesture ID and mapping it to a power in Unity. Settle this before
the recognizer is connected.

Changing anything here needs both the Unity and the Gesture Service owners to agree.
All messages are UTF-8 JSON text frames. Receivers ignore unknown fields and log and skip unknown `type`s.

Times: `t` is Unix time in seconds (float), taken by the sender (`time.time()` in Python).

## Gesture Service → Unity (`ws://localhost:8765`)

```json
{"type":"gesture","name":"Freeze","confidence":1.0,"t":1763560000.123,"source":"fake"}
```
- `name`: exactly one of `Freeze`, `ReverseGravity`, `Rewind` (case-sensitive).
- `confidence`: float in [0.0, 1.0]. The fake source always sends 1.0.
- `source`: `live` | `replay` | `fake`. Unity shows it on screen at all times. Unity's own keyboard fallback uses `keyboard`, which never goes over the wire.

```json
{"type":"status","state":"ready","detail":"source=fake"}
```
- `state`: `recording` | `training` | `ready` | `disconnected`. The service sends `ready` as soon as a client connects.
- `detail`: free text for humans.

```json
{"type":"calib","gesture":"Freeze","count":12,"target":15}
```
- Recording progress for one gesture: `count` reps recorded so far, `target` reps wanted.

```json
{"type":"eval","per_gesture":{"Freeze":0.93,"ReverseGravity":0.88,"Rewind":0.90},"confusion":[[14,1,0,0],[0,13,2,0],[0,1,14,0],[1,0,0,29]]}
```
- `per_gesture`: held-out accuracy per gesture, 0–1.
- `confusion`: square int matrix; rows = true class, columns = predicted class. Class order is
  `Freeze, ReverseGravity, Rewind, Rest`.
- Note: Unity's `JsonUtility` can't parse dictionaries or nested arrays; Unity will need a different parser for `eval` (Week 3).

## Unity → Gesture Service

```json
{"type":"cmd","action":"record","gesture":"Freeze"}
```
- `action`: `record` | `train` | `test` | `delete_last` | `reset_gesture`.
- `gesture`: a gesture name, or `""` when the action doesn't need one (e.g. `train`).

## Band Bridge → Gesture Service (teammate's program; documented only)

Transport: localhost WebSocket or UDP, bridge's choice. First message is a header, then one frame per sample (or batch):

```json
{"type":"header","fs":200,"channels":8}
{"t":1763560000.005,"seq":1042,"emg":[0.1,0.2,0.0,-0.1,0.3,0.0,0.1,0.2],"imu":[0.0,0.0,9.8]}
```
- `fs`: sample rate in Hz (fixed for the session). `channels`: always 8.
- `seq`: increases by 1 per frame, so the service can detect dropped packets.
- `emg`: 8 floats, raw (unscaled). `imu`: optional.
- The bridge is read-only: no enroll / reset / re-pair of the band without lead approval.

## Recording files

One session = one folder under `data/raw/` (git-ignored; never commit or publish recordings):

- `session.npz`
  - `emg`: float array `[N, 8]`
  - `t`: float array `[N]` (Unix seconds)
  - `seg_start`, `seg_end`: float arrays `[M]` (Unix seconds), `seg_name`: string array `[M]`.
    Each label segment is (start, end, name); `name` is a gesture name or `Rest`.
- `meta.json`: `{"fs": 200, "user": "U03", "date": "2026-11-19"}`. `user` is an anonymized code, never a real name.
