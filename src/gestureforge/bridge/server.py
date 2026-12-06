"""GestureForge Gesture Service: WebSocket server on ws://localhost:8765 (see docs/contracts.md).

Run: python -m gestureforge.bridge.server --source fake    (keys 1/2/3 = Freeze/ReverseGravity/Rewind, q = quit)
"""
import argparse
import asyncio
import json
import threading
import time

from websockets.asyncio.server import broadcast, serve

HOST, PORT = "localhost", 8765
KEYS = {"1": "Freeze", "2": "ReverseGravity", "3": "Rewind"}

clients = set()
source = "fake"


def gesture_msg(name, confidence=1.0):
    return {"type": "gesture", "name": name, "confidence": confidence, "t": time.time(), "source": source}


def send(msg):
    broadcast(clients, json.dumps(msg))
    print(f"-> {len(clients)} client(s): {msg}")


async def handler(ws):
    clients.add(ws)
    print(f"client connected ({len(clients)} total)")
    try:
        await ws.send(json.dumps({"type": "status", "state": "ready", "detail": f"source={source}"}))
        async for raw in ws:
            try:
                msg = json.loads(raw)
            except ValueError:
                print(f"<- bad JSON ignored: {raw!r}")
                continue
            if msg.get("type") == "cmd":
                print(f"<- cmd action={msg.get('action')} gesture={msg.get('gesture')}")
            else:
                print(f"<- unknown message ignored: {msg}")
    finally:
        clients.discard(ws)
        print(f"client disconnected ({len(clients)} total)")


def fake_keyboard(loop, stop):
    """Blocking msvcrt reads on a daemon thread; hands results to the asyncio loop."""
    import msvcrt  # Windows only

    while True:
        ch = msvcrt.getwch().lower()
        if ch in ("q", "\x03"):  # q or Ctrl+C
            loop.call_soon_threadsafe(stop.set)
            return
        if ch in KEYS:
            loop.call_soon_threadsafe(send, gesture_msg(KEYS[ch]))


async def main(args):
    global source
    source = args.source
    if source != "fake":
        raise SystemExit(f"--source {source} isn't implemented yet (Week 3). Use --source fake.")
    stop = asyncio.Event()
    threading.Thread(target=fake_keyboard, args=(asyncio.get_running_loop(), stop), daemon=True).start()
    async with serve(handler, args.host, args.port):
        print(f"Gesture Service on ws://{args.host}:{args.port}  source={source}")
        print("Keys: 1=Freeze  2=ReverseGravity  3=Rewind  q=quit  (this window must have focus)")
        await stop.wait()
    print("bye")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", choices=["fake", "replay", "live"], default="fake")
    p.add_argument("--host", default=HOST)
    p.add_argument("--port", type=int, default=PORT)
    asyncio.run(main(p.parse_args()))
