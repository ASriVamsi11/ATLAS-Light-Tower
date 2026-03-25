# QLC+ Setup Guide for ATLAS Light Tower

A beginner-friendly guide to building the ATLAS Light Tower workspace in QLC+ v4, either manually through the GUI or using the included generator script.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Key Concepts](#key-concepts)
3. [Option A: Use the Generator Script](#option-a-use-the-generator-script)
4. [Option B: Use the Static Workspace File](#option-b-use-the-static-workspace-file)
5. [Option C: Build Manually in QLC+ GUI](#option-c-build-manually-in-qlc-gui)
6. [Connect to the Vote App](#connect-to-the-vote-app)
7. [Adjusting for Your Exact Fixtures](#adjusting-for-your-exact-fixtures)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- **QLC+ v4** installed on your machine
  - Download from [qlcplus.org](https://www.qlcplus.org/downloads.html)
  - Linux: `sudo apt install qlcplus` or download the AppImage
  - macOS/Windows: download the installer from the website
- **Python 3.10+** (only needed for Option A)
- A DMX interface (USB-DMX adapter, ArtNet node, or sACN) connected to your lights

---

## Key Concepts

If you're new to stage lighting, here's a quick overview:

| Concept    | What It Is |
|------------|-----------|
| **DMX**    | The protocol used to control stage lights. Each "universe" has 512 channels (numbered 1-512). |
| **Channel** | A single controllable parameter (e.g., red intensity, dimmer level, pan angle). Each channel holds a value from 0-255. |
| **Fixture** | A physical light. Each fixture occupies a contiguous range of DMX channels starting at its **address**. |
| **Address** | The first DMX channel a fixture listens to. If a 3-channel RGB light is at address 1, it uses channels 1, 2, 3. |
| **Universe** | A single DMX "bus" of 512 channels. Most setups use just Universe 1. |
| **Scene**   | A saved snapshot of channel values -- a specific "look" (e.g., "everything blue at 50%"). |
| **Chaser**  | A sequence of scenes played in order with timing -- this creates animated lighting effects. |
| **Virtual Console** | QLC+'s GUI control panel where you add buttons and sliders to trigger functions. |

---

## Option A: Use the Generator Script

The Python script `generate_qxw.py` builds a complete workspace programmatically.

### Steps

```bash
# 1. Generate the workspace file
python3 generate_qxw.py

# 2. (Optional) Custom output name
python3 generate_qxw.py -o my_workspace.qxw
```

The script will print a summary showing all fixtures, shows, and the `QLC_FUNCTION_IDS` value you need.

### Customizing

Open `generate_qxw.py` and edit the data at the top of the file:

- **`FIXTURES`** list -- change names, channel counts, DMX addresses
- **`SHOWS`** dict -- change scene channel values, chaser timing
- Re-run the script to regenerate

### Open in QLC+

1. Launch QLC+
2. File > Open > select `ATLAS_Light_Tower.qxw`
3. You should see all 8 fixtures in the Fixture Manager and 5 chasers in the Function Manager
4. Go to Virtual Console and click the green "play" arrow to enter Operate Mode
5. Click the show buttons to test

---

## Option B: Use the Static Workspace File

A pre-built `ATLAS_Light_Tower.qxw` is included in the repository.

1. Launch QLC+
2. File > Open > select `ATLAS_Light_Tower.qxw`
3. Verify fixtures and functions loaded correctly (see tables below)
4. Configure your DMX output (Inputs/Outputs tab > select your interface for Universe 1)

---

## Option C: Build Manually in QLC+ GUI

### Step 1: Create a New Workspace

1. Open QLC+
2. File > New
3. File > Save As > `ATLAS_Light_Tower.qxw`

### Step 2: Configure the Output

1. Click the **Inputs/Outputs** tab (bottom of screen)
2. Find **Universe 1** in the list
3. Under the **Output** column, check the box next to your DMX interface (e.g., "DMX USB", "ArtNet", "sACN")
4. If you don't have hardware yet, skip this -- you can still program scenes

### Step 3: Add Fixtures

Click the **Fixture Manager** tab, then click the **+** button for each fixture:

| # | Name | Search For | Mode | DMX Address | Universe |
|---|------|-----------|------|-------------|----------|
| 1 | Light Tower RGB | Generic > Generic | RGB (3ch) | 1 | 1 |
| 2 | Shocker | Generic > Generic | 5 Channel | 4 | 1 |
| 3 | Laser Power | Generic > Generic | 4 Channel | 9 | 1 |
| 4 | Stage Laser Light | Generic > Generic | 4 Channel | 13 | 1 |
| 5 | Color Blast Gen5 #1 | Generic > Generic | IRGB (4ch) | 17 | 1 |
| 6 | Color Blast Gen5 #2 | Generic > Generic | IRGB (4ch) | 21 | 1 |
| 7 | Matrix CMY 460 Beam | Generic > Generic | 16 Channel | 25 | 1 |
| 8 | LED Strip 50 - Row 1 | Generic > Generic | RGB (3ch) | 41 | 1 |

**Tip**: If your exact fixture model is in the QLC+ library, use that instead of "Generic" for accurate channel labels. Search by manufacturer name in the Add Fixture dialog.

### Step 4: Create Scenes

Switch to the **Function Manager** tab. For each scene below:

1. Click the **Scene** button (camera icon) in the toolbar
2. Name it as shown
3. Click the fixture checkboxes to include it in the scene
4. Set channel values using the sliders

#### Aurora Scenes (Calm -- greens, purples, teals)

**Scene: "Aurora - Green Wash"**

| Fixture | Channel Values |
|---------|---------------|
| Light Tower RGB | R=0, G=255, B=80 |
| Shocker | All at 0 (off) |
| Laser Power | All at 0 (off) |
| Stage Laser Light | All at 0 (off) |
| Color Blast Gen5 #1 | I=200, R=0, G=200, B=80 |
| Color Blast Gen5 #2 | I=200, R=0, G=180, B=100 |
| Matrix CMY 460 Beam | Dimmer=180, others at default/center |
| LED Strip 50 | R=0, G=220, B=60 |

**Scene: "Aurora - Purple Fade"**

| Fixture | Channel Values |
|---------|---------------|
| Light Tower RGB | R=180, G=0, B=255 |
| Color Blast Gen5 #1 | I=220, R=160, G=0, B=220 |
| Color Blast Gen5 #2 | I=220, R=140, G=0, B=200 |
| LED Strip 50 | R=150, G=0, B=200 |

**Scene: "Aurora - Teal Shimmer"**

| Fixture | Channel Values |
|---------|---------------|
| Light Tower RGB | R=0, G=200, B=180 |
| Color Blast Gen5 #1 | I=200, R=0, G=180, B=160 |
| Color Blast Gen5 #2 | I=200, R=0, G=160, B=180 |
| LED Strip 50 | R=0, G=180, B=150 |

**Scene: "Aurora - Green-Purple Mix"**

| Fixture | Channel Values |
|---------|---------------|
| Light Tower RGB | R=80, G=180, B=200 |
| Color Blast Gen5 #1 | I=220, R=60, G=130, B=180 |
| Color Blast Gen5 #2 | I=220, R=80, G=120, B=160 |
| LED Strip 50 | R=60, G=160, B=180 |

#### Pulse Scenes (Energetic -- red/blue/magenta beats)

**Scene: "Pulse - Red Beat"**

| Fixture | Channel Values |
|---------|---------------|
| Light Tower RGB | R=255, G=0, B=0 |
| Shocker | Dim=200, Strobe=100, R=255, G=0, B=0 |
| Laser Power | Mode=128, Pattern=0, Speed=128, Color=0 |
| Color Blast Gen5 #1 | I=255, R=255, G=0, B=0 |
| Color Blast Gen5 #2 | I=255, R=255, G=0, B=0 |
| LED Strip 50 | R=255, G=0, B=0 |

**Scene: "Pulse - Blue Beat"**: Same pattern, all blue (R=0, G=0, B=255)

**Scene: "Pulse - Magenta Beat"**: All magenta (R=255, G=0, B=200)

**Scene: "Pulse - Dim Rest"**: Everything at ~10% warm amber (R=25, G=15, B=0)

#### Ocean Scenes (Dreamy -- blues/teals + lasers)

**Scene: "Ocean - Deep Blue"**: Deep navy (R=0, G=0, B=200), lasers on slow

**Scene: "Ocean - Teal Wave"**: Teal (R=0, G=180, B=160)

**Scene: "Ocean - Cyan Ripple"**: Bright cyan (R=0, G=220, B=255)

**Scene: "Ocean - Blue-Green Mix"**: Blend (R=0, G=100, B=180)

#### Sunset Scenes (Joyful -- oranges/pinks/yellows)

**Scene: "Sunset - Warm Orange"**: Orange (R=255, G=120, B=0)

**Scene: "Sunset - Pink Glow"**: Pink (R=255, G=50, B=120)

**Scene: "Sunset - Golden Yellow"**: Gold (R=255, G=200, B=30)

**Scene: "Sunset - Amber Fade"**: Amber (R=200, G=80, B=0)

#### Strobe Scenes (Intense -- rapid flashes)

**Scene: "Strobe - White Flash"**: All at 255, Shocker strobe at max

**Scene: "Strobe - Blackout"**: Everything at 0

**Scene: "Strobe - Red Flash"**: Full red, Shocker strobing

**Scene: "Strobe - Blue Flash"**: Full blue, Shocker strobing

### Step 5: Create Chasers

For each show, create a chaser that sequences through its 4 scenes:

1. Click the **Chaser** button (film strip icon) in the Function Manager toolbar
2. Name it (e.g., "Aurora")
3. Click **Add Step** and select each of the 4 scenes in order
4. Set timing in the Chaser Editor:

| Chaser | Fade In (ms) | Hold (ms) | Fade Out (ms) | Direction | Run Order |
|--------|-------------|-----------|---------------|-----------|-----------|
| Aurora | 3000 | 4000 | 3000 | Forward | Loop |
| Pulse | 50 | 300 | 50 | Forward | Loop |
| Ocean | 2500 | 3000 | 2500 | Forward | Loop |
| Sunset | 2000 | 3500 | 2000 | Forward | Loop |
| Strobe | 0 | 150 | 0 | Forward | Loop |

5. **Write down the Function ID** shown in the properties panel for each chaser -- you'll need these for the vote app bridge

### Step 6: Set Up the Virtual Console

1. Switch to the **Virtual Console** tab
2. Click the wrench icon to enter **Design Mode**
3. Add a **Frame** (right-click > Add Frame)
4. Inside the frame, add 5 **Buttons** (right-click > Add Button):
   - For each button: right-click > Properties
   - Set Caption (Aurora, Pulse, Ocean, Sunset, Strobe)
   - Set Function to the matching chaser
   - Set Action to "Toggle" (press to start, press again to stop)
5. Optionally add a **Blackout** button and a **Grand Master** slider

### Step 7: Test the Workspace

1. Click the green **play arrow** to enter Operate Mode
2. Click each show button -- watch the DMX Monitor (Tools > DMX Monitor) to verify channels change
3. If connected to lights, verify the physical output looks correct
4. Adjust scene values as needed (switch back to Design Mode, edit the scene)

---

## Connect to the Vote App

Once your QLC+ workspace is ready:

```bash
# Terminal 1: Start QLC+ with web interface enabled
qlcplus --web --open ATLAS_Light_Tower.qxw

# Terminal 2: Start the OSC-to-QLC+ bridge
# Use the Function IDs from your chasers (default for the generated workspace):
export QLC_FUNCTION_IDS=4,9,14,19,24
python3 osc_to_qlcplus.py

# Terminal 3: Start the vote server
QLC_OSC_HOST=127.0.0.1 QLC_OSC_PORT=7701 python3 server.py
```

Open `http://localhost:5001` in your browser and vote. The winning show will activate on QLC+ at each poll interval.

### Finding Your Function IDs

If you built the workspace manually, your chaser Function IDs may differ from the defaults. To find them:

1. In QLC+, go to Function Manager
2. Click each chaser -- the ID is shown in the properties panel
3. Or start QLC+ with `--web` and open `http://localhost:9999` in a browser -- the function list shows all IDs

Set them in order (Aurora, Pulse, Ocean, Sunset, Strobe):

```bash
export QLC_FUNCTION_IDS=4,9,14,19,24   # adjust to your actual IDs
```

---

## Adjusting for Your Exact Fixtures

The default setup uses "Generic" fixture definitions. For better results:

### Using Manufacturer Fixtures from the QLC+ Library

1. In the Add Fixture dialog, search for your fixture's manufacturer
2. Select the exact model and mode that matches your fixture's DIP switch setting
3. The channel labels and capabilities will be more accurate

### Creating Custom Fixture Definitions

If your fixture isn't in the library:

1. Go to Fixture Manager > Fixture Editor (or use the standalone QLC+ Fixture Editor)
2. Enter manufacturer, model, and mode name
3. Define each channel: name, type (Intensity, Color, Pan, Tilt, etc.), and capabilities
4. Save as a `.qxf` file in QLC+'s fixture directory

### Updating DMX Addresses

If your fixtures have different channel counts than assumed:

1. Count the actual channels for each fixture (check the manual or DIP switch setting)
2. Assign addresses sequentially with no gaps:
   - Fixture 1 starts at address 1
   - Fixture 2 starts at address 1 + (Fixture 1 channels)
   - And so on...
3. If using the generator script, update the `channels` list and `dmx_address` for each fixture in `generate_qxw.py`

---

## Troubleshooting

| Issue | Solution |
|-------|---------|
| QLC+ says "No output" | Go to Inputs/Outputs tab, check the Output box for your DMX interface on Universe 1 |
| Lights don't respond | Verify DMX addresses on the physical fixtures match the workspace. Check cable connections. |
| Wrong colors | Your fixture's channel order may differ. Check the fixture manual and adjust scene values. |
| Chaser doesn't loop | In the Chaser Editor, set Run Order to "Loop" (not "Single Shot" or "Ping Pong") |
| Bridge can't connect to QLC+ | Make sure QLC+ was started with `--web` and is running on port 9999 |
| Vote app shows 5 shows but lights only do 2 | Update `QLC_FUNCTION_IDS` to include all 5 chaser IDs |
