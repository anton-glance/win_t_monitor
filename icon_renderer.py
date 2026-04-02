"""Dynamic tray icon renderer using Pillow."""

from PIL import Image, ImageDraw, ImageFont
from config import (
    ICON_SIZE,
    FONT_PATH,
    FONT_SIZE_TEMP,
    FONT_SIZE_TEMP_3D,
    FONT_SIZE_LABEL,
    COLOR_GREEN,
    COLOR_YELLOW,
    COLOR_RED,
    COLOR_GRAY,
    COLOR_WHITE,
)


def _load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except (OSError, IOError):
        return ImageFont.load_default()


_font_temp = _load_font(FONT_SIZE_TEMP)
_font_temp_3d = _load_font(FONT_SIZE_TEMP_3D)
_font_label = _load_font(FONT_SIZE_LABEL)


def get_threshold_color(temp, thresholds):
    """Return background color based on temperature and thresholds."""
    if temp < thresholds["green_max"]:
        return COLOR_GREEN
    elif temp < thresholds["yellow_max"]:
        return COLOR_YELLOW
    else:
        return COLOR_RED


def render_icon(temp, thresholds, label=""):
    """Render a tray icon with black label bar on top and colored temp below.

    Layout:
        ┌──────────┐
        │   CPU    │  ← black bar, white text, centered
        │          │
        │   72     │  ← colored background (green/yellow/red), big number
        └──────────┘
    """
    img = Image.new("RGBA", (ICON_SIZE, ICON_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Layout: top label bar takes ~38% of height, rest is temp area
    label_h = int(ICON_SIZE * 0.38)
    temp_top = label_h

    if temp is None:
        bg_color = COLOR_GRAY
        text = "?"
        font = _font_temp
    else:
        bg_color = get_threshold_color(temp, thresholds)
        temp_int = int(round(temp))
        text = str(temp_int)
        font = _font_temp_3d if temp_int >= 100 else _font_temp

    # Draw full rounded rect in temp color first
    draw.rounded_rectangle(
        [0, 0, ICON_SIZE - 1, ICON_SIZE - 1],
        radius=6,
        fill=bg_color,
    )

    # Draw black label bar on top (overlaps the top rounded corners)
    draw.rounded_rectangle(
        [0, 0, ICON_SIZE - 1, label_h],
        radius=6,
        fill=(0, 0, 0),
    )
    # Fill the bottom corners of the label bar to make it flat at the junction
    draw.rectangle(
        [0, label_h - 6, ICON_SIZE - 1, label_h],
        fill=(0, 0, 0),
    )

    # Draw label text ("CPU" / "GPU") centered in the black bar
    if label:
        lbox = draw.textbbox((0, 0), label, font=_font_label)
        lw = lbox[2] - lbox[0]
        lh = lbox[3] - lbox[1]
        lx = (ICON_SIZE - lw) // 2
        ly = (label_h - lh) // 2 - 1
        draw.text((lx, ly), label, fill=COLOR_WHITE, font=_font_label)

    # Draw temperature number centered between label bar bottom and icon bottom
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    temp_area_h = ICON_SIZE - temp_top
    tx = (ICON_SIZE - text_w) // 2
    # Account for textbbox top offset to truly center the visible glyphs
    ty = temp_top + (temp_area_h - text_h) // 2 - bbox[1]

    draw.text((tx, ty), text, fill=COLOR_WHITE, font=font)

    return img
