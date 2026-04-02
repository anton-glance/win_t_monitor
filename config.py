"""Configuration constants for Temperature Monitor."""

# Polling interval in seconds
UPDATE_INTERVAL = 3

# Icon rendering — 48x48 for sharper display
ICON_SIZE = 48

# Font (Arial Bold)
FONT_PATH = "C:/Windows/Fonts/arialbd.ttf"
FONT_SIZE_TEMP = 28      # large bold number
FONT_SIZE_TEMP_3D = 20   # for 3-digit temps (100+)
FONT_SIZE_LABEL = 16     # "CPU" / "GPU" label

# Colors (R, G, B)
COLOR_GREEN = (34, 139, 34)
COLOR_YELLOW = (218, 165, 32)
COLOR_RED = (220, 20, 60)
COLOR_GRAY = (128, 128, 128)
COLOR_WHITE = (255, 255, 255)
COLOR_LABEL_BG = (0, 0, 0, 140)  # semi-transparent black for label badge

# CPU thresholds (AMD Ryzen 5)
CPU_THRESHOLDS = {
    "green_max": 70,   # < 70°C = green
    "yellow_max": 85,  # 70-85°C = yellow, > 85°C = red
}

# GPU thresholds (NVIDIA RTX 5070 Ti)
GPU_THRESHOLDS = {
    "green_max": 65,   # < 65°C = green
    "yellow_max": 80,  # 65-80°C = yellow, > 80°C = red
}
