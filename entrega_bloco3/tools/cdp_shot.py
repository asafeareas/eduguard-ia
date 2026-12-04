"""Capture screenshots of the running Streamlit dashboard (and print HTML to PDF) via Edge's
DevTools protocol. Used only to build the Bloco 3 deliverables.

    python entrega_bloco3/tools/cdp_shot.py shots          # dashboard -> entrega_bloco3/img/*.png
    python entrega_bloco3/tools/cdp_shot.py pdf IN.html OUT.pdf [landscape]
"""

from __future__ import annotations

import asyncio
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from tornado.websocket import websocket_connect

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333
HERE = Path(__file__).resolve().parents[1]
BASE = "http://localhost:8501"

# (slide url, output name, wait seconds, page height)
SHOTS = [
    ("turma", "demo_turma", 9, 1500),
    ("aluno", "demo_aluno", 8, 1300),
    ("simulador", "demo_simulador", 8, 1300),
    ("resultados", "demo_resultados", 8, 1150),
    ("vazamento", "demo_vazamento", 8, 1100),
    ("responsabilidade", "demo_etica", 8, 1150),
]


class CDP:
    def __init__(self, ws):
        self.ws, self.i = ws, 0

    async def call(self, method, **params):
        self.i += 1
        my = self.i
        await self.ws.write_message(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.read_message())
            if msg.get("id") == my:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})


def start_edge():
    prof = tempfile.mkdtemp(prefix="edgecdp")
    proc = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                             f"--remote-debugging-port={PORT}", f"--user-data-dir={prof}", "about:blank"])
    for _ in range(50):
        try:
            tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json").read())
            page = next(t for t in tabs if t["type"] == "page")
            return proc, page["webSocketDebuggerUrl"]
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("Edge did not start")


async def shots():
    proc, url = start_edge()
    try:
        cdp = CDP(await websocket_connect(url, max_message_size=200 * 1024 * 1024))
        await cdp.call("Page.enable")
        for slug, name, wait, height in SHOTS:
            await cdp.call("Emulation.setDeviceMetricsOverride", width=1440, height=height,
                           deviceScaleFactor=1, mobile=False)
            await cdp.call("Page.navigate", url=f"{BASE}/{slug}")
            await asyncio.sleep(wait)
            img = await cdp.call("Page.captureScreenshot", format="png")
            (HERE / "img" / f"{name}.png").write_bytes(base64.b64decode(img["data"]))
            print("saved", name)
    finally:
        proc.kill()


async def pdf(src: str, dst: str, landscape: bool):
    proc, url = start_edge()
    try:
        cdp = CDP(await websocket_connect(url, max_message_size=200 * 1024 * 1024))
        await cdp.call("Page.enable")
        await cdp.call("Page.navigate", url=Path(src).resolve().as_uri())
        # wait until the document and every image are fully loaded (layout depends on image sizes)
        ready = "document.readyState==='complete' && [...document.images].every(i => i.complete && i.naturalWidth > 0)"
        for _ in range(100):
            await asyncio.sleep(0.3)
            res = await cdp.call("Runtime.evaluate", expression=ready, returnByValue=True)
            if res.get("result", {}).get("value"):
                break
        else:
            raise RuntimeError(f"{src}: page or images did not finish loading")
        await asyncio.sleep(0.5)
        res = await cdp.call("Page.printToPDF", printBackground=True, preferCSSPageSize=True,
                             landscape=landscape, displayHeaderFooter=False)
        Path(dst).write_bytes(base64.b64decode(res["data"]))
        print("saved", dst)
    finally:
        proc.kill()


if __name__ == "__main__":
    if sys.argv[1] == "shots":
        asyncio.run(shots())
    else:
        asyncio.run(pdf(sys.argv[2], sys.argv[3], len(sys.argv) > 4))
