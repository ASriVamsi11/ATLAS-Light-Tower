"""
Centralized configuration for Light Tower shows and moods.
Imported by server.py and poll_winner.py.
"""

SHOWS = {
    "aurora": {
        "name": "Aurora",
        "description": "Soft waves of green and purple, like the northern lights.",
        "color": "pink",
        "osc_path": "/lighttower/aurora/1",
    },
    "pulse": {
        "name": "Pulse",
        "description": "Rhythmic beats of color that move up the tower.",
        "color": "purple",
        "osc_path": "/lighttower/pulse/2",
    },
}

MOODS = {
    "calm": {
        "label": "Calm",
        "emoji": "\U0001f30a",
        "description": "Slow, soothing waves of light.",
        "color": "teal",
        "show_id": "aurora",
    },
    "energetic": {
        "label": "Energetic",
        "emoji": "\u26a1",
        "description": "Fast rhythmic pulses full of energy.",
        "color": "orange",
        "show_id": "pulse",
    },
    "dreamy": {
        "label": "Dreamy",
        "emoji": "\u2728",
        "description": "Gentle, flowing colors like a daydream.",
        "color": "purple",
        "show_id": "aurora",
    },
    "intense": {
        "label": "Intense",
        "emoji": "\U0001f525",
        "description": "Bold, powerful beats of light.",
        "color": "pink",
        "show_id": "pulse",
    },
    "joyful": {
        "label": "Joyful",
        "emoji": "\U0001f308",
        "description": "Bright, warm, uplifting patterns.",
        "color": "blue",
        "show_id": "aurora",
    },
}

SHOW_IDS = list(SHOWS.keys())
