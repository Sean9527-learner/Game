"""Generate a studio-grade 2D tangent-space normal map for innkeeper_master_sheet.png
so the pixel-art Innkeeper and flying mug respond physically to WebGL2 dynamic point lights
in our PixelCore-inspired HD-2D Tavern Stage.
"""

import os
import numpy as np
from PIL import Image


def compute_cell_normal(cell_rgba: np.ndarray, bevel_strength: float = 1.65, cyl_strength: float = 0.62) -> np.ndarray:
    """Compute a clean 2D normal map (H, W, 4) uint8 for a single sprite cell."""
    h, w, _ = cell_rgba.shape
    alpha = cell_rgba[:, :, 3]
    opaque = alpha > 128

    out = np.zeros((h, w, 4), dtype=np.uint8)
    if not np.any(opaque):
        return out

    # Luminance for fine clothing/hair/brass micro-bevel
    r = cell_rgba[:, :, 0].astype(np.float32) / 255.0
    g = cell_rgba[:, :, 1].astype(np.float32) / 255.0
    b = cell_rgba[:, :, 2].astype(np.float32) / 255.0
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Pad luminance with nearest opaque neighbor so silhouette edges don't create harsh Sobel spikes
    lum_pad = lum.copy()
    for _ in range(2):
        # Simple 4-neighbor dilation into transparent pixels
        up = np.roll(lum_pad, 1, axis=0)
        dn = np.roll(lum_pad, -1, axis=0)
        lf = np.roll(lum_pad, 1, axis=1)
        rt = np.roll(lum_pad, -1, axis=1)
        m_up = np.roll(opaque, 1, axis=0)
        m_dn = np.roll(opaque, -1, axis=0)
        m_lf = np.roll(opaque, 1, axis=1)
        m_rt = np.roll(opaque, -1, axis=1)
        cnt = m_up.astype(np.float32) + m_dn + m_lf + m_rt
        avg = (up * m_up + dn * m_dn + lf * m_lf + rt * m_rt) / np.maximum(cnt, 1.0)
        fill = (~opaque) & (cnt > 0)
        lum_pad[fill] = avg[fill]

    # Sobel gradients on luminance
    p = np.pad(lum_pad, 1, mode="edge")
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    ) * 0.25
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    ) * 0.25

    # Per-row horizontal cylindrical curvature + vertical dome curvature for 3D volume
    nx_cyl = np.zeros((h, w), dtype=np.float32)
    ny_cyl = np.zeros((h, w), dtype=np.float32)

    ys = np.where(np.any(opaque, axis=1))[0]
    y_min, y_max = int(ys[0]), int(ys[-1])
    span_y = max(1, y_max - y_min)

    for y in range(y_min, y_max + 1):
        xs = np.where(opaque[y])[0]
        if len(xs) == 0:
            continue
        x0, x1 = int(xs[0]), int(xs[-1])
        xc = 0.5 * (x0 + x1)
        half = max(1.5, 0.5 * (x1 - x0))
        u = (xs.astype(np.float32) - xc) / half  # -1 (left) .. +1 (right)
        nx_cyl[y, xs] = np.clip(u, -1.0, 1.0)

        # Gentle vertical curvature: upper body/head faces slightly up (+y in WebGL UV-up or -y in screen space)
        v = (y - y_min) / span_y  # 0 (top) .. 1 (bottom)
        ny_cyl[y, xs] = (0.38 - 0.55 * v) * 0.45

    # Combine cylindrical volume + micro-bevel (OpenGL convention: +X right, +Y up, +Z toward viewer)
    nx = nx_cyl * cyl_strength - gx * bevel_strength
    ny = ny_cyl - (-gy) * bevel_strength  # negate screen-down gy -> +Y up
    nz = np.full((h, w), 1.0, dtype=np.float32)

    # Normalize
    length = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= length
    ny /= length
    nz /= length

    out[:, :, 0] = np.clip((nx * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip((ny * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip((nz * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.where(opaque, 255, 0).astype(np.uint8)
    return out


def main():
    base_dir = "/home/antigravity/Sean9527-learner/Game/assets/characters/innkeeper/out"
    src_path = os.path.join(base_dir, "innkeeper_master_sheet.png")
    dst_path = os.path.join(base_dir, "innkeeper_master_sheet_normal.png")

    sheet = np.array(Image.open(src_path).convert("RGBA"))
    normal_sheet = np.zeros_like(sheet)

    # Row 0 (Idle SE: 4x 64x64) & Row 1 (Throw SE: 4x 64x64)
    for row_y in (0, 64):
        for col in range(4):
            x0 = col * 64
            cell = sheet[row_y:row_y + 64, x0:x0 + 64]
            normal_sheet[row_y:row_y + 64, x0:x0 + 64] = compute_cell_normal(cell, bevel_strength=1.45, cyl_strength=0.68)

    # Row 2 (Flying Mug + Splash: 6x 24x24)
    for col in range(6):
        x0 = col * 24
        cell = sheet[128:152, x0:x0 + 24]
        bevel = 1.8 if col < 4 else 1.1
        cyl = 0.78 if col < 4 else 0.35
        normal_sheet[128:152, x0:x0 + 24] = compute_cell_normal(cell, bevel_strength=bevel, cyl_strength=cyl)

    Image.fromarray(normal_sheet, mode="RGBA").save(dst_path, optimize=True)
    print(f"Saved 2D normal map: {dst_path} ({normal_sheet.shape[1]}x{normal_sheet.shape[0]} RGBA)")


if __name__ == "__main__":
    main()
