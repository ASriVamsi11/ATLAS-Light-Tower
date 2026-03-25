# Light Tower

A web-based voting system that lets users collectively control a physical light tower installation. Users vote for light shows either **by show name** or **by mood**, and the winning vote is applied to the tower lights on a configurable interval via OSC → QLC+.

## How It Works

```
User (phone/browser)
      ↓
  Landing Page  ──→  "By Show" or "By Mood"
      ↓                     ↓
  Vote for a show      Vote by mood (maps to a show)
      ↓                     ↓
  POST /vote ←──────────────┘
      ↓
  server.py (Flask)
      ↓  (every POLL_INTERVAL_SEC)
  OSC message via UDP
      ↓
  osc_to_qlcplus.py
      ↓
  QLC+ Web API
      ↓
  Light Tower activates
```

- **Landing page** (`/`) — Choose between voting by show or by mood
- **By Show** (`/shows`) — Vote directly for a named light show (Aurora, Pulse, Ocean, Sunset, Strobe)
- **By Mood** (`/moods`) — Pick a mood (Calm, Energetic, Dreamy, Intense, Joyful) that maps to a show under the hood
- Votes are tallied in real time on the UI; the actual lights update on a poll interval (default 60s)
- Each user can only have one active vote at a time

## Available Shows

| Show   | Description                                              |
|--------|----------------------------------------------------------|
| Aurora | Soft waves of green and purple, like the northern lights |
| Pulse  | Rhythmic beats of color that move up the tower           |
| Ocean  | Deep blue waves crashing through flowing teal light      |
| Sunset | Warm oranges, pinks, and golden hues washing over the tower |
| Strobe | High-energy strobing lights with bold color flashes      |

## Mood → Show Mapping

| Mood      | Maps To | Description                          |
|-----------|---------|--------------------------------------|
| Calm      | Aurora  | Slow, soothing waves of light        |
| Energetic | Pulse   | Fast rhythmic pulses full of energy   |
| Dreamy    | Ocean   | Gentle, flowing colors like a daydream|
| Intense   | Strobe  | Bold, powerful beats of light         |
| Joyful    | Sunset  | Bright, warm, uplifting patterns      |

Shows and mood mappings are configured in `config.py`.

## Project Structure

```
ATLAS-Light-Tower/
├── server.py              # Flask backend (vote API + page routes)
├── config.py              # Show definitions + mood-to-show mapping
├── osc_to_qlcplus.py      # OSC → QLC+ WebSocket bridge
├── poll_winner.py         # Cloud poller (optional, for remote deploys)
├── generate_qxw.py        # QLC+ workspace generator script
├── ATLAS_Light_Tower.qxw  # Ready-to-open QLC+ workspace (8 fixtures, 5 shows)
├── QLC_SETUP_GUIDE.md     # Step-by-step guide for manual QLC+ setup
├── requirements.txt       # Python dependencies
├── templates/
│   ├── landing.html       # Landing page
│   ├── shows.html         # Vote by show (dynamic, loads from /api/shows)
│   └── moods.html         # Vote by mood
├── static/
│   └── styles.css         # Shared stylesheet
├── Dockerfile             # Container build
└── index.html             # Legacy (redirects to /shows)
```

## Running Locally (without Docker)

### Prerequisites

- Python 3.10+
- pip

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the vote server

```bash
python server.py
```

The server starts on `http://localhost:5001`. Open it in your browser to see the landing page.

### Environment variables (all optional)

| Variable           | Default       | Description                              |
|--------------------|---------------|------------------------------------------|
| `PORT`             | `5001`        | Server port                              |
| `QLC_OSC_HOST`     | `127.0.0.1`  | IP of the machine running QLC+           |
| `QLC_OSC_PORT`     | `7700`        | QLC+ OSC input port                      |
| `POLL_INTERVAL_SEC`| `60`          | How often (seconds) the winner is applied to the lights |

Example with custom settings:

```bash
PORT=8080 POLL_INTERVAL_SEC=30 python server.py
```

### 3. (Optional) Connect to QLC+ for actual light control

If you have QLC+ installed and want to control real lights:

```bash
# Terminal 1: Start QLC+ with web interface
qlcplus --web

# Terminal 2: Start the OSC → QLC+ bridge
export QLC_FUNCTION_IDS=4,9,14,19,24
python osc_to_qlcplus.py

# Terminal 3: Start the vote server pointing to the bridge
QLC_OSC_HOST=127.0.0.1 QLC_OSC_PORT=7701 python server.py
```

Bridge environment variables:

| Variable           | Default       | Description                              |
|--------------------|---------------|------------------------------------------|
| `QLC_FUNCTION_IDS` | `4,9,14,19,24`| Comma-separated QLC+ function IDs per show (Aurora, Pulse, Ocean, Sunset, Strobe) |
| `QLC_WEB_HOST`     | `127.0.0.1`  | QLC+ Web API host                        |
| `QLC_WEB_PORT`     | `9999`        | QLC+ Web API port                        |
| `OSC_LISTEN_PORT`  | `7701`        | Port the bridge listens on for OSC       |

Without QLC+, the app works fine for voting — OSC messages are simply skipped.

### QLC+ Workspace

A pre-built QLC+ workspace (`ATLAS_Light_Tower.qxw`) is included with 8 fixtures and 5 shows pre-configured. Open it directly in QLC+ v4.

To regenerate or customize the workspace:

```bash
python generate_qxw.py                       # default output
python generate_qxw.py -o custom_name.qxw    # custom filename
```

Edit the fixture list and scene values at the top of `generate_qxw.py` to match your hardware. See `QLC_SETUP_GUIDE.md` for a step-by-step manual setup guide.

## Running with Docker

```bash
docker build -t light-tower .
docker run -p 5001:5001 light-tower
```

With custom settings:

```bash
docker run -p 8080:8080 -e PORT=8080 -e POLL_INTERVAL_SEC=30 light-tower
```

## Deploying to a Cloud Platform

The included `Procfile` works with Railway, Render, and Heroku-style platforms. Push the repo and set the `PORT` environment variable if required by the platform.

For remote deployments where QLC+ runs on a separate local machine, use the cloud poller:

```bash
# On the machine with QLC+ (not the cloud server)
python poll_winner.py https://your-app-url.railway.app --interval 3
```

This polls the cloud vote API and sends OSC to the local QLC+ instance.

## API Endpoints

| Endpoint       | Method | Description                          |
|----------------|--------|--------------------------------------|
| `/`            | GET    | Landing page                         |
| `/shows`       | GET    | Vote by show page                    |
| `/moods`       | GET    | Vote by mood page                    |
| `/votes`       | GET    | Current vote counts + status         |
| `/vote`        | POST   | Cast a vote (`{"show": "aurora"}`)   |
| `/unvote`      | POST   | Remove a vote (`{"show": "aurora"}`) |
| `/api/moods`   | GET    | Mood configuration (JSON)            |
| `/api/shows`   | GET    | Show configuration (JSON)            |

## Adding New Shows or Moods

Edit `config.py`:

```python
# Add a new show
SHOWS["ocean"] = {
    "name": "Ocean",
    "description": "Deep blue waves crashing against the shore.",
    "color": "blue",
    "osc_path": "/lighttower/ocean/3",
}

# Add a new mood (or remap an existing one)
MOODS["peaceful"] = {
    "label": "Peaceful",
    "emoji": "🕊️",
    "description": "Quiet, meditative light.",
    "color": "teal",
    "show_id": "ocean",
}
```

New shows also need a corresponding QLC+ function configured in the bridge (`QLC_FUNCTION_IDS`).

## Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **Frontend**: Vanilla HTML/CSS/JS (no build step)
- **Fonts**: Google Fonts (Outfit)
- **Light Control**: python-osc → QLC+ Web API
- **Production Server**: gunicorn
