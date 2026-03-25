#!/usr/bin/env python3
"""
OSC → QLC+ Web API bridge for the light tower vote.

Listens for OSC on port 7701. When it receives a vote-show message (any of the five
paths the vote server sends), it tells QLC+ to start the matching function via the
Web API. No need to fight QLC+ channel number collisions.

Requirements:
  - QLC+ running with Web interface:  qlcplus --web  (or  qlcplus -w )
  - Set the 5 function IDs below (or via env QLC_FUNCTION_IDS=id0,id1,id2,id3,id4)

Usage:
  python3 osc_to_qlcplus.py

Then run the vote server with OSC sent to this script instead of QLC+:
  QLC_OSC_PORT=7701 python3 server.py
"""

import os
import sys
from typing import Optional

# --- Set your 5 QLC+ function IDs here (Aurora, Pulse, Ocean, Sunset, Strobe) ---
# Get them from QLC+: start QLC+ with --web, open http://localhost:9999, use getFunctionsList.
# Or set via env:  QLC_FUNCTION_IDS=10,11,12,13,14  (comma-separated, no spaces)
_IDS = os.environ.get("QLC_FUNCTION_IDS", "")
if _IDS:
    FUNCTION_IDS = [int(x.strip()) for x in _IDS.split(",")]
else:
    FUNCTION_IDS = [4, 9, 14, 19, 24]  # Default IDs matching ATLAS_Light_Tower.qxw

QLC_WEB_HOST = os.environ.get("QLC_WEB_HOST", "127.0.0.1")
QLC_WEB_PORT = int(os.environ.get("QLC_WEB_PORT", "9999"))
OSC_LISTEN_PORT = int(os.environ.get("OSC_LISTEN_PORT", "7701"))

# Paths the vote server sends -> show index 0-4
PATH_TO_INDEX = {
    "/lighttower/aurora/1": 0,
    "/lighttower/pulse/2": 1,
    "/lighttower/ocean/3": 2,
    "/lighttower/sunset/4": 3,
    "/lighttower/strobe/5": 4,
}
# Also support single path + value in case we change the server later
PATH_SINGLE = "/lighttower/show"


def get_show_index(path: str, *args) -> Optional[int]:
    if path == PATH_SINGLE and args and len(args) >= 1:
        try:
            idx = int(args[0])
            if 0 <= idx <= 4:
                return idx
        except (ValueError, TypeError):
            pass
    return PATH_TO_INDEX.get(path)


def start_qlc_function(index: int) -> None:
    if index < 0 or index >= len(FUNCTION_IDS):
        return
    fid = FUNCTION_IDS[index]
    if fid < 0:
        print(f"[skip] No function ID set for index {index}")
        return
    try:
        import websocket
    except ImportError:
        print("Install websocket-client:  pip3 install websocket-client")
        return
    # QLC+ Web API uses a websocket endpoint at /qlcplusWS on port 9999
    url = f"ws://{QLC_WEB_HOST}:{QLC_WEB_PORT}/qlcplusWS"
    msg = f"QLC+API|setFunctionStatus|{fid}|1"
    try:
        ws = websocket.create_connection(url, timeout=2)
        ws.send(msg)
        ws.close()
        print(f"QLC+ function {fid} started (show index {index})")
    except Exception as e:
        print(f"QLC+ Web API error: {e}")


def handle_osc(path: str, *args) -> None:
    index = get_show_index(path, *args)
    if index is not None:
        start_qlc_function(index)


def main():
    try:
        from pythonosc.dispatcher import Dispatcher
        from pythonosc.osc_server import BlockingOSCUDPServer
    except ImportError:
        print("Install python-osc:  pip3 install python-osc")
        sys.exit(1)

    dispatcher = Dispatcher()
    dispatcher.set_default_handler(handle_osc)

    server = BlockingOSCUDPServer(("0.0.0.0", OSC_LISTEN_PORT), dispatcher)
    print(f"OSC→QLC+ bridge listening on UDP port {OSC_LISTEN_PORT}")
    print(f"QLC+ Web API: {QLC_WEB_HOST}:{QLC_WEB_PORT}")
    print(f"Function IDs: {FUNCTION_IDS}")
    print("Run the vote server with:  QLC_OSC_PORT=7701 python3 server.py")
    print("Press Ctrl+C to stop.\n")
    server.serve_forever()


if __name__ == "__main__":
    main()
