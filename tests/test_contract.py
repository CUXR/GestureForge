"""Self-check: start the server, connect a client, push a fake gesture through, check it matches docs/contracts.md.

Run: python tests/test_contract.py   (prints PASS or raises AssertionError)
"""
import asyncio
import json
import time

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve

from gestureforge.bridge import server


def check_gesture(m, name):
    assert set(m) == {"type", "name", "confidence", "t", "source"}, m
    assert m["type"] == "gesture" and m["name"] == name, m
    assert isinstance(m["confidence"], float) and 0.0 <= m["confidence"] <= 1.0, m
    assert isinstance(m["t"], float) and abs(m["t"] - time.time()) < 5, m
    assert m["source"] in ("live", "replay", "fake"), m


async def run():
    async with serve(server.handler, "127.0.0.1", 0) as srv:  # port 0 = any free port
        port = srv.sockets[0].getsockname()[1]
        async with connect(f"ws://127.0.0.1:{port}") as ws:
            status = json.loads(await asyncio.wait_for(ws.recv(), 2))
            assert status == {"type": "status", "state": "ready", "detail": "source=fake"}, status

            for key, name in server.KEYS.items():  # same path a keypress takes
                server.send(server.gesture_msg(name))
                g = json.loads(await asyncio.wait_for(ws.recv(), 2))
                check_gesture(g, name)
                assert g["source"] == "fake" and g["confidence"] == 1.0, g

            # Unity -> service: server must log cmds and survive garbage
            await ws.send(json.dumps({"type": "cmd", "action": "record", "gesture": "Freeze"}))
            await ws.send("not json")
            await ws.ping()  # round-trip proves the server is still alive after both


def test_contract():
    asyncio.run(run())


if __name__ == "__main__":
    test_contract()
    print("PASS")
