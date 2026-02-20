WIDTH, HEIGHT = 1600, 950
FPS = 60

PLAYERS = ["alice", "bob", "charlie", "dave"]
ROOMS = ["electrical", "navigation", "shields", "security"]


ASSET_DIR = "assets"
RULES_FILE = "amongus_rules.in"
FACTS_FILE = "amongus_facts.in"
COMBINED_FILE = "amongus_combined.in"

MACE4_PREAMBLE = """\
assign(domain_size,8).
assign(max_models,1).
set(print_models).
"""

PLAYER_SPRITES = {
    "alice": "ariana.png",
    "bob": "soni.png",
    "charlie": "pol.png",
    "dave": "tat.png"
}

PLAYER_COLORS = {
    "alice": (70, 70, 70),
    "bob": (85, 107, 85),
    "charlie": (219, 156, 179),
    "dave": (90, 90, 90)
}

ROOM_COLORS = {
    "electrical": (255, 220, 100),
    "navigation": (100, 180, 255),
    "shields": (180, 100, 255),
    "security": (100, 255, 150)
}


class Colors:
    BG_DARK = (15, 15, 25)
    BG_DARKER = (10, 10, 18)
    PRIMARY = (200, 50, 50)
    PRIMARY_HOVER = (230, 80, 80)
    SECONDARY = (60, 60, 80)
    ACCENT = (255, 80, 80)
    TEXT_WHITE = (255, 255, 255)
    TEXT_GRAY = (180, 180, 200)
    TEXT_DIM = (120, 120, 140)
    SUCCESS = (80, 200, 120)
    WARNING = (255, 180, 50)
    PANEL_BG = (25, 25, 40)
    PANEL_BORDER = (50, 50, 70)
    BUBBLE_BG = (35, 35, 55)
    BUBBLE_BORDER = (70, 70, 100)
    BUTTON_GRADIENT_START = (180, 40, 40)
    BUTTON_GRADIENT_END = (120, 20, 20)
    GLASS_BG = (40, 40, 60, 180)
    STARFIELD = (100, 100, 150)
