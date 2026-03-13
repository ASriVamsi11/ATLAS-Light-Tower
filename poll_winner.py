#!/usr/bin/env python3
"""
Poller for cloud-deployed vote server: run this on the machine with QLC+.
Polls the public vote API and sends OSC to local QLC+ when the winner changes.

Usage:
  python3 poll_winner.py https://your-vote-app.railway.app
  python3 poll_winner.py https://your-vote-app.railway.app  --interval 3
"""
import argparse
import sys
import time

try:
    import requests
except ImportError:
    print("Install: pip install requests")
    sys.exit(1)
try:
    from pythonosc import udp_client
except ImportError:
    print("Install: pip install python-osc")
    sys.exit(1)

# Must match server.py
SHOW_IDS = ["aurora", "pulse"]
SHOW_OSC_PATHS = ["/lighttower/aurora/1", "/lighttower/pulse/2"]
OSC_PORT = 7700


def main():
    parser = argparse.ArgumentParser(description="Poll vote server and send OSC to local QLC+")
    parser.add_argument("base_url", help="Base URL of the vote app, e.g. https://xxx.railway.app")
    parser.add_argument("--interval", type=float, default=2.0, help="Poll interval in seconds")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    votes_url = f"{base}/votes"

    osc = udp_client.SimpleUDPClient("127.0.0.1", OSC_PORT)
    last_winner = None
    print(f"Polling {votes_url} every {args.interval}s, sending OSC to 127.0.0.1:{OSC_PORT}")
    print("Ctrl+C to stop.")

    while True:
        try:
            r = requests.get(votes_url, timeout=5)
            r.raise_for_status()
            data = r.json()
            winner = data.get("winner")
            if winner != last_winner:
                last_winner = winner
                if winner and winner in SHOW_IDS:
                    idx = SHOW_IDS.index(winner)
                    path = SHOW_OSC_PATHS[idx]
                    osc.send_message(path, 1)
                    print(f"Winner changed -> {winner}  OSC sent: {path}")
                else:
                    print(f"Winner changed -> {winner}  (no OSC)")
        except requests.RequestException as e:
            print(f"Poll error: {e}")
        except KeyboardInterrupt:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
