import tkinter as tk


# ============================================================
# SAFEGUARD AI
# RESPONSIVE PROFESSIONAL EMERGENCY DASHBOARD
# ============================================================


# ============================================================
# DEMO DATA
# ============================================================

RIDER_NAME = "Demo Rider"
RIDER_PHONE = "+91 XXXXX XXXXX"
BLOOD_GROUP = "O+"
EMERGENCY_CONTACT = "Family Contact"

LATITUDE = "17.6599"
LONGITUDE = "75.9064"

SPEED = "48 km/h"
ACCELERATION = "11.44 g"
FORCE = "13.47 kN"

ACCIDENT_PROBABILITY = "92%"
INCIDENT_SEVERITY = "87%"
SEVERITY_LEVEL = "HIGH"


# ============================================================
# COLORS
# ============================================================

# ============================================================
# PROFESSIONAL DEEP BLACK THEME
# ============================================================

BLACK = "#000000"       # Main background
DARK = "#050505"        # Hospital message background
PANEL = "#0A0A0A"       # Dashboard panels
CAMERA_BG = "#030303"   # Camera area

WHITE = "#FFFFFF"       # Main text
LIGHT = "#F2F2F2"       # Secondary text
GREY = "#888888"        # Technical information
BORDER = "#252525"      # Very subtle borders

# ============================================================
# WINDOW
# ============================================================

root = tk.Tk()

root.title(
    "SafeGuard AI - Emergency Command Center"
)

root.configure(
    bg=BLACK
)


# ============================================================
# GET SCREEN SIZE
# ============================================================

SCREEN_W = root.winfo_screenwidth()
SCREEN_H = root.winfo_screenheight()


# Leave a small margin for the taskbar/window manager
WINDOW_W = SCREEN_W
WINDOW_H = SCREEN_H


root.geometry(
    f"{WINDOW_W}x{WINDOW_H}+0+0"
)


# Fullscreen presentation mode
root.attributes(
    "-fullscreen",
    True
)


# ============================================================
# RESPONSIVE SCALE
# ============================================================

BASE_W = 1920
BASE_H = 1080

scale = min(
    SCREEN_W / BASE_W,
    SCREEN_H / BASE_H
)


def font_size(size, minimum=8):

    return max(
        minimum,
        int(size * scale)
    )


# ============================================================
# MAIN CONTAINER
# ============================================================

root_frame = tk.Frame(
    root,
    bg=BLACK
)

root_frame.pack(
    fill="both",
    expand=True
)


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(
    root_frame,
    bg=BLACK
)

header.pack(
    fill="x",
    padx=int(25 * scale),
    pady=(int(12 * scale), int(5 * scale))
)


tk.Label(
    header,
    text="SAFEGUARD AI",
    font=("Segoe UI", font_size(30), "bold"),
    fg=WHITE,
    bg=BLACK
).pack()


tk.Label(
    header,
    text="AUTONOMOUS ACCIDENT RESPONSE SYSTEM",
    font=("Segoe UI", font_size(11)),
    fg=GREY,
    bg=BLACK
).pack(
    pady=(0, int(5 * scale))
)


# ============================================================
# EMERGENCY BAR
# ============================================================

alert = tk.Frame(
    root_frame,
    bg=WHITE
)

alert.pack(
    fill="x",
    padx=int(25 * scale),
    pady=(int(2 * scale), int(10 * scale))
)


tk.Label(
    alert,
    text="🚨  EMERGENCY CONFIRMED  |  IMMEDIATE ASSISTANCE REQUIRED",
    font=("Segoe UI", font_size(15), "bold"),
    fg=BLACK,
    bg=WHITE
).pack(
    pady=int(8 * scale)
)


# ============================================================
# MAIN CONTENT
# ============================================================

content = tk.Frame(
    root_frame,
    bg=BLACK
)

content.pack(
    fill="both",
    expand=True,
    padx=int(25 * scale)
)


# ============================================================
# LEFT SIDE — CAMERA
# ============================================================

camera_panel = tk.Frame(
    content,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

camera_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, int(8 * scale)),
    pady=int(3 * scale)
)


tk.Label(
    camera_panel,
    text="LIVE INCIDENT CAMERA",
    font=("Segoe UI", font_size(14), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    pady=int(8 * scale)
)


# Camera placeholder
camera_display = tk.Label(
    camera_panel,
    text=(
        "LIVE CAMERA FEED\n\n"
        "PERSON DETECTED\n\n"
        "LYING\n\n"
        "YOLO POSE ACTIVE\n\n"
        "● TRACKING ACTIVE"
    ),
    font=("Segoe UI", font_size(20), "bold"),
    fg=LIGHT,
    bg=CAMERA_BG,
    justify="center"
)

camera_display.pack(
    fill="both",
    expand=True,
    padx=int(12 * scale),
    pady=int(5 * scale)
)


tk.Label(
    camera_panel,
    text="CAMERA ONLINE  |  PERSON TRACKING  |  EVIDENCE READY",
    font=("Segoe UI", font_size(8), "bold"),
    fg=GREY,
    bg=PANEL
).pack(
    pady=int(7 * scale)
)


# ============================================================
# RIGHT SIDE
# ============================================================

right = tk.Frame(
    content,
    bg=BLACK
)

right.grid(
    row=0,
    column=1,
    sticky="nsew",
    pady=int(3 * scale)
)


# ============================================================
# EMERGENCY STATUS
# ============================================================

status_panel = tk.Frame(
    right,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

status_panel.pack(
    fill="both",
    expand=True
)


tk.Label(
    status_panel,
    text="EMERGENCY STATUS",
    font=("Segoe UI", font_size(14), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    pady=int(7 * scale)
)


# ============================================================
# CRITICAL INFORMATION
# ============================================================

critical = [

    ("PERSON", "DETECTED"),

    ("POSTURE", "LYING"),

    ("MOVEMENT", "NO MOVEMENT"),

    ("VOICE", "NO RESPONSE"),

]


for label_text, value_text in critical:

    row = tk.Frame(
        status_panel,
        bg=PANEL
    )

    row.pack(
        fill="x",
        padx=int(15 * scale),
        pady=int(2 * scale)
    )


    tk.Label(
        row,
        text=label_text,
        font=("Segoe UI", font_size(9), "bold"),
        fg=GREY,
        bg=PANEL,
        width=max(11, int(14 * scale)),
        anchor="w"
    ).pack(
        side="left"
    )


    tk.Label(
        row,
        text=value_text,
        font=("Segoe UI", font_size(14), "bold"),
        fg=WHITE,
        bg=PANEL,
        anchor="w"
    ).pack(
        side="left"
    )


# ============================================================
# SEVERITY
# ============================================================

severity = tk.Frame(
    status_panel,
    bg=WHITE
)

severity.pack(
    fill="x",
    padx=int(15 * scale),
    pady=int(8 * scale)
)


tk.Label(
    severity,
    text="INCIDENT SEVERITY",
    font=("Segoe UI", font_size(9), "bold"),
    fg=BLACK,
    bg=WHITE
).pack(
    pady=(int(5 * scale), 0)
)


tk.Label(
    severity,
    text=INCIDENT_SEVERITY,
    font=("Segoe UI", font_size(35), "bold"),
    fg=BLACK,
    bg=WHITE
).pack()


tk.Label(
    severity,
    text=SEVERITY_LEVEL,
    font=("Segoe UI", font_size(14), "bold"),
    fg=BLACK,
    bg=WHITE
).pack(
    pady=(0, int(5 * scale))
)


# ============================================================
# SPEED / IMPACT
# ============================================================

impact = tk.Frame(
    status_panel,
    bg=PANEL
)

impact.pack(
    fill="x",
    padx=int(15 * scale)
)


impact_items = [

    ("SPEED", SPEED),

    ("PEAK ACCELERATION", ACCELERATION),

    ("ESTIMATED FORCE", FORCE),

]


for label_text, value_text in impact_items:

    row = tk.Frame(
        impact,
        bg=PANEL
    )

    row.pack(
        fill="x",
        pady=int(2 * scale)
    )


    tk.Label(
        row,
        text=label_text,
        font=("Segoe UI", font_size(8), "bold"),
        fg=GREY,
        bg=PANEL,
        width=max(16, int(20 * scale)),
        anchor="w"
    ).pack(
        side="left"
    )


    tk.Label(
        row,
        text=value_text,
        font=("Segoe UI", font_size(12), "bold"),
        fg=WHITE,
        bg=PANEL
    ).pack(
        side="left"
    )


# ============================================================
# AI ASSESSMENT
# ============================================================

ai = tk.Frame(
    right,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

ai.pack(
    fill="x",
    pady=(int(6 * scale), 0)
)


tk.Label(
    ai,
    text="AI INCIDENT ASSESSMENT",
    font=("Segoe UI", font_size(10), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    pady=int(5 * scale)
)


ai_text = (
    f"ACCIDENT PROBABILITY: {ACCIDENT_PROBABILITY}    |    "
    "RIDER CONDITION: UNRESPONSIVE    |    "
    "VOICE: NO RESPONSE"
)


tk.Label(
    ai,
    text=ai_text,
    font=("Consolas", font_size(8)),
    fg=LIGHT,
    bg=PANEL
).pack(
    pady=(0, int(6 * scale))
)


# ============================================================
# LOWER INFORMATION
# ============================================================

lower = tk.Frame(
    content,
    bg=BLACK
)

lower.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="nsew",
    pady=(int(6 * scale), 0)
)


# ============================================================
# GPS PANEL
# ============================================================

gps = tk.Frame(
    lower,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

gps.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, int(4 * scale))
)


tk.Label(
    gps,
    text="📍 CURRENT LOCATION",
    font=("Segoe UI", font_size(9), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(int(6 * scale), int(2 * scale))
)


tk.Label(
    gps,
    text=(
        f"LAT: {LATITUDE}   "
        f"LON: {LONGITUDE}\n"
        "GPS STATUS: CONNECTED"
    ),
    font=("Consolas", font_size(8)),
    fg=LIGHT,
    bg=PANEL,
    justify="left"
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(0, int(5 * scale))
)


# ============================================================
# SYSTEM PANEL
# ============================================================

system = tk.Frame(
    lower,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

system.pack(
    side="left",
    fill="both",
    expand=True,
    padx=int(4 * scale)
)


tk.Label(
    system,
    text="SYSTEM STATUS",
    font=("Segoe UI", font_size(9), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(int(6 * scale), int(2 * scale))
)


tk.Label(
    system,
    text="YOLO: ONLINE    VOICE: ONLINE\nIMU: ONLINE      EVIDENCE: READY",
    font=("Consolas", font_size(8)),
    fg=LIGHT,
    bg=PANEL,
    justify="left"
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(0, int(5 * scale))
)


# ============================================================
# EVIDENCE PANEL
# ============================================================

evidence = tk.Frame(
    lower,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

evidence.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(int(4 * scale), 0)
)


tk.Label(
    evidence,
    text="EVIDENCE",
    font=("Segoe UI", font_size(9), "bold"),
    fg=WHITE,
    bg=PANEL
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(int(6 * scale), int(2 * scale))
)


tk.Label(
    evidence,
    text="📸 PHOTO: READY    🎥 VIDEO: READY\n🎤 VOICE LOG: READY",
    font=("Consolas", font_size(8)),
    fg=LIGHT,
    bg=PANEL,
    justify="left"
).pack(
    anchor="w",
    padx=int(10 * scale),
    pady=(0, int(5 * scale))
)


# ============================================================
# HOSPITAL MESSAGE
# ============================================================

hospital = tk.Frame(
    root_frame,
    bg=DARK,
    highlightbackground=BORDER,
    highlightthickness=1
)

hospital.pack(
    fill="x",
    padx=int(25 * scale),
    pady=(int(7 * scale), int(10 * scale))
)


tk.Label(
    hospital,
    text="🏥 HOSPITAL EMERGENCY MESSAGE",
    font=("Segoe UI", font_size(10), "bold"),
    fg=WHITE,
    bg=DARK
).pack(
    anchor="w",
    padx=int(12 * scale),
    pady=(int(5 * scale), int(2 * scale))
)


hospital_message = (

    f"Rider: {RIDER_NAME}   |   Mobile: {RIDER_PHONE}   |   "
    f"Blood: {BLOOD_GROUP}   |   Contact: {EMERGENCY_CONTACT}\n"

    f"ACCIDENT: CONFIRMED   |   SEVERITY: {INCIDENT_SEVERITY} "
    f"{SEVERITY_LEVEL}   |   SPEED: {SPEED}\n"

    f"CONDITION: LYING / NO MOVEMENT / NO RESPONSE   |   "
    f"GPS: {LATITUDE}, {LONGITUDE}   |   📸 PHOTO + 🎥 VIDEO ATTACHED"

)


tk.Label(
    hospital,
    text=hospital_message,
    font=("Consolas", font_size(7)),
    fg=LIGHT,
    bg=DARK,
    justify="left",
    anchor="w"
).pack(
    fill="x",
    padx=int(12 * scale),
    pady=int(2 * scale)
)


tk.Label(
    hospital,
    text="✓ EMERGENCY MESSAGE READY FOR HOSPITAL DISPATCH",
    font=("Segoe UI", font_size(8), "bold"),
    fg=WHITE,
    bg=DARK
).pack(
    anchor="w",
    padx=int(12 * scale),
    pady=(int(2 * scale), int(6 * scale))
)


# ============================================================
# GRID WEIGHTS
# ============================================================

content.columnconfigure(
    0,
    weight=6
)

content.columnconfigure(
    1,
    weight=4
)

content.rowconfigure(
    0,
    weight=7
)

content.rowconfigure(
    1,
    weight=2
)


# ============================================================
# EXIT FULLSCREEN
# ============================================================

def exit_fullscreen(event=None):

    root.attributes(
        "-fullscreen",
        False
    )


def toggle_fullscreen(event=None):

    current = root.attributes(
        "-fullscreen"
    )

    root.attributes(
        "-fullscreen",
        not current
    )


root.bind(
    "<Escape>",
    exit_fullscreen
)

root.bind(
    "<F11>",
    toggle_fullscreen
)


# ============================================================
# START
# ============================================================

root.mainloop()