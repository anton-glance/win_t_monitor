"""Generate the app icon (app.ico) for PyInstaller and shortcuts.

Creates a thermometer-style icon with multiple resolutions.
Run once: python generate_icon.py
"""

from PIL import Image, ImageDraw, ImageFont


def create_icon(size):
    """Create a thermometer icon at the given size."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    margin = size // 8
    cx = size // 2

    # Background: dark rounded rectangle
    draw.rounded_rectangle(
        [0, 0, size - 1, size - 1],
        radius=size // 5,
        fill=(30, 30, 40),
    )

    # Thermometer body (vertical bar)
    body_w = size // 5
    body_top = margin + size // 10
    body_bottom = size - margin - size // 4
    body_left = cx - body_w // 2
    body_right = cx + body_w // 2

    draw.rounded_rectangle(
        [body_left, body_top, body_right, body_bottom],
        radius=body_w // 2,
        fill=(220, 220, 230),
        outline=(180, 180, 190),
        width=max(1, size // 64),
    )

    # Mercury fill (red, from bottom up ~60%)
    fill_top = body_top + int((body_bottom - body_top) * 0.35)
    draw.rounded_rectangle(
        [body_left + 1, fill_top, body_right - 1, body_bottom - 1],
        radius=body_w // 3,
        fill=(220, 50, 50),
    )

    # Thermometer bulb (circle at bottom)
    bulb_r = size // 6
    bulb_cy = size - margin - bulb_r + size // 16
    draw.ellipse(
        [cx - bulb_r, bulb_cy - bulb_r, cx + bulb_r, bulb_cy + bulb_r],
        fill=(220, 50, 50),
        outline=(180, 180, 190),
        width=max(1, size // 64),
    )

    # Tick marks on the right side
    num_ticks = 4
    tick_len = size // 8
    for i in range(num_ticks):
        y = body_top + int((body_bottom - body_top) * i / (num_ticks - 1))
        draw.line(
            [body_right + 2, y, body_right + tick_len, y],
            fill=(180, 180, 200),
            width=max(1, size // 32),
        )

    return img


def main():
    sizes = [16, 32, 48, 256]
    images = [create_icon(s) for s in sizes]

    # Save as multi-resolution .ico
    images[0].save(
        "app.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:],
    )
    print("Generated app.ico")

    # Also save a preview PNG
    preview = create_icon(256)
    preview.save("app_preview.png")
    print("Generated app_preview.png (256x256 preview)")


if __name__ == "__main__":
    main()
