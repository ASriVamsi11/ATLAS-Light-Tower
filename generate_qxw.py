#!/usr/bin/env python3
"""
QLC+ v4 Workspace Generator for ATLAS Light Tower
===================================================

Generates a .qxw (QLC+ workspace) file containing:
  - 8 fixture definitions with DMX addresses
  - 20 scenes (4 per show) with channel values for each fixture
  - 5 chasers (one per show/mood) that cycle through their scenes
  - A virtual console with buttons for each show

Usage:
  python3 generate_qxw.py                         # writes ATLAS_Light_Tower.qxw
  python3 generate_qxw.py -o my_workspace.qxw     # custom output filename

QLC+ Concepts for Beginners:
  - Universe:  A DMX universe is a "bus" carrying 512 channels of data.
  - Fixture:   A physical light (e.g., an RGB PAR can, a laser, a moving head).
               Each fixture occupies a range of DMX channels starting at its address.
  - Scene:     A snapshot of channel values across one or more fixtures (a "look").
  - Chaser:    A sequence of scenes played in order with configurable timing.
               This creates dynamic, evolving lighting effects.
  - Virtual Console: The GUI control panel with buttons, sliders, etc.

The generated workspace is compatible with the ATLAS Light Tower voting app.
Each chaser's Function ID maps to a show the app can trigger via OSC/WebSocket.
"""

import argparse
import xml.etree.ElementTree as ET
from xml.dom import minidom


# =============================================================================
# FIXTURE CONFIGURATION
# =============================================================================
# Each fixture has: name, channels (list of channel names), dmx_address (1-based),
# universe (0-based in QLC+ XML).
#
# Adjust channel counts and names to match your actual fixtures.
# DMX addresses are sequential -- if you change channel counts, update
# the addresses of subsequent fixtures too.

FIXTURES = [
    {
        "id": 0,
        "name": "Light Tower RGB",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "RGB",
        "channels": ["Red", "Green", "Blue"],
        "dmx_address": 0,  # 0-based for XML (displays as 1 in QLC+ GUI)
        "universe": 0,
    },
    {
        "id": 1,
        "name": "Shocker",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "5 Channel",
        "channels": ["Dimmer", "Strobe", "Red", "Green", "Blue"],
        "dmx_address": 3,
        "universe": 0,
    },
    {
        "id": 2,
        "name": "Laser Power",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "4 Channel",
        "channels": ["Mode", "Pattern", "Speed", "Color"],
        "dmx_address": 8,
        "universe": 0,
    },
    {
        "id": 3,
        "name": "Stage Laser Light",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "4 Channel",
        "channels": ["Mode", "Pattern", "Speed", "Color"],
        "dmx_address": 12,
        "universe": 0,
    },
    {
        "id": 4,
        "name": "Color Blast Gen5 #1",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "IRGB",
        "channels": ["Intensity", "Red", "Green", "Blue"],
        "dmx_address": 16,
        "universe": 0,
    },
    {
        "id": 5,
        "name": "Color Blast Gen5 #2",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "IRGB",
        "channels": ["Intensity", "Red", "Green", "Blue"],
        "dmx_address": 20,
        "universe": 0,
    },
    {
        "id": 6,
        "name": "Matrix CMY 460 Beam",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "16 Channel",
        "channels": [
            "Pan", "Tilt", "Pan Fine", "Tilt Fine",
            "Color", "Cyan", "Magenta", "Yellow",
            "Dimmer", "Shutter", "Speed", "Gobo",
            "Prism", "Focus", "Frost", "Control",
        ],
        "dmx_address": 24,
        "universe": 0,
    },
    {
        "id": 7,
        "name": "LED Strip 50 - Row 1",
        "manufacturer": "Generic",
        "model": "Generic",
        "mode": "RGB",
        "channels": ["Red", "Green", "Blue"],
        "dmx_address": 40,
        "universe": 0,
    },
]


# =============================================================================
# SHOW / SCENE CONFIGURATION
# =============================================================================
# Each show has 4 scenes and 1 chaser. Scene channel values are specified per
# fixture as a list of integers (0-255) matching the fixture's channel order.
#
# If a fixture is omitted from a scene, all its channels default to 0 (off).

SHOWS = {
    # -----------------------------------------------------------------
    # AURORA (Calm) -- Soft flowing greens, purples, teals
    # Chaser: slow crossfades, peaceful northern-lights feel
    # -----------------------------------------------------------------
    "aurora": {
        "name": "Aurora",
        "chaser_id": 4,
        "scene_ids": [0, 1, 2, 3],
        "fade_in": 3000,
        "fade_out": 3000,
        "hold": 4000,
        "scenes": [
            {
                "name": "Aurora - Green Wash",
                "values": {
                    0: [0, 255, 80],           # Light Tower: green
                    1: [0, 0, 0, 0, 0],        # Shocker: off
                    2: [0, 0, 0, 0],            # Laser: off
                    3: [0, 0, 0, 0],            # Laser: off
                    4: [200, 0, 200, 80],       # ColorBlast #1: green-teal
                    5: [200, 0, 180, 100],      # ColorBlast #2: green-teal
                    6: [128, 128, 0, 0, 0, 0, 0, 0, 180, 0, 0, 0, 0, 128, 0, 0],  # Beam: dim, centered
                    7: [0, 220, 60],            # LED Strip: green
                },
            },
            {
                "name": "Aurora - Purple Fade",
                "values": {
                    0: [180, 0, 255],           # Light Tower: purple
                    1: [0, 0, 0, 0, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [220, 160, 0, 220],      # ColorBlast #1: purple
                    5: [220, 140, 0, 200],      # ColorBlast #2: purple
                    6: [128, 128, 0, 0, 0, 0, 200, 0, 160, 0, 0, 0, 0, 128, 0, 0],  # Beam: magenta tint
                    7: [150, 0, 200],           # LED Strip: purple
                },
            },
            {
                "name": "Aurora - Teal Shimmer",
                "values": {
                    0: [0, 200, 180],           # Light Tower: teal
                    1: [0, 0, 0, 0, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [200, 0, 180, 160],      # ColorBlast #1: teal
                    5: [200, 0, 160, 180],      # ColorBlast #2: teal
                    6: [128, 128, 0, 0, 0, 200, 0, 0, 170, 0, 0, 0, 0, 128, 0, 0],  # Beam: cyan tint
                    7: [0, 180, 150],           # LED Strip: teal
                },
            },
            {
                "name": "Aurora - Green-Purple Mix",
                "values": {
                    0: [80, 180, 200],          # Light Tower: blend
                    1: [0, 0, 0, 0, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [220, 60, 130, 180],     # ColorBlast #1: blend
                    5: [220, 80, 120, 160],     # ColorBlast #2: blend
                    6: [128, 128, 0, 0, 0, 100, 100, 0, 175, 0, 0, 0, 0, 128, 0, 0],
                    7: [60, 160, 180],          # LED Strip: blend
                },
            },
        ],
    },

    # -----------------------------------------------------------------
    # PULSE (Energetic) -- Fast rhythmic color beats
    # Chaser: snappy transitions with brief blackouts
    # -----------------------------------------------------------------
    "pulse": {
        "name": "Pulse",
        "chaser_id": 9,
        "scene_ids": [5, 6, 7, 8],
        "fade_in": 50,
        "fade_out": 50,
        "hold": 300,
        "scenes": [
            {
                "name": "Pulse - Red Beat",
                "values": {
                    0: [255, 0, 0],             # Light Tower: red
                    1: [200, 100, 255, 0, 0],   # Shocker: strobe red
                    2: [128, 0, 128, 0],        # Laser: on, medium speed
                    3: [128, 0, 128, 0],
                    4: [255, 255, 0, 0],        # ColorBlast #1: red
                    5: [255, 255, 0, 0],        # ColorBlast #2: red
                    6: [128, 128, 0, 0, 0, 0, 255, 255, 255, 20, 0, 0, 0, 128, 0, 0],  # Beam: red via CMY
                    7: [255, 0, 0],             # LED Strip: red
                },
            },
            {
                "name": "Pulse - Blue Beat",
                "values": {
                    0: [0, 0, 255],
                    1: [200, 80, 0, 0, 255],    # Shocker: strobe blue
                    2: [128, 30, 128, 128],
                    3: [128, 30, 128, 128],
                    4: [255, 0, 0, 255],
                    5: [255, 0, 0, 255],
                    6: [128, 128, 0, 0, 0, 255, 0, 255, 255, 20, 0, 0, 0, 128, 0, 0],
                    7: [0, 0, 255],
                },
            },
            {
                "name": "Pulse - Magenta Beat",
                "values": {
                    0: [255, 0, 200],
                    1: [200, 60, 255, 0, 200],
                    2: [128, 60, 140, 64],
                    3: [128, 60, 140, 64],
                    4: [255, 255, 0, 200],
                    5: [255, 255, 0, 200],
                    6: [128, 128, 0, 0, 0, 0, 0, 255, 255, 20, 0, 0, 0, 128, 0, 0],
                    7: [255, 0, 200],
                },
            },
            {
                "name": "Pulse - Dim Rest",
                "values": {
                    0: [25, 15, 0],             # Warm amber rest
                    1: [30, 0, 25, 15, 0],
                    2: [0, 0, 0, 0],            # Lasers off during rest
                    3: [0, 0, 0, 0],
                    4: [40, 25, 15, 0],
                    5: [40, 25, 15, 0],
                    6: [128, 128, 0, 0, 0, 0, 0, 0, 30, 0, 0, 0, 0, 128, 0, 0],
                    7: [25, 15, 0],
                },
            },
        ],
    },

    # -----------------------------------------------------------------
    # OCEAN (Dreamy) -- Flowing blues and teals, laser caustics
    # Chaser: medium crossfades, ethereal underwater feel
    # -----------------------------------------------------------------
    "ocean": {
        "name": "Ocean",
        "chaser_id": 14,
        "scene_ids": [10, 11, 12, 13],
        "fade_in": 2500,
        "fade_out": 2500,
        "hold": 3000,
        "scenes": [
            {
                "name": "Ocean - Deep Blue",
                "values": {
                    0: [0, 0, 200],
                    1: [0, 0, 0, 0, 0],
                    2: [128, 20, 60, 128],      # Laser: slow pattern, blue-ish
                    3: [128, 40, 60, 128],
                    4: [200, 0, 0, 200],
                    5: [200, 0, 0, 180],
                    6: [128, 128, 0, 0, 0, 255, 0, 0, 180, 0, 0, 0, 0, 128, 0, 0],  # Beam: deep blue
                    7: [0, 0, 180],
                },
            },
            {
                "name": "Ocean - Teal Wave",
                "values": {
                    0: [0, 180, 160],
                    1: [0, 0, 0, 0, 0],
                    2: [128, 30, 50, 100],
                    3: [128, 50, 50, 100],
                    4: [200, 0, 180, 160],
                    5: [200, 0, 160, 180],
                    6: [128, 128, 0, 0, 0, 200, 0, 100, 170, 0, 0, 0, 0, 128, 0, 0],
                    7: [0, 160, 140],
                },
            },
            {
                "name": "Ocean - Cyan Ripple",
                "values": {
                    0: [0, 220, 255],
                    1: [0, 0, 0, 0, 0],
                    2: [128, 50, 80, 80],
                    3: [128, 60, 80, 80],
                    4: [220, 0, 220, 255],
                    5: [220, 0, 200, 240],
                    6: [128, 128, 0, 0, 0, 255, 0, 200, 190, 0, 0, 0, 0, 128, 0, 0],
                    7: [0, 200, 230],
                },
            },
            {
                "name": "Ocean - Blue-Green Mix",
                "values": {
                    0: [0, 100, 180],
                    1: [0, 0, 0, 0, 0],
                    2: [128, 40, 70, 110],
                    3: [128, 45, 70, 110],
                    4: [200, 0, 100, 180],
                    5: [200, 0, 120, 160],
                    6: [128, 128, 0, 0, 0, 230, 0, 50, 175, 0, 0, 0, 0, 128, 0, 0],
                    7: [0, 80, 160],
                },
            },
        ],
    },

    # -----------------------------------------------------------------
    # SUNSET (Joyful) -- Warm oranges, pinks, golden yellows
    # Chaser: medium fades, uplifting and warm
    # -----------------------------------------------------------------
    "sunset": {
        "name": "Sunset",
        "chaser_id": 19,
        "scene_ids": [15, 16, 17, 18],
        "fade_in": 2000,
        "fade_out": 2000,
        "hold": 3500,
        "scenes": [
            {
                "name": "Sunset - Warm Orange",
                "values": {
                    0: [255, 120, 0],
                    1: [120, 0, 255, 100, 0],   # Shocker: warm dim
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [255, 255, 120, 0],
                    5: [255, 255, 100, 0],
                    6: [128, 128, 0, 0, 0, 0, 0, 255, 200, 0, 0, 0, 0, 128, 0, 0],  # Beam: warm
                    7: [255, 100, 0],
                },
            },
            {
                "name": "Sunset - Pink Glow",
                "values": {
                    0: [255, 50, 120],
                    1: [100, 0, 255, 40, 100],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [240, 255, 50, 120],
                    5: [240, 255, 60, 100],
                    6: [128, 128, 0, 0, 0, 0, 200, 0, 200, 0, 0, 0, 0, 128, 0, 0],
                    7: [255, 40, 100],
                },
            },
            {
                "name": "Sunset - Golden Yellow",
                "values": {
                    0: [255, 200, 30],
                    1: [140, 0, 255, 180, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [255, 255, 200, 30],
                    5: [255, 255, 180, 20],
                    6: [128, 128, 0, 0, 0, 0, 0, 180, 220, 0, 0, 0, 0, 128, 0, 0],
                    7: [255, 180, 20],
                },
            },
            {
                "name": "Sunset - Amber Fade",
                "values": {
                    0: [200, 80, 0],
                    1: [80, 0, 200, 60, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [220, 200, 80, 0],
                    5: [220, 180, 70, 0],
                    6: [128, 128, 0, 0, 0, 0, 50, 255, 180, 0, 0, 0, 0, 128, 0, 0],
                    7: [180, 60, 0],
                },
            },
        ],
    },

    # -----------------------------------------------------------------
    # STROBE (Intense) -- Rapid white/red/blue flashes
    # Chaser: instant snaps, high-energy strobing
    # -----------------------------------------------------------------
    "strobe": {
        "name": "Strobe",
        "chaser_id": 24,
        "scene_ids": [20, 21, 22, 23],
        "fade_in": 0,
        "fade_out": 0,
        "hold": 150,
        "scenes": [
            {
                "name": "Strobe - White Flash",
                "values": {
                    0: [255, 255, 255],
                    1: [255, 240, 255, 255, 255],  # Shocker: max strobe white
                    2: [255, 0, 200, 0],            # Laser: on, fast
                    3: [255, 0, 200, 0],
                    4: [255, 255, 255, 255],
                    5: [255, 255, 255, 255],
                    6: [128, 128, 0, 0, 0, 0, 0, 0, 255, 240, 0, 0, 0, 128, 0, 0],  # Beam: full white strobe
                    7: [255, 255, 255],
                },
            },
            {
                "name": "Strobe - Blackout",
                "values": {
                    0: [0, 0, 0],
                    1: [0, 0, 0, 0, 0],
                    2: [0, 0, 0, 0],
                    3: [0, 0, 0, 0],
                    4: [0, 0, 0, 0],
                    5: [0, 0, 0, 0],
                    6: [128, 128, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 128, 0, 0],
                    7: [0, 0, 0],
                },
            },
            {
                "name": "Strobe - Red Flash",
                "values": {
                    0: [255, 0, 0],
                    1: [255, 200, 255, 0, 0],
                    2: [255, 30, 220, 0],
                    3: [255, 30, 220, 0],
                    4: [255, 255, 0, 0],
                    5: [255, 255, 0, 0],
                    6: [128, 128, 0, 0, 0, 0, 255, 255, 255, 200, 0, 0, 0, 128, 0, 0],
                    7: [255, 0, 0],
                },
            },
            {
                "name": "Strobe - Blue Flash",
                "values": {
                    0: [0, 0, 255],
                    1: [255, 200, 0, 0, 255],
                    2: [255, 60, 220, 128],
                    3: [255, 60, 220, 128],
                    4: [255, 0, 0, 255],
                    5: [255, 0, 0, 255],
                    6: [128, 128, 0, 0, 0, 255, 0, 255, 255, 200, 0, 0, 0, 128, 0, 0],
                    7: [0, 0, 255],
                },
            },
        ],
    },
}


# =============================================================================
# XML GENERATION FUNCTIONS
# =============================================================================

def build_fixture_xml(parent, fixture):
    """
    Add a <Fixture> element to the parent.

    QLC+ Fixture XML structure:
      <Fixture>
        <Manufacturer>Generic</Manufacturer>
        <Model>Generic</Model>
        <Mode>RGB</Mode>
        <ID>0</ID>
        <Name>Light Tower RGB</Name>
        <Universe>0</Universe>           <!-- 0-based -->
        <Address>0</Address>             <!-- 0-based (GUI shows 1-based) -->
        <Channels>3</Channels>
      </Fixture>
    """
    fix_el = ET.SubElement(parent, "Fixture")
    ET.SubElement(fix_el, "Manufacturer").text = fixture["manufacturer"]
    ET.SubElement(fix_el, "Model").text = fixture["model"]
    ET.SubElement(fix_el, "Mode").text = fixture["mode"]
    ET.SubElement(fix_el, "ID").text = str(fixture["id"])
    ET.SubElement(fix_el, "Name").text = fixture["name"]
    ET.SubElement(fix_el, "Universe").text = str(fixture["universe"])
    ET.SubElement(fix_el, "Address").text = str(fixture["dmx_address"])
    ET.SubElement(fix_el, "Channels").text = str(len(fixture["channels"]))
    return fix_el


def build_scene_xml(parent, scene_id, scene_name, fixture_values):
    """
    Add a <Function Type="Scene"> element.

    QLC+ Scene XML:
      <Function ID="0" Type="Scene" Name="Aurora - Green Wash">
        <Speed FadeIn="0" FadeOut="0" Duration="0"/>
        <FixtureVal ID="0">0,0,1,255,2,80</FixtureVal>
        <FixtureVal ID="4">0,200,1,0,2,200,3,80</FixtureVal>
      </Function>

    FixtureVal format: pairs of (channel_number, value) as comma-separated text.
    Example: "0,0,1,255,2,80" means ch0=0, ch1=255, ch2=80.
    """
    func_el = ET.SubElement(parent, "Function")
    func_el.set("ID", str(scene_id))
    func_el.set("Type", "Scene")
    func_el.set("Name", scene_name)

    speed = ET.SubElement(func_el, "Speed")
    speed.set("FadeIn", "0")
    speed.set("FadeOut", "0")
    speed.set("Duration", "0")

    for fixture_id, values in sorted(fixture_values.items()):
        fv_el = ET.SubElement(func_el, "FixtureVal")
        fv_el.set("ID", str(fixture_id))
        # Build comma-separated channel,value pairs
        pairs = []
        for ch_num, val in enumerate(values):
            pairs.append(str(ch_num))
            pairs.append(str(val))
        fv_el.text = ",".join(pairs)

    return func_el


def build_chaser_xml(parent, chaser_id, name, scene_ids, fade_in, fade_out, hold):
    """
    Add a <Function Type="Chaser"> element.

    QLC+ Chaser XML:
      <Function ID="4" Type="Chaser" Name="Aurora">
        <Speed FadeIn="3000" FadeOut="3000" Duration="4000"/>
        <Direction>Forward</Direction>
        <RunOrder>Loop</RunOrder>
        <SpeedModes FadeIn="Default" FadeOut="Default" Duration="Common"/>
        <Step Number="0" FadeIn="3000" Hold="4000" FadeOut="3000">0</Step>
        <Step Number="1" FadeIn="3000" Hold="4000" FadeOut="3000">1</Step>
      </Function>

    Each <Step> contains the Function ID of a scene.
    """
    func_el = ET.SubElement(parent, "Function")
    func_el.set("ID", str(chaser_id))
    func_el.set("Type", "Chaser")
    func_el.set("Name", name)

    speed = ET.SubElement(func_el, "Speed")
    speed.set("FadeIn", str(fade_in))
    speed.set("FadeOut", str(fade_out))
    speed.set("Duration", str(hold))

    ET.SubElement(func_el, "Direction").text = "Forward"
    ET.SubElement(func_el, "RunOrder").text = "Loop"

    speed_modes = ET.SubElement(func_el, "SpeedModes")
    speed_modes.set("FadeIn", "Default")
    speed_modes.set("FadeOut", "Default")
    speed_modes.set("Duration", "Common")

    for step_num, scene_id in enumerate(scene_ids):
        step_el = ET.SubElement(func_el, "Step")
        step_el.set("Number", str(step_num))
        step_el.set("FadeIn", str(fade_in))
        step_el.set("Hold", str(hold))
        step_el.set("FadeOut", str(fade_out))
        step_el.text = str(scene_id)

    return func_el


def build_virtual_console(parent, shows):
    """
    Build the <VirtualConsole> with a button for each show.

    Layout:
      +------------------------------------------------------+
      |  [Aurora]  [Pulse]  [Ocean]  [Sunset]  [Strobe]      |
      +------------------------------------------------------+
      |  [BLACKOUT]                                           |
      +------------------------------------------------------+
    """
    vc = ET.SubElement(parent, "VirtualConsole")

    # Properties
    props = ET.SubElement(vc, "Properties")
    size = ET.SubElement(props, "Size")
    size.set("Width", "800")
    size.set("Height", "400")
    gm = ET.SubElement(props, "GrandMaster")
    gm.set("ChannelMode", "Intensity")
    gm.set("ValueMode", "Reduce")
    gm.set("SliderMode", "Normal")

    # Main frame
    frame = ET.SubElement(vc, "Frame")
    frame.set("Caption", "ATLAS Light Tower Shows")

    ws = ET.SubElement(frame, "WindowState")
    ws.set("Visible", "True")
    ws.set("X", "0")
    ws.set("Y", "0")
    ws.set("Width", "800")
    ws.set("Height", "400")

    appearance = ET.SubElement(frame, "Appearance")
    ET.SubElement(appearance, "FrameStyle").text = "Sunken"
    ET.SubElement(appearance, "ForegroundColor").text = "Default"
    ET.SubElement(appearance, "BackgroundColor").text = "Default"

    # Button colors per show
    button_colors = {
        "aurora": "#006644",    # Dark green
        "pulse": "#880044",     # Dark magenta
        "ocean": "#004488",     # Dark blue
        "sunset": "#884400",    # Dark orange
        "strobe": "#444444",    # Dark grey
    }

    # Create a button for each show
    btn_id = 0
    for show_key, show in shows.items():
        button = ET.SubElement(frame, "Button")
        button.set("Caption", show["name"])
        button.set("ID", str(btn_id))
        button.set("Icon", "")

        bws = ET.SubElement(button, "WindowState")
        bws.set("Visible", "True")
        bws.set("X", str(10 + btn_id * 150))
        bws.set("Y", "30")
        bws.set("Width", "130")
        bws.set("Height", "80")

        bapp = ET.SubElement(button, "Appearance")
        ET.SubElement(bapp, "FrameStyle").text = "None"
        ET.SubElement(bapp, "ForegroundColor").text = "Default"
        ET.SubElement(bapp, "BackgroundColor").text = button_colors.get(show_key, "Default")

        func_ref = ET.SubElement(button, "Function")
        func_ref.set("ID", str(show["chaser_id"]))

        ET.SubElement(button, "Action").text = "Toggle"

        intensity = ET.SubElement(button, "Intensity")
        intensity.set("Adjust", "False")
        intensity.text = "100"

        btn_id += 1

    # Blackout button
    bo_button = ET.SubElement(frame, "Button")
    bo_button.set("Caption", "BLACKOUT")
    bo_button.set("ID", str(btn_id))
    bo_button.set("Icon", "")

    bows = ET.SubElement(bo_button, "WindowState")
    bows.set("Visible", "True")
    bows.set("X", "10")
    bows.set("Y", "130")
    bows.set("Width", "200")
    bows.set("Height", "60")

    boapp = ET.SubElement(bo_button, "Appearance")
    ET.SubElement(boapp, "FrameStyle").text = "None"
    ET.SubElement(boapp, "ForegroundColor").text = "#FF0000"
    ET.SubElement(boapp, "BackgroundColor").text = "#111111"

    bo_func = ET.SubElement(bo_button, "Function")
    bo_func.set("ID", str(4294967295))  # QLC+ "no function" / blackout

    ET.SubElement(bo_button, "Action").text = "Blackout"

    return vc


def build_input_output_map(parent):
    """
    Build the <InputOutputMap> with Universe 1 configured.

    QLC+ uses 0-based universe numbering internally.
    The output is set to "None" -- the user must configure their
    actual DMX output (USB DMX, ArtNet, sACN, etc.) in QLC+ after opening.
    """
    iomap = ET.SubElement(parent, "InputOutputMap")

    universe = ET.SubElement(iomap, "Universe")
    universe.set("Name", "Universe 1")
    universe.set("ID", "0")

    # No output configured by default -- user sets this in QLC+
    output = ET.SubElement(universe, "Output")
    output.set("Plugin", "None")
    output.set("Line", "0")

    input_el = ET.SubElement(universe, "Input")
    input_el.set("Plugin", "None")
    input_el.set("Line", "0")

    return iomap


def prettify_xml(elem):
    """Return a pretty-printed XML string with proper indentation."""
    rough_string = ET.tostring(elem, encoding="unicode", xml_declaration=False)
    parsed = minidom.parseString(rough_string)
    pretty = parsed.toprettyxml(indent="  ", encoding=None)
    # Remove the minidom XML declaration (we add our own)
    lines = pretty.split("\n")
    if lines and lines[0].startswith("<?xml"):
        lines = lines[1:]
    return "\n".join(lines)


def generate_workspace(output_path):
    """Assemble and write the complete QLC+ workspace XML."""

    # Root element with QLC+ namespace
    workspace = ET.Element("Workspace")
    workspace.set("xmlns", "http://www.qlcplus.org/Workspace")
    workspace.set("CurrentWindow", "VirtualConsole")

    # Creator info
    creator = ET.SubElement(workspace, "Creator")
    ET.SubElement(creator, "Name").text = "Q Light Controller Plus"
    ET.SubElement(creator, "Version").text = "4.13.1"
    ET.SubElement(creator, "Author").text = "ATLAS Light Tower Generator"

    # Engine (contains fixtures, functions, I/O map)
    engine = ET.SubElement(workspace, "Engine")

    # Input/Output Map
    build_input_output_map(engine)

    # Fixtures
    for fixture in FIXTURES:
        build_fixture_xml(engine, fixture)

    # Scenes and Chasers for each show
    for show_key, show in SHOWS.items():
        for i, scene in enumerate(show["scenes"]):
            scene_id = show["scene_ids"][i]
            build_scene_xml(engine, scene_id, scene["name"], scene["values"])

        build_chaser_xml(
            engine,
            show["chaser_id"],
            show["name"],
            show["scene_ids"],
            show["fade_in"],
            show["fade_out"],
            show["hold"],
        )

    # Virtual Console
    build_virtual_console(workspace, SHOWS)

    # Write to file
    xml_header = '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE Workspace>\n'
    xml_body = prettify_xml(workspace)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(xml_header)
        f.write(xml_body)

    return output_path


def print_summary():
    """Print a summary of the generated workspace for the user."""
    print("\n=== ATLAS Light Tower - QLC+ Workspace Summary ===\n")

    print("FIXTURES:")
    print(f"  {'ID':<4} {'Name':<25} {'DMX Addr':<10} {'Channels':<10}")
    print("  " + "-" * 50)
    for f in FIXTURES:
        addr_display = f["dmx_address"] + 1  # Show 1-based for user
        print(f"  {f['id']:<4} {f['name']:<25} {addr_display:<10} {len(f['channels']):<10}")

    print("\nSHOWS (Chasers):")
    print(f"  {'Function ID':<14} {'Show':<12} {'Timing':<30}")
    print("  " + "-" * 56)
    for show_key, show in SHOWS.items():
        timing = f"Hold {show['hold']}ms, Fade {show['fade_in']}/{show['fade_out']}ms"
        print(f"  {show['chaser_id']:<14} {show['name']:<12} {timing:<30}")

    chaser_ids = [str(s["chaser_id"]) for s in SHOWS.values()]
    print(f"\nSet this in your environment to connect the vote app:")
    print(f"  QLC_FUNCTION_IDS={','.join(chaser_ids)}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Generate a QLC+ v4 workspace for ATLAS Light Tower"
    )
    parser.add_argument(
        "-o", "--output",
        default="ATLAS_Light_Tower.qxw",
        help="Output filename (default: ATLAS_Light_Tower.qxw)",
    )
    args = parser.parse_args()

    output_path = generate_workspace(args.output)
    print(f"Workspace written to: {output_path}")
    print_summary()


if __name__ == "__main__":
    main()
