#!/usr/bin/env python3
"""
Generates a custom CC0 2-Bone IK `studio_64` 4-frame SE "Mug Throw" mannequin card
(`ref2_throw_mug_SE_1x4.png` on 160x90 virtual grid -> 2560x1440 #FF00FF NB3 card)
so the Innkeeper's signature cup-throw animation has rock-solid proportions and
clean separation between character throw frames and the independent flying mug sprite!
"""

import os
import sys
import math
import numpy as np
from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TOOLS_DIR = os.path.join(REPO_ROOT, ".agents", "skills", "nb3-pixel-character-craft", "tools")
sys.path.insert(0, TOOLS_DIR)

from build_mannequin_library import (
    ARCHETYPES,
    PERSPECTIVES,
    PixelZCanvas,
    solve_2bone_ik_yz,
    rot_x_local,
    rot_y_local,
    COL_RIGHT,
    COL_MID,
    COL_LEFT,
    PID_HEAD,
    PID_CHEST,
    PID_WAIST,
    PID_R_ARM,
    PID_L_ARM,
    PID_R_LEG,
    PID_L_LEG,
)


def build_throw_frame(f_idx: int) -> Image.Image:
    cfg = ARCHETYPES["studio_64"]
    pitch_sin = PERSPECTIVES["iso8"]["pitch_sin"]
    dir_code_num = 1  # SE
    yaw_deg = 45.0
    yaw_rad = math.radians(yaw_deg)

    hip_y_base = cfg["hip_y"]
    waist_y_base = cfg["waist_y"]
    chest_y_base = cfg["chest_y"]
    sh_y_base = cfg["sh_y"]
    head_y_base = cfg["head_y"]
    hip_x = cfg["hip_x"]
    sh_x = cfg["sh_x"]
    upper_arm = cfg["upper_arm"]
    fore_arm = cfg["fore_arm"]

    # 4 keyframes for Mug Throw (facing SE, yaw=45 deg where screen_x ~ 0.707*(x + z)):
    # F0: Poised hold — holding tavern mug up clearly at chest/waist level
    # F1: Wind-up — twisting back, pulling right arm & mug clearly outside screen-left silhouette
    # F2: Whip Release! — torso snaps forward, right arm extends cleanly outside screen-right silhouette (mug launched!)
    # F3: Follow-through — extended arm relaxes smoothly downward before returning to idle
    keyframes = [
        {
            "bob": 0.0,
            "lean_deg": 1.0,
            "head_lean_deg": 0.5,
            "twist_deg": 4.0,
            "r_leg_fwd": -1.8,
            "l_leg_fwd": 2.0,
            "r_el_off": (-2.0, -5.2, 3.2),
            "r_hand_off": (1.5, -3.2, 8.8),
            "l_arm_swing": -6.0,
            "l_elbow_bend": 18.0,
            "l_arm_out": 0.8,
            "has_mug": True,
        },
        {
            "bob": -0.7,
            "lean_deg": -6.0,
            "head_lean_deg": -2.0,
            "twist_deg": -28.0,
            "r_leg_fwd": -3.4,
            "l_leg_fwd": 3.2,
            "r_el_off": (-4.6, -2.5, -4.2),
            "r_hand_off": (-6.2, 1.2, -8.5),
            "l_arm_swing": 38.0,
            "l_elbow_bend": 34.0,
            "l_arm_out": 2.2,
            "has_mug": True,
        },
        {
            "bob": -1.2,
            "lean_deg": 10.5,
            "head_lean_deg": 4.5,
            "twist_deg": 32.0,
            "r_leg_fwd": 3.2,
            "l_leg_fwd": -3.2,
            "r_el_off": (7.4, 0.2, 7.0),
            "r_hand_off": (15.2, 1.8, 13.6),
            "l_arm_swing": -42.0,
            "l_elbow_bend": 48.0,
            "l_arm_out": 2.6,
            "has_mug": False,
        },
        {
            "bob": -0.4,
            "lean_deg": 4.0,
            "head_lean_deg": 1.5,
            "twist_deg": 14.0,
            "r_leg_fwd": 1.4,
            "l_leg_fwd": -1.6,
            "r_el_off": (5.2, -3.2, 5.4),
            "r_hand_off": (10.8, -6.0, 10.0),
            "l_arm_swing": -16.0,
            "l_elbow_bend": 26.0,
            "l_arm_out": 1.2,
            "has_mug": False,
        },
    ]
    kf = keyframes[f_idx]
    bob = kf["bob"]
    lean_deg = kf["lean_deg"]
    head_lean_deg = kf["head_lean_deg"]
    twist_deg = kf["twist_deg"]

    hip_y = hip_y_base + bob
    piv = (0.0, hip_y, 0.0)

    def xform_torso(pt, apply_twist=True):
        p = rot_y_local(pt[0], pt[1], pt[2], piv[0], piv[1], piv[2], twist_deg) if apply_twist else pt
        return rot_x_local(p[0], p[1], p[2], piv[0], piv[1], piv[2], lean_deg)

    head_c = rot_x_local(0.0, head_y_base + bob, 0.0, 0.0, hip_y, 0.0, head_lean_deg)
    waist_c = xform_torso((0.0, waist_y_base + bob, 0.0), apply_twist=False)
    chest_c = xform_torso((0.0, chest_y_base + bob, 0.0), apply_twist=False)

    L_rest = max(4.0, hip_y_base - cfg["ankle_y0"])
    L1_thigh = L_rest * 0.535
    L2_shin = L_rest * 0.495

    def build_leg(side_sign, leg_fwd):
        hip = rot_y_local(side_sign * hip_x, hip_y, 0.0, 0.0, hip_y, 0.0, -twist_deg * 0.35)
        foot_x = side_sign * (hip_x + 0.3)
        ankle_raw = (foot_x, cfg["ankle_y0"], leg_fwd)
        knee, ankle = solve_2bone_ik_yz(hip, ankle_raw, L1_thigh, L2_shin)
        toe = (ankle[0], cfg["ankle_y0"] - 0.35, ankle[2] + cfg["toe_len"])
        return hip, knee, ankle, toe

    r_hip, r_knee, r_ankle, r_toe = build_leg(-1.0, kf["r_leg_fwd"])
    l_hip, l_knee, l_ankle, l_toe = build_leg(+1.0, kf["l_leg_fwd"])

    # Right throwing arm with explicit silhouette-clear 3D offsets from twisted right shoulder
    r_sh = xform_torso((-1.0 * sh_x, sh_y_base + bob, 0.0), apply_twist=True)
    reo = kf["r_el_off"]
    rho = kf["r_hand_off"]
    r_el = (r_sh[0] + reo[0], r_sh[1] + reo[1], r_sh[2] + reo[2])
    r_hand = (r_sh[0] + rho[0], r_sh[1] + rho[1], r_sh[2] + rho[2])

    # Left balance arm
    l_sh = xform_torso((+1.0 * sh_x, sh_y_base + bob, 0.0), apply_twist=True)
    r1 = math.radians(kf["l_arm_swing"] + lean_deg * 0.30)
    l_el = (
        l_sh[0] + kf["l_arm_out"],
        l_sh[1] - upper_arm * math.cos(r1),
        l_sh[2] + upper_arm * math.sin(r1),
    )
    r2 = r1 + math.radians(kf["l_elbow_bend"])
    l_hand = (
        l_el[0] + kf["l_arm_out"] * 0.45,
        l_el[1] - fore_arm * math.cos(r2),
        l_el[2] + fore_arm * math.sin(r2),
    )

    cv = PixelZCanvas(cfg["cell"], cfg["foot_y"], pitch_sin)
    cv.draw_ellipsoid(chest_c, cfg["chest_rx"], cfg["chest_ry"], cfg["chest_rz"], yaw_rad, PID_CHEST, COL_RIGHT)
    cv.draw_ellipsoid(waist_c, cfg["waist_rx"], cfg["waist_ry"], cfg["waist_rz"], yaw_rad, PID_WAIST, COL_MID, z_bias=0.06)
    cv.draw_ellipsoid(head_c, cfg["head_rx"], cfg["head_ry"], cfg["head_rz"], yaw_rad, PID_HEAD, COL_MID, z_bias=0.45)

    ankle_r = cfg.get("ankle_r", cfg["foot_r"])
    cv.draw_capsule(r_hip, r_knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, PID_R_LEG, COL_RIGHT)
    cv.draw_capsule(r_knee, r_ankle, cfg["leg_rb"], ankle_r, yaw_rad, PID_R_LEG, COL_RIGHT)
    cv.draw_capsule(r_ankle, r_toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, PID_R_LEG, COL_RIGHT)

    cv.draw_capsule(l_hip, l_knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, PID_L_LEG, COL_LEFT)
    cv.draw_capsule(l_knee, l_ankle, cfg["leg_rb"], ankle_r, yaw_rad, PID_L_LEG, COL_LEFT)
    cv.draw_capsule(l_ankle, l_toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, PID_L_LEG, COL_LEFT)

    cv.draw_capsule(r_sh, r_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.18)
    cv.draw_capsule(r_el, r_hand, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.24)

    cv.draw_capsule(l_sh, l_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.18)
    cv.draw_capsule(l_el, l_hand, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.22)

    # Draw held tavern mug cylinder in right hand ONLY on F0 & F1 (before release!)
    if kf["has_mug"]:
        mug_bottom = (r_hand[0] - 0.8, r_hand[1] - 1.2, r_hand[2] + 1.4)
        mug_top = (r_hand[0] - 0.8, r_hand[1] + 4.2, r_hand[2] + 1.4)
        # Use a distinct warm amber-grey prop ID (9) so finalize_pixel_art gives the mug its own crisp 1px outline!
        COL_MUG = (232, 196, 128, 255)
        cv.draw_capsule(mug_bottom, mug_top, 2.7, 2.7, yaw_rad, 9, COL_MUG, z_bias=0.35)

    return cv.finalize_pixel_art(dir_code_num, head_c, yaw_rad, cfg)


def main():
    cfg = ARCHETYPES["studio_64"]
    cell = cfg["cell"]
    gw, gh = cfg["nb3_grid"]        # (160, 90)
    centers = cfg["nb3_centers"]    # [20, 60, 100, 140]
    base_y = cfg["nb3_base_y"]      # 75
    foot_cell = int(round(cfg["foot_y"]))
    dy_shift = base_y - foot_cell

    raw_dir = os.path.join(os.path.dirname(__file__), "raw")
    os.makedirs(raw_dir, exist_ok=True)

    strip_1x = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
    canvas = Image.new("RGBA", (gw, gh), (255, 0, 255, 255))

    for k in range(4):
        im = build_throw_frame(k)
        strip_1x.paste(im, (k * cell, 0))
        arr = np.array(im)
        ys, xs = np.where(arr[:, :, 3] >= 180)
        cr = arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
        fh, fw = cr.shape[:2]
        # Preserve exact horizontal offset relative to cell center (32) so torso anchor never jitters!
        tx = max(1, min(gw - 1 - fw, int(centers[k] - cell // 2 + int(xs.min()))))
        ty = max(2, min(gh - 2 - fh, int(ys.min()) + dy_shift))
        canvas.alpha_composite(Image.fromarray(cr, "RGBA"), (tx, ty))

    strip_path = os.path.join(raw_dir, "mannequin_throw_mug_SE_strip.png")
    strip_1x.save(strip_path)

    card_path = os.path.join(raw_dir, "ref2_throw_mug_SE_1x4.png")
    up = canvas.convert("RGB").resize((2560, 1440), Image.NEAREST)
    up.save(card_path)
    print("Saved custom throw mannequin card:", card_path, up.size)


if __name__ == "__main__":
    main()
