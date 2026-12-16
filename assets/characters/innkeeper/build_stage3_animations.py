#!/usr/bin/env python3
"""
Stage 3 Builder:
1. Losslessly extracts 4-frame Idle (`innkeeper_idle_SE_strip.png`) and
   4-frame Mug Throw (`innkeeper_throw_SE_strip.png`) onto exact 64x64 cells (256x64 RGBA)
   using burgundy-safe #FF00FF chroma-keying and exact studio_64 (centers=[20,60,100,140], base_y=75)
   world-space anchoring so planted boots never shift when the throwing arm extends.
2. Hand-crafts a matching 6-frame 24x24 Independent Flying Ale Mug + Splash Projectile Strip
   (`flying_mug_strip.png`, 144x24 RGBA: 4 tumbling 90-deg rotations + 2 golden-ale impact splash frames).
3. Exports a unified game-ready Master Sprite Sheet + JSON metadata, static QC contact sheet,
   and integer-scaled animated GIFs (including a wide composite Mug-Throw trajectory demo!).
"""

import os
import sys
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TOOLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills", "nb3-pixel-character-craft", "tools")
sys.path.insert(0, TOOLS_DIR)
sys.path.insert(0, HERE)

from extract_ref1 import sample_virtual_grid_exact, remove_magenta_safely, make_tavern_backdrop, make_checkerboard


def extract_studio64_1x4(raw_path: str, out_strip_path: str, lock_boots_x: bool = True) -> dict:
    gw, gh = 160, 90
    centers = [20, 60, 100, 140]
    bounds = [0, 40, 80, 120, 160]
    base_y = 75
    cell = 64
    foot_y = 58
    dy_shift = foot_y - base_y  # -17

    im = Image.open(raw_path).convert("RGB")
    arr = np.array(im)
    grid_rgb, leak_pct, var_score = sample_virtual_grid_exact(arr, gw, gh)
    rgba = remove_magenta_safely(grid_rgb)

    strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
    frame_stats = []

    ref_boot_cx = None
    for i in range(4):
        x0, x1 = bounds[i], bounds[i + 1]
        slot = rgba[:, x0:x1].copy()

        # Prune tiny border specks touching slot edges
        fg = slot[..., 3] > 0
        ys, xs = np.where(fg)
        if len(ys) == 0:
            frame_stats.append({"frame": i + 1, "w": 0, "h": 0})
            continue

        # Direct virtual-grid coordinate mapping:
        # slot local x corresponds to virtual gx = x0 + local_x.
        # We map virtual gx == centers[i] -> cell x == 32, and virtual gy == base_y -> cell y == foot_y (58).
        frame_im = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        dx_map = 32 - (centers[i] - x0)  # e.g. i=0: 32 - 20 = +12

        # Optional 1px lower-body/head stability check against Frame 0
        f_arr = np.zeros((cell, cell, 4), dtype=np.uint8)
        for sy in range(gh):
            ty = sy + dy_shift
            if 0 <= ty < cell:
                for sx_local in range(x1 - x0):
                    if slot[sy, sx_local, 3] > 0:
                        tx = sx_local + dx_map
                        if 0 <= tx < cell:
                            f_arr[ty, tx] = slot[sy, sx_local]

        if lock_boots_x:
            # Measure median X of head + lower skirt/boots (excluding mid-height extended arms!)
            f_ys, f_xs = np.where(f_arr[..., 3] > 0)
            if len(f_ys) > 0:
                top_y, bot_y = int(f_ys.min()), int(f_ys.max())
                h_span = max(1, bot_y - top_y)
                anchor_mask = (f_arr[..., 3] > 0) & (
                    (np.arange(cell)[:, None] < top_y + h_span * 0.28)
                    | (np.arange(cell)[:, None] > top_y + h_span * 0.72)
                )
                _, axs = np.where(anchor_mask)
                if len(axs) > 0:
                    cx_now = float(np.median(axs))
                    if ref_boot_cx is None:
                        ref_boot_cx = cx_now
                    else:
                        shift_x = int(round(ref_boot_cx - cx_now))
                        if abs(shift_x) <= 2 and shift_x != 0:
                            rolled = np.zeros_like(f_arr)
                            if shift_x > 0:
                                rolled[:, shift_x:] = f_arr[:, :-shift_x]
                            else:
                                rolled[:, :shift_x] = f_arr[:, -shift_x:]
                            f_arr = rolled

        frame_im = Image.fromarray(f_arr, "RGBA")
        strip.paste(frame_im, (i * cell, 0))
        f_ys, f_xs = np.where(f_arr[..., 3] > 0)
        frame_stats.append(
            {
                "frame": i + 1,
                "w": int(f_xs.max() - f_xs.min() + 1),
                "h": int(f_ys.max() - f_ys.min() + 1),
                "bbox": [int(f_xs.min()), int(f_ys.min()), int(f_xs.max()), int(f_ys.max())],
            }
        )

    os.makedirs(os.path.dirname(out_strip_path), exist_ok=True)
    strip.save(out_strip_path)
    return {
        "out": out_strip_path,
        "var_score": round(var_score, 3),
        "leak_pct": round(leak_pct, 2),
        "frames": frame_stats,
    }


def draw_upright_mug_24() -> Image.Image:
    """
    Hand-pixeled 24x24 medieval oak & brass tavern ale mug (exact 7x10 body + 2px handle
    to match the 1:1 pixel scale of the mug held in the Innkeeper's hand on Throw F1/F2!).
    """
    O = (36, 20, 22, 255)        # Warm dark wine-brown 1px selout
    W_DK = (122, 78, 38, 255)    # Dark oak stave
    W_MD = (168, 114, 56, 255)   # Mid oak stave
    W_LT = (212, 158, 84, 255)   # Lit oak stave
    B_MD = (196, 148, 62, 255)   # Antique brass hoop
    B_HI = (238, 202, 114, 255)  # Brass specular highlight
    F_MD = (224, 204, 174, 255)  # Creamy ale foam (HD-2D safe brightness)
    F_HI = (242, 226, 198, 255)  # Foam highlight

    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    # Exact 7x10 mug body centered at x=8..14, y=7..16; handle at x=15..16, y=9..14
    # 1) Creamy foam crown (y=7..8)
    for x in range(9, 14):
        px[x, 7] = F_HI if x <= 11 else F_MD
    for x in range(8, 15):
        px[x, 8] = F_HI if x <= 10 else F_MD
    px[10, 9] = F_MD  # tiny foam drip

    # 2) Oak staves + brass hoops (y=9..16, x=8..14)
    for y in range(9, 17):
        is_hoop = y in (10, 15)
        for x in range(8, 15):
            if (x, y) == (10, 9):
                continue
            if is_hoop:
                c = B_HI if x in (9, 10) else (B_MD if x <= 12 else W_DK)
            else:
                if x == 9:
                    c = W_LT
                elif x in (8, 10, 12):
                    c = W_MD
                else:
                    c = W_DK
            px[x, y] = c

    # 3) Handle on right (x=15..16, y=10..14)
    px[15, 10] = B_MD
    px[16, 11] = W_MD
    px[16, 12] = W_MD
    px[16, 13] = W_DK
    px[15, 14] = W_DK

    # 4) 1px closed selective outline
    orig = im.copy()
    opx = orig.load()
    for y in range(1, 23):
        for x in range(1, 23):
            if opx[x, y][3] == 0:
                if any(opx[x + dx, y + dy][3] > 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = O
    return im


def draw_splash_frame_24(stage: int) -> Image.Image:
    """stage 0 = burst impact with tumbling wood shards & golden ale splash; stage 1 = dissipating droplets."""
    O = (36, 20, 22, 255)
    ALE_HI = (238, 196, 96, 255)
    ALE_MD = (204, 146, 54, 255)
    FOAM = (238, 222, 194, 255)
    WOOD = (158, 102, 48, 255)

    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    px = im.load()

    if stage == 0:
        blobs = [
            (11, 12, FOAM), (12, 12, FOAM), (10, 12, ALE_HI), (13, 11, FOAM),
            (11, 11, FOAM), (12, 13, ALE_HI), (9, 10, ALE_HI), (8, 9, FOAM),
            (14, 9, ALE_HI), (15, 8, FOAM), (7, 13, ALE_MD), (6, 14, ALE_HI),
            (15, 13, WOOD), (16, 14, WOOD), (9, 15, WOOD), (8, 16, WOOD),
            (11, 8, ALE_HI), (12, 7, FOAM), (17, 10, ALE_HI), (5, 10, FOAM),
        ]
        for x, y, c in blobs:
            px[x, y] = c
            if c in (FOAM, ALE_HI, WOOD) and x + 1 < 22:
                px[x + 1, y] = c
        orig = im.copy()
        opx = orig.load()
        for y in range(2, 22):
            for x in range(2, 22):
                if opx[x, y][3] == 0:
                    nbs = [opx[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if opx[x + dx, y + dy][3] > 0]
                    if len(nbs) >= 2:
                        px[x, y] = O
    else:
        drops = [
            (4, 8, FOAM), (6, 6, ALE_HI), (11, 5, FOAM), (16, 6, ALE_HI),
            (19, 9, FOAM), (18, 15, ALE_MD), (14, 17, WOOD), (7, 17, WOOD),
            (4, 14, ALE_MD), (10, 11, FOAM), (13, 12, ALE_HI),
        ]
        for x, y, c in drops:
            px[x, y] = c
            if c == WOOD:
                px[x + 1, y] = O
                px[x, y + 1] = O
    return im


def build_flying_mug_strip(out_path: str) -> Image.Image:
    base = draw_upright_mug_24()
    strip = Image.new("RGBA", (24 * 6, 24), (0, 0, 0, 0))
    rotations = [
        base,
        base.transpose(Image.ROTATE_270),
        base.transpose(Image.ROTATE_180),
        base.transpose(Image.ROTATE_90),
        draw_splash_frame_24(0),
        draw_splash_frame_24(1),
    ]
    for idx, f in enumerate(rotations):
        strip.paste(f, (idx * 24, 0))
    strip.save(out_path)
    return strip


def save_clean_rgb_gif(rgb_frames: list, durations: list, out_path: str):
    """Quantizes all RGB frames against ONE shared median-cut 256-color palette with zero dithering."""
    w, h = rgb_frames[0].size
    atlas = Image.new("RGB", (w, h * len(rgb_frames)))
    for i, fr in enumerate(rgb_frames):
        atlas.paste(fr, (0, i * h))
    master_pal = atlas.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    p_frames = [fr.quantize(palette=master_pal, dither=Image.Dither.NONE) for fr in rgb_frames]
    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=durations,
        loop=0,
    )


def build_animated_gifs(idle_strip: Image.Image, throw_strip: Image.Image, mug_strip: Image.Image, out_dir: str):
    idle_frames = [idle_strip.crop((i * 64, 0, (i + 1) * 64, 64)) for i in range(4)]
    throw_frames = [throw_strip.crop((i * 64, 0, (i + 1) * 64, 64)) for i in range(4)]
    mug_frames = [mug_strip.crop((i * 24, 0, (i + 1) * 24, 24)) for i in range(6)]

    # 1) Idle 4x GIF (256x256)
    scale_idle = 4
    bg_idle = make_tavern_backdrop(64 * scale_idle, 64 * scale_idle).convert("RGBA")
    sh_idle = Image.new("RGBA", bg_idle.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_idle).ellipse((128 - 44, 58 * 4 - 6, 128 + 44, 58 * 4 + 10), fill=(10, 6, 4, 130))
    bg_idle = Image.alpha_composite(bg_idle, sh_idle)

    gif_idle_rgb = []
    for f in idle_frames:
        fr = bg_idle.copy()
        f_up = f.resize((256, 256), Image.NEAREST)
        fr.paste(f_up, (0, 0), f_up)
        gif_idle_rgb.append(fr.convert("RGB"))

    gif_idle_path = os.path.join(out_dir, "innkeeper_idle_preview.gif")
    save_clean_rgb_gif(gif_idle_rgb, [240, 220, 240, 220], gif_idle_path)

    # 2) Wide Mug-Throw Action + Flying Projectile Trajectory GIF (176x72 native -> 4x = 704x288!)
    W_NAT, H_NAT = 176, 72
    SCALE = 4
    bg_wide = make_tavern_backdrop(W_NAT * SCALE, H_NAT * SCALE).convert("RGBA")
    bar_overlay = Image.new("RGBA", bg_wide.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar_overlay)
    cx_px = (14 + 32) * SCALE
    fy_px = (6 + 58) * SCALE
    bd.ellipse((cx_px - 44, fy_px - 6, cx_px + 44, fy_px + 10), fill=(10, 6, 4, 135))
    tx0, ty0, tx1, ty1 = 146 * SCALE, 40 * SCALE, 164 * SCALE, 65 * SCALE
    bd.ellipse((tx0 - 6, ty1 - 6, tx1 + 6, ty1 + 8), fill=(10, 6, 4, 135))
    bg_wide = Image.alpha_composite(bg_wide, bar_overlay)

    barrel_nat = Image.new("RGBA", (W_NAT, H_NAT), (0, 0, 0, 0))
    bpx = barrel_nat.load()
    for y in range(41, 64):
        curve = 1 if 45 <= y <= 59 else 0
        is_band = y in (45, 58)
        for x in range(148 - curve, 162 + curve):
            if y == 41 or y == 63 or x == 148 - curve or x == 161 + curve:
                bpx[x, y] = (32, 18, 18, 255)
            elif is_band:
                bpx[x, y] = (156, 120, 62, 255) if x < 154 else (104, 78, 40, 255)
            else:
                if x < 152:
                    bpx[x, y] = (128, 82, 44, 255)
                elif x < 157:
                    bpx[x, y] = (96, 60, 32, 255)
                else:
                    bpx[x, y] = (68, 42, 24, 255)
                if x in (152, 157):
                    bpx[x, y] = (54, 32, 18, 255)
    barrel_4x = barrel_nat.resize((W_NAT * SCALE, H_NAT * SCALE), Image.NEAREST)
    bg_wide_with_barrel = Image.alpha_composite(bg_wide, barrel_4x)

    timeline = [
        (idle_frames[0], None, 220),
        (idle_frames[1], None, 200),
        (throw_frames[0], None, 200),
        (throw_frames[1], None, 220),
        (throw_frames[2], (0, 58, 21), 100),
        (throw_frames[3], (1, 83, 16), 95),
        (idle_frames[2], (2, 108, 17), 95),
        (idle_frames[3], (3, 128, 24), 95),
        (idle_frames[0], (4, 138, 34), 120),
        (idle_frames[1], (5, 139, 34), 140),
        (idle_frames[0], None, 300),
    ]

    combo_rgb = []
    durations = []
    for char_im, mug_info, dur in timeline:
        nat_layer = Image.new("RGBA", (W_NAT, H_NAT), (0, 0, 0, 0))
        nat_layer.paste(char_im, (14, 6), char_im)
        if mug_info is not None:
            m_idx, mx, my = mug_info
            if m_idx <= 3:
                nd = ImageDraw.Draw(nat_layer)
                nd.point([(mx + 3, my + 11), (mx - 1, my + 13)], fill=(234, 198, 112, 200))
            nat_layer.paste(mug_frames[m_idx], (mx, my), mug_frames[m_idx])

        if mug_info is not None and mug_info[0] == 4:
            fr = bg_wide.copy()
            fr.paste(barrel_4x, (1 * SCALE, 0), barrel_4x)
        else:
            fr = bg_wide_with_barrel.copy()

        up_layer = nat_layer.resize((W_NAT * SCALE, H_NAT * SCALE), Image.NEAREST)
        fr = Image.alpha_composite(fr, up_layer)
        combo_rgb.append(fr.convert("RGB"))
        durations.append(dur)

    combo_path = os.path.join(out_dir, "innkeeper_throw_combo_preview.gif")
    save_clean_rgb_gif(combo_rgb, durations, combo_path)
    return gif_idle_path, combo_path


def build_master_sheet_and_qc(idle_strip: Image.Image, throw_strip: Image.Image, mug_strip: Image.Image, out_dir: str):
    # 1) Master Sprite Sheet (256x160 RGBA):
    # Row 0 (y=0..63):   Idle SE (4 frames x 64x64)
    # Row 1 (y=64..127): Mug Throw SE (4 frames x 64x64)
    # Row 2 (y=128..151): Independent Flying Mug + Splash Projectile (6 frames x 24x24)
    master = Image.new("RGBA", (256, 160), (0, 0, 0, 0))
    master.paste(idle_strip, (0, 0))
    master.paste(throw_strip, (0, 64))
    master.paste(mug_strip, (0, 128))
    master_path = os.path.join(out_dir, "innkeeper_master_sheet.png")
    master.save(master_path)

    meta = {
        "character": "innkeeper_mysterious_broker",
        "archetype": "studio_64",
        "sheet": "innkeeper_master_sheet.png",
        "size": [256, 160],
        "animations": {
            "idle_SE": {"row_y": 0, "cell": [64, 64], "frames": 4, "fps": 4.5, "loop": True},
            "throw_mug_SE": {
                "row_y": 64,
                "cell": [64, 64],
                "frames": 4,
                "fps": 8.0,
                "loop": False,
                "projectile_spawn_frame": 2,
                "projectile_spawn_offset_px": [38, 17],
            },
            "projectile_flying_mug": {
                "row_y": 128,
                "cell": [24, 24],
                "spin_frames": [0, 1, 2, 3],
                "impact_splash_frames": [4, 5],
                "fps": 12.0,
            },
        },
    }
    with open(os.path.join(out_dir, "innkeeper_master_sheet.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    # 2) Static Inspection Contact Board (1080x660)
    W, H = 1080, 660
    board = Image.new("RGB", (W, H), (18, 15, 16))
    draw = ImageDraw.Draw(board)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        font_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 12)
    except Exception:
        font_title = font_sub = font_mono = ImageFont.load_default()

    draw.text((24, 16), "Stage 3 Sprite Sheet & Decoupled Projectile QC Board", fill=(238, 214, 174), font=font_title)
    draw.text(
        (24, 42),
        "Row 1: Idle Breathing (4x 64x64) | Row 2: Mug-Throw Action (4x 64x64, mug detaches on F3) | Row 3: Independent Flying Mug + Splash (6x 24x24)",
        fill=(185, 175, 162),
        font=font_mono,
    )

    # Row 1: Idle (3x scale = 768x192) on Tavern Wood + Frame 1 on Checkerboard
    y1 = 74
    draw.text((24, y1), "1. Idle Breathing Strip (SE · 4 Frames · 3x Scale)", fill=(228, 198, 152), font=font_sub)
    bg1 = make_tavern_backdrop(768, 192).convert("RGBA")
    idle_3x = idle_strip.resize((256 * 3, 64 * 3), Image.NEAREST)
    bg1.paste(idle_3x, (0, 0), idle_3x)
    board.paste(bg1.convert("RGB"), (24, y1 + 22))
    draw.rectangle((24, y1 + 22, 24 + 767, y1 + 22 + 191), outline=(90, 66, 46))

    chk1 = make_checkerboard(240, 192, 12).convert("RGBA")
    chk1.paste(idle_3x.crop((0, 0, 192, 192)), (24, 0), idle_3x.crop((0, 0, 192, 192)))
    board.paste(chk1.convert("RGB"), (816, y1 + 22))
    draw.rectangle((816, y1 + 22, 816 + 239, y1 + 22 + 191), outline=(82, 82, 92))
    draw.text((826, y1 + 30), "Alpha QC (Idle F1)", fill=(215, 220, 228), font=font_mono)

    # Row 2: Mug Throw (3x scale = 768x192) on Tavern Wood + Release Frame F3 on Checkerboard
    y2 = 298
    draw.text((24, y2), "2. Signature Mug-Throw Strip (F1 Hold -> F2 Wind-up -> F3 Release [Empty Hand] -> F4 Recovery)", fill=(228, 198, 152), font=font_sub)
    bg2 = make_tavern_backdrop(768, 192).convert("RGBA")
    throw_3x = throw_strip.resize((256 * 3, 64 * 3), Image.NEAREST)
    bg2.paste(throw_3x, (0, 0), throw_3x)
    board.paste(bg2.convert("RGB"), (24, y2 + 22))
    draw.rectangle((24, y2 + 22, 24 + 767, y2 + 22 + 191), outline=(90, 66, 46))
    for fi, lbl in enumerate(["F1: Hold Mug", "F2: Wind-Up", "F3: Release!", "F4: Follow-Thru"]):
        draw.text((34 + fi * 192, y2 + 28), lbl, fill=(225, 200, 160), font=font_mono)

    chk2 = make_checkerboard(240, 192, 12).convert("RGBA")
    f2_crop = throw_3x.crop((192, 0, 384, 192))  # F2 wind-up with mug
    chk2.paste(f2_crop, (24, 0), f2_crop)
    board.paste(chk2.convert("RGB"), (816, y2 + 22))
    draw.rectangle((816, y2 + 22, 816 + 239, y2 + 22 + 191), outline=(82, 82, 92))
    draw.text((826, y2 + 30), "Alpha QC (Throw F2)", fill=(215, 220, 228), font=font_mono)

    # Row 3: Independent Flying Mug Projectile + Impact Splash (4x scale = 576x96)
    y3 = 522
    draw.text((24, y3), "3. Decoupled Projectile Strip: Flying Ale Mug (4x Spin Rotations) + Golden Ale Impact Splash (2x Frames)", fill=(228, 198, 152), font=font_sub)
    bg3 = make_tavern_backdrop(576, 96).convert("RGBA")
    mug_4x = mug_strip.resize((144 * 4, 24 * 4), Image.NEAREST)
    bg3.paste(mug_4x, (0, 0), mug_4x)
    board.paste(bg3.convert("RGB"), (24, y3 + 22))
    draw.rectangle((24, y3 + 22, 24 + 575, y3 + 22 + 95), outline=(90, 66, 46))

    chk3 = make_checkerboard(432, 96, 12).convert("RGBA")
    mug_3x = mug_strip.resize((144 * 3, 24 * 3), Image.NEAREST)
    chk3.paste(mug_3x, (0, 12), mug_3x)
    board.paste(chk3.convert("RGB"), (624, y3 + 22))
    draw.rectangle((624, y3 + 22, 624 + 431, y3 + 22 + 95), outline=(82, 82, 92))

    qc_path = os.path.join(out_dir, "innkeeper_stage3_sheet_preview.png")
    board.save(qc_path)
    return master_path, qc_path


def main():
    raw_dir = os.path.join(HERE, "raw")
    strips_dir = os.path.join(HERE, "strips")
    out_dir = os.path.join(HERE, "out")
    os.makedirs(strips_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    idle_raw = os.path.join(raw_dir, "innkeeper_idle_se_raw.jpg")
    throw_raw = os.path.join(raw_dir, "innkeeper_throw_se_raw.jpg")

    idle_strip_path = os.path.join(strips_dir, "innkeeper_idle_SE_strip.png")
    throw_strip_path = os.path.join(strips_dir, "innkeeper_throw_SE_strip.png")

    res_idle = extract_studio64_1x4(idle_raw, idle_strip_path, lock_boots_x=True)
    res_throw = extract_studio64_1x4(throw_raw, throw_strip_path, lock_boots_x=True)

    mug_strip_path = os.path.join(out_dir, "flying_mug_strip.png")
    mug_strip = build_flying_mug_strip(mug_strip_path)

    idle_strip = Image.open(idle_strip_path).convert("RGBA")
    throw_strip = Image.open(throw_strip_path).convert("RGBA")

    gif_idle, gif_combo = build_animated_gifs(idle_strip, throw_strip, mug_strip, out_dir)
    master_path, qc_path = build_master_sheet_and_qc(idle_strip, throw_strip, mug_strip, out_dir)

    print(
        json.dumps(
            {
                "idle": res_idle,
                "throw": res_throw,
                "flying_mug": mug_strip_path,
                "master_sheet": master_path,
                "qc_board": qc_path,
                "gifs": [gif_idle, gif_combo],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
