#!/usr/bin/env python3
"""
Lossless 64x64 Virtual-Grid Extractor & HD-2D Pilot Showcase Generator
for the Innkeeper (Octopath Traveler HD-2D style, studio_64 archetype).
"""

import os
import sys
import json
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TOOLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills", "nb3-pixel-character-craft", "tools")
sys.path.insert(0, TOOLS_DIR)

from extract_nb3_strip import find_best_grid_offset, is_magenta_bg


def sample_virtual_grid_exact(arr: np.ndarray, gw: int, gh: int):
    H, W = arr.shape[:2]
    sx = W / float(gw)
    sy = H / float(gh)
    (ox, oy), var_score = find_best_grid_offset(arr, gw, gh)

    fracs = (0.36, 0.50, 0.64)
    samples = []
    for fy in fracs:
        ys = np.clip(np.round((np.arange(gh) + fy) * sy + oy).astype(int), 0, H - 1)
        for fx in fracs:
            xs = np.clip(np.round((np.arange(gw) + fx) * sx + ox).astype(int), 0, W - 1)
            samples.append(arr[np.ix_(ys, xs)])
    stack = np.stack(samples, axis=0)
    grid_rgb = np.median(stack, axis=0).astype(np.uint8)

    mad = np.abs(stack.astype(np.int16) - grid_rgb[None].astype(np.int16)).mean(axis=-1)
    strong_bg, _ = is_magenta_bg(grid_rgb)
    fg = ~strong_bg
    leak_pct = float((mad.mean(axis=0)[fg] > 18.0).mean() * 100.0) if np.any(fg) else 0.0
    return grid_rgb, leak_pct, var_score


def remove_magenta_safely(grid_rgb: np.ndarray) -> np.ndarray:
    """
    Flood-fill outer #FF00FF background from all 4 borders, then key out ONLY
    strict bright pure magenta interior holes so burgundy/wine-red clothing stays intact.
    """
    gh, gw = grid_rgb.shape[:2]
    strong, soft = is_magenta_bg(grid_rgb)

    bg = np.zeros((gh, gw), dtype=bool)
    queue = []
    for x in range(gw):
        for y in (0, gh - 1):
            if strong[y, x] or soft[y, x]:
                bg[y, x] = True
                queue.append((y, x))
    for y in range(gh):
        for x in (0, gw - 1):
            if not bg[y, x] and (strong[y, x] or soft[y, x]):
                bg[y, x] = True
                queue.append((y, x))

    head = 0
    while head < len(queue):
        cy, cx = queue[head]
        head += 1
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < gh and 0 <= nx < gw and not bg[ny, nx]:
                if strong[ny, nx] or soft[ny, nx]:
                    bg[ny, nx] = True
                    queue.append((ny, nx))

    # Pitfall Guard: for interior enclosed holes, ONLY key strict bright pure magenta
    r = grid_rgb[..., 0].astype(np.int16)
    g = grid_rgb[..., 1].astype(np.int16)
    b = grid_rgb[..., 2].astype(np.int16)
    pure_interior_magenta = (r > 195) & (b > 185) & (g < 75) & (np.abs(r - b) < 45)
    bg |= pure_interior_magenta

    # Defringe 1px outer border pixels touching background that carry pink/magenta tint
    bg_dil = np.roll(bg, 1, 0) | np.roll(bg, -1, 0) | np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
    edge = (~bg) & bg_dil
    fringe = edge & (r > 120) & (b > 110) & (g < np.minimum(r, b) - 28) & (np.abs(r - b) < 65)
    bg |= fringe

    # Remove isolated 1px floating dust specks
    fg = ~bg
    nb = (
        np.roll(fg, 1, 0).astype(int)
        + np.roll(fg, -1, 0).astype(int)
        + np.roll(fg, 1, 1).astype(int)
        + np.roll(fg, -1, 1).astype(int)
    )
    fg = fg & (nb >= 1)

    rgba = np.zeros((gh, gw, 4), dtype=np.uint8)
    rgba[..., :3] = grid_rgb
    rgba[..., 3] = np.where(fg, 255, 0)
    return rgba


def anchor_to_studio_64(rgba: np.ndarray, foot_y: int = 58) -> Image.Image:
    ys, xs = np.where(rgba[..., 3] > 0)
    if len(ys) == 0:
        raise RuntimeError("Extracted sprite is completely empty!")
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    crop = Image.fromarray(rgba[y0 : y1 + 1, x0 : x1 + 1], "RGBA")
    cw, ch = crop.size

    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    paste_x = (64 - cw) // 2
    paste_y = foot_y - (ch - 1)
    if paste_y < 0:
        paste_y = max(0, (64 - ch) // 2)
    canvas.paste(crop, (paste_x, paste_y), crop)
    return canvas


def make_tavern_backdrop(w: int, h: int) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.44
    dist = np.sqrt(((xx - cx) / (w * 0.58)) ** 2 + ((yy - cy) / (h * 0.58)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.6

    base_r, base_g, base_b = 24.0, 17.0, 14.0
    warm_r, warm_g, warm_b = 76.0, 44.0, 22.0

    r = base_r + glow * (warm_r - base_r)
    g = base_g + glow * (warm_g - base_g)
    b = base_b + glow * (warm_b - base_b)

    # Subtle tavern wood plank horizontal grain every 48px
    plank_seam = ((yy.astype(int) % 48) == 0)
    r = np.where(plank_seam, r * 0.72, r)
    g = np.where(plank_seam, g * 0.72, g)
    b = np.where(plank_seam, b * 0.72, b)

    # Floor pedestal highlight under feet
    floor_mask = (yy > h * 0.80)
    r = np.where(floor_mask, r * 0.85 + 6, r)
    g = np.where(floor_mask, g * 0.85 + 4, g)
    b = np.where(floor_mask, b * 0.85 + 3, b)

    rgb = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def make_checkerboard(w: int, h: int, sq: int = 16) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w]
    pat = ((xx // sq) + (yy // sq)) % 2
    c1 = np.array([43, 43, 48], dtype=np.uint8)
    c2 = np.array([56, 56, 64], dtype=np.uint8)
    rgb = np.where(pat[..., None] == 0, c1, c2)
    return Image.fromarray(rgb, "RGB")


def build_showcase(sprite_1x: Image.Image, out_path: str, metrics: dict):
    W, H = 1040, 700
    canvas = Image.new("RGB", (W, H), (18, 15, 16))
    draw = ImageDraw.Draw(canvas)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
        font_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 12)
    except Exception:
        font_title = font_sub = font_mono = ImageFont.load_default()

    # Header bar
    draw.text((24, 16), "HD-2D Innkeeper Pilot (studio_64 · 64x64)", fill=(235, 212, 175), font=font_title)
    draw.text(
        (24, 42),
        f"Sprite: {metrics['character_w']}x{metrics['character_h']}px | Palette: {metrics['unique_colors']} colors | "
        f"VarScore: {metrics['var_score']} | Leak: {metrics['leak_pct']}%",
        fill=(185, 172, 158),
        font=font_mono,
    )

    sprite_7x = sprite_1x.resize((64 * 7, 64 * 7), Image.NEAREST)  # 448x448
    panel_w, panel_h = 472, 448
    y_top = 72

    # Left panel: Warm HD-2D Tavern Wood Backdrop
    tavern = make_tavern_backdrop(panel_w, panel_h).convert("RGBA")
    shadow = Image.new("RGBA", (panel_w, panel_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((panel_w // 2 - 72, 58 * 7 - 10, panel_w // 2 + 72, 58 * 7 + 16), fill=(10, 6, 4, 130))
    tavern = Image.alpha_composite(tavern, shadow)
    tavern.paste(sprite_7x, ((panel_w - 448) // 2, 0), sprite_7x)
    canvas.paste(tavern.convert("RGB"), (24, y_top))
    draw.rectangle((24, y_top, 24 + panel_w - 1, y_top + panel_h - 1), outline=(92, 68, 48), width=1)
    draw.text((34, y_top + 10), "HD-2D Tavern Lighting Preview (7x)", fill=(230, 200, 155), font=font_sub)

    # Right panel: Transparency Checkerboard
    chk = make_checkerboard(panel_w, panel_h, 16).convert("RGBA")
    chk.paste(sprite_7x, ((panel_w - 448) // 2, 0), sprite_7x)
    canvas.paste(chk.convert("RGB"), (544, y_top))
    draw.rectangle((544, y_top, 544 + panel_w - 1, y_top + panel_h - 1), outline=(85, 85, 96), width=1)
    draw.text((554, y_top + 10), "Alpha Transparency & Edge Check (7x)", fill=(220, 224, 232), font=font_sub)

    # Bottom bar: 1x, 2x native previews + top palette swatches
    bot_y = y_top + panel_h + 14
    draw.rectangle((24, bot_y, W - 24, H - 16), fill=(26, 22, 23), outline=(65, 55, 52), width=1)

    # 1x preview box
    draw.text((40, bot_y + 10), "1x (64x64)", fill=(185, 175, 165), font=font_mono)
    bg1 = Image.new("RGBA", (64, 64), (32, 24, 20, 255))
    bg1.paste(sprite_1x, (0, 0), sprite_1x)
    canvas.paste(bg1.convert("RGB"), (40, bot_y + 32))
    draw.rectangle((39, bot_y + 31, 40 + 64, bot_y + 32 + 64), outline=(70, 56, 48))

    # 2x preview box
    draw.text((130, bot_y + 10), "2x (128x128)", fill=(185, 175, 165), font=font_mono)
    sprite_2x = sprite_1x.resize((128, 128), Image.NEAREST)
    bg2 = Image.new("RGBA", (128, 128), (32, 24, 20, 255))
    bg2.paste(sprite_2x, (0, 0), sprite_2x)
    canvas.paste(bg2.convert("RGB"), (130, bot_y + 28))
    draw.rectangle((129, bot_y + 27, 130 + 128, bot_y + 28 + 128), outline=(70, 56, 48))

    # Palette swatches (2 rows x 7 columns)
    draw.text((286, bot_y + 10), "Dominant Extracted Palette (HD-2D Safe Brightness Check):", fill=(210, 195, 175), font=font_sub)
    arr = np.array(sprite_1x)
    fg_pixels = arr[arr[..., 3] > 0][:, :3]
    counts = Counter(map(tuple, fg_pixels.tolist()))
    top_colors = [rgb for rgb, _ in counts.most_common(14)]
    for idx, (r, g, b) in enumerate(top_colors):
        row = idx // 7
        col = idx % 7
        x = 286 + col * 102
        y = bot_y + 38 + row * 56
        draw.rectangle((x, y, x + 64, y + 26), fill=(r, g, b), outline=(95, 90, 90))
        draw.text((x, y + 30), f"#{r:02X}{g:02X}{b:02X}", fill=(175, 170, 165), font=font_mono)

    canvas.save(out_path)


def main():
    raw_path = os.path.join(REPO_ROOT, "assets", "characters", "innkeeper", "raw", "innkeeper_ref1_raw.jpg")
    out_dir = os.path.join(REPO_ROOT, "assets", "characters", "innkeeper", "out")
    os.makedirs(out_dir, exist_ok=True)

    im = Image.open(raw_path).convert("RGB")
    arr = np.array(im)

    # Probe grids 56..72 and pick sharpest (preferring 64 when close)
    best_g, best_score = 64, 1e18
    for g in range(56, 73):
        _, score = find_best_grid_offset(arr, g, g)
        if score < best_score:
            best_score = score
            best_g = g

    grid_rgb, leak_pct, var_score = sample_virtual_grid_exact(arr, best_g, best_g)
    rgba = remove_magenta_safely(grid_rgb)
    sprite_1x = anchor_to_studio_64(rgba, foot_y=58)

    # Export 1x RGBA
    out_1x = os.path.join(out_dir, "innkeeper_ref1_1x.png")
    sprite_1x.save(out_1x)

    # Export 8x RGBA
    out_8x = os.path.join(out_dir, "innkeeper_ref1_8x.png")
    sprite_8x = sprite_1x.resize((512, 512), Image.NEAREST)
    sprite_8x.save(out_8x)

    # Export 512x512 RGB NB3 Card over solid #FF00FF
    out_card = os.path.join(out_dir, "innkeeper_ref1_nb3_card.png")
    card_bg = Image.new("RGBA", (512, 512), (255, 0, 255, 255))
    card_bg.paste(sprite_8x, (0, 0), sprite_8x)
    card_bg.convert("RGB").save(out_card)

    # QC stats
    s_arr = np.array(sprite_1x)
    ys, xs = np.where(s_arr[..., 3] > 0)
    fg_pixels = s_arr[s_arr[..., 3] > 0][:, :3]
    unique_colors = len(set(map(tuple, fg_pixels.tolist())))
    corners_transparent = all(
        int(s_arr[y, x, 3]) == 0 for y in (0, 63) for x in (0, 63)
    )

    # Count transparent pixels strictly inside bounding box (to verify zero unintended holes in corset)
    bbox_alpha = s_arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1, 3]
    max_rgb = int(fg_pixels.max())

    metrics = {
        "raw_size": list(im.size),
        "best_grid": f"{best_g}x{best_g}",
        "var_score": round(var_score, 3),
        "leak_pct": round(leak_pct, 2),
        "character_w": int(xs.max() - xs.min() + 1),
        "character_h": int(ys.max() - ys.min() + 1),
        "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "unique_colors": unique_colors,
        "max_rgb_channel": max_rgb,
        "corners_transparent": corners_transparent,
        "transparent_bbox_pixels": int((bbox_alpha == 0).sum()),
    }

    out_showcase = os.path.join(out_dir, "innkeeper_pilot_showcase.png")
    build_showcase(sprite_1x, out_showcase, metrics)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
