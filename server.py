"""
Light Tower Vote → OSC Bridge

Collects votes from the website and sends OSC to QLC+ to start the show
with the most votes. QLC+ controls the Atlas light tower (4 RGB + strobe).

The winning show is applied to the lights every POLL_INTERVAL_SEC seconds
(default 60), not on every vote. The website still shows the current leader
in real time; only the actual show on the tower updates on the interval.

Run: python server.py
Set POLL_INTERVAL_SEC=60 (default) or e.g. 30 for 30-second intervals.
"""

import os
import threading
import time
from flask import Flask, request, jsonify, render_template, redirect
from flask_cors import CORS
from config import SHOWS, MOODS, SHOW_IDS

try:
    from pythonosc import udp_client
except ImportError:
    udp_client = None

# --- Config (change for your setup) ---
OSC_HOST = os.environ.get("QLC_OSC_HOST", "127.0.0.1")  # QLC+ machine (this PC = 127.0.0.1)
OSC_PORT = int(os.environ.get("QLC_OSC_PORT", "7700"))   # QLC+ OSC input port (default Universe 1 = 7700)
# How often to apply the top vote to the lights (seconds). Only the winner at each interval is sent.
POLL_INTERVAL_SEC = int(os.environ.get("POLL_INTERVAL_SEC", "60"))

app = Flask(__name__, static_folder="static", static_url_path="/static", template_folder="templates")
CORS(app)

# In-memory vote counts (reset on server restart)
votes = {s: 0 for s in SHOW_IDS}
# Winner we last sent to the lights (updated only every POLL_INTERVAL_SEC)
applied_winner = None
# Unix time (seconds) when the next poll will run; used for countdown on the UI
next_apply_at = None
osc_client = None

if udp_client:
    try:
        osc_client = udp_client.SimpleUDPClient(OSC_HOST, OSC_PORT)
    except Exception as e:
        print(f"OSC client init warning: {e}")


def get_winner():
    """Return show id with highest votes, or None if tie/all zero."""
    best = None
    best_count = -1
    for show_id in SHOW_IDS:
        if votes[show_id] > best_count:
            best_count = votes[show_id]
            best = show_id
    return best if best_count > 0 else None


def send_osc_for_show(show_id: str):
    """
    Send OSC to QLC+ to start the given show.
    Sends one path per show (with unique number) so QLC+ hashes each to a different channel number.
    """
    if not osc_client:
        return
    try:
        path = SHOWS[show_id]["osc_path"]
        osc_client.send_message(path, 1.0)  # float 1.0 = "press" (some QLC+ setups need float not int)
        print(f"OSC sent: {path} ({show_id})")
    except Exception as e:
        print(f"OSC send error: {e}")


def _apply_winner_loop():
    """Background thread: every POLL_INTERVAL_SEC, send the current top vote to the lights."""
    global applied_winner, next_apply_at
    next_apply_at = time.time() + POLL_INTERVAL_SEC
    while True:
        time.sleep(POLL_INTERVAL_SEC)
        winner = get_winner()
        if winner != applied_winner:
            applied_winner = winner
            if winner:
                send_osc_for_show(winner)
                print(f"[{POLL_INTERVAL_SEC}s poll] Applied winner: {winner}")
            else:
                print(f"[{POLL_INTERVAL_SEC}s poll] No votes — no show sent")
        next_apply_at = time.time() + POLL_INTERVAL_SEC


# --- Page routes ---

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/shows")
def shows_page():
    return render_template("shows.html")


@app.route("/moods")
def moods_page():
    return render_template("moods.html")


@app.route("/index.html")
def old_index_redirect():
    return redirect("/shows")


# --- API routes ---

def _votes_response():
    """JSON for /votes and for vote/unvote responses: votes, winner (leading), playing (on tower), countdown."""
    return jsonify({
        "votes": dict(votes),
        "winner": get_winner(),
        "playing": applied_winner,
        "next_apply_at": next_apply_at,
        "poll_interval_sec": POLL_INTERVAL_SEC,
    })


@app.route("/vote", methods=["POST", "OPTIONS"])
def vote():
    if request.method == "OPTIONS":
        return "", 204
    data = request.get_json() or {}
    show_id = (data.get("show") or "").strip().lower()
    if show_id not in SHOW_IDS:
        return jsonify({"error": "invalid show"}), 400
    votes[show_id] = votes[show_id] + 1
    return _votes_response()


@app.route("/unvote", methods=["POST", "OPTIONS"])
def unvote():
    if request.method == "OPTIONS":
        return "", 204
    data = request.get_json() or {}
    show_id = (data.get("show") or "").strip().lower()
    if show_id not in SHOW_IDS:
        return jsonify({"error": "invalid show"}), 400
    votes[show_id] = max(0, votes[show_id] - 1)
    return _votes_response()


@app.route("/votes")
def get_votes():
    return _votes_response()


@app.route("/api/moods")
def moods_config():
    return jsonify({"moods": MOODS})


@app.route("/api/shows")
def shows_config():
    return jsonify({"shows": SHOWS})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))  # 5001 default (macOS often uses 5000 for AirPlay)
    print(f"Light Tower vote server: http://0.0.0.0:{port}")
    print(f"OSC target: {OSC_HOST}:{OSC_PORT} (set QLC_OSC_HOST, QLC_OSC_PORT to change)")
    print(f"Top vote applied every {POLL_INTERVAL_SEC} s (set POLL_INTERVAL_SEC to change)")
    if OSC_HOST == "127.0.0.1":
        print("  → 127.0.0.1 = this machine only. If QLC+ is on another PC (e.g. VNC), set QLC_OSC_HOST to that PC's IP.")
    t = threading.Thread(target=_apply_winner_loop, daemon=True)
    t.start()
    app.run(host="0.0.0.0", port=port, debug=True)
