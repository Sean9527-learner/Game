# Nano Banana 3 Prompt Templates & Troubleshooting Reference

Battle-tested prompt templates for `nb3-pixel-character-craft`. Replace bracketed `<PLACEHOLDERS>` with your character details.

---

## 1. Template A1 (Recommended!) — Restyle a Bundled Style Starter into Your Own Character

**Why use this instead of text-only?** Passing one of our 12 studio-grade starter cards (`starters/<arch>/<style>_nb3_card.png`) as **Image 1** locks exact pixel block density, closed 1px outlines, 4-tone shading, and jewel eyes automatically!

- **Input**: `Image 1 = <SKILL_DIR>/starters/<arch>/<style>_nb3_card.png`
- **Aspect Ratio / Resolution**: `1:1`, `1K`

```text
Redesign the pixel-art character in Image 1 into a brand-new original character while
preserving Image 1's EXACT pixel craftsmanship, exact virtual pixel block size, exact
head-to-body ratio, exact 1px closed dark colored outline, exact 4-tone shading style,
and exact eye rendering style.

NEW CHARACTER DESIGN:
- Role / Theme: <e.g., silver-haired cyber-alchemist girl / fiery red-robed spear warrior>.
- Hair & Accessories: <hairstyle, hair color, hairpin/hat/scarf>.
- Outfit & Palette (3-4 signature colors): <layered outfit details & boots>.
- Camera & Pose: Keep the exact same standing angle and compact silhouette as Image 1.

STRICT RULES:
- <COPY EXACT FACE BUDGET FROM TABLE BELOW>.
- 100% flat solid pure magenta (#FF00FF) background.
- ZERO ground shadow, ZERO anti-aliasing, ZERO blur, ZERO text or labels, crisp square pixel blocks.
```

---

## 2. Template A2 — Text-Only Character Design Reference (`ref1`, Without Starter)

```text
Pure 2D retro pixel-art game character sprite, crisp 1:1 hard-edged pixel blocks
on a 100% flat solid pure magenta (#FF00FF) background. ZERO anti-aliasing, ZERO blur,
ZERO gradients, ZERO drop shadow, ZERO background props or text.

Character: <CHARACTER DESCRIPTION — hair, outfit silhouette, 3-4 signature colors, accessories>.
Camera: <2:1 isometric 3/4 front-right (SE) | classic 3/4 top-down front (S)>.
Proportions: <ARCHETYPE PROPORTIONS — see table below>.
Face rule: <FACE BUDGET — see table below>.
Pixel craft: 1px closed dark colored outline (warm dark brown/charcoal/deep ink, never noisy dotted black),
3-4 flat shading tones per material, consistent top-left key light, instantly readable silhouette at native game scale.
```

### Archetype & Face Budget Insert Table

| Archetype | Proportions & Coarse Block Lock | Face Budget |
|---|---|---|
| **`chibi_32`** | `~1.8-head ultra-cute chibi (~23-26 virtual pixel blocks tall, head ~11 blocks wide on a 104x78 2x4 grid or 96x54 1x4 grid)` | `Clean 1x2 vertical dark pixel eyes + tiny 1px cheek blush only. NO white sclera, NO eyebrows, NO mouth.` |
| **`cozy_48`** | `~2.2-head cozy indie RPG (~34-37 virtual pixel blocks tall, head ~13 blocks wide on a 140x105 2x4 grid or 128x72 1x4 grid)` | `Clean 1x2 vertical dark pixel eyes (+ optional 1px blush). NO white sclera, NO thick eyebrows, NO cartoon mouth.` |
| **`studio_64`** | `~2.7-head lush studio RPG (~54-59 virtual pixel blocks tall, head ~17-19 blocks wide on a 180x135 2x4 grid, 160x90 1x4 grid, or exact 64x64 ref1)` | `Expressive jewel 2x3 colored anime pixel eyes (dark top lash + colored iris + crisp 1px white specular catchlight) framed by cheek side-locks, soft colored closed 1px outline; ZERO cartoon mouth line, ZERO heavy eyebrows, NEVER simplify to 1x2 dot eyes.` |
| **`heroic_128`** | `~3.7-head tall heroic HD tactical pixel (~86-90 virtual pixel blocks tall, head ~21 blocks wide on a 256x144 1x4 grid)` | `Clean HD pixel anime eyes, delicate eyebrows, and subtle composed mouth; crisp armor/garment folds.` |
| **`side_chibi_64`** *(V2 2D Side-Scroller)* | `~1.8-head super-deformed 2D side-scroller chibi (~54-58 virtual pixel blocks tall, huge wide head = 50% height, slim narrow body, chubby rounded hands, flat horizontal shoes on a 192x108 1x4 grid)` | `Bright porcelain skin with soft rosy cheeks, big glossy anime eyes with white specular shine, tiny cute 1-2px neutral closed dot mouth (NO wide teeth grin!), glossy horizontal hair highlight band, crisp 1px PURE SOLID BLACK (#000000) outer outline around all hair, head, hands, body & shoes.` |

---

## 3A. Template B0 (Recommended V5 Flagship!) — Single-Shot `2×4` Full 8-Frame Sheet (1 Call!)

Use for `chibi_32` (`104×78`), `cozy_48` (`140×105`), and `studio_64` (`180×135`). Generates **all 8 frames in ONE forward pass** — 50% cheaper, zero `h0/h1` height drift, grounded foot planting, and natural living-spine motion!

- **Inputs**: `Image 1 = ref1` (your locked character), `Image 2 = mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_2x4.png`
- **Aspect Ratio / Resolution**: **`4:3`, `2K`**

```text
Dress ALL 8 greyscale pixel-art mannequin poses in Image 2 (2 rows x 4 columns:
Top row = Frames 1-4, Bottom row = Frames 5-8 opposite stride) as the exact character
from Image 1, preserving EVERY pixel block position, limb angle, foot placement, and
body silhouette from Image 2.

STRICT 2x4 GRID & STYLE LOCK:
- Output a 4:3 image (2 rows x 4 columns = 8 frames) on a 100% flat solid #FF00FF magenta background.
- Match Image 2's EXACT coarse virtual pixel grid (<GW>x<GH> blocks: <ARCHETYPE BLOCK LOCK>).
  Each virtual pixel must be a crisp solid square block — ZERO sub-pixel fine lines, ZERO blur,
  ZERO anti-aliasing, ZERO magenta halo, ZERO ground shadow, ZERO text, ZERO grid lines.
- Keep all 8 frames strictly inside their slots with clean magenta separation between rows and columns
  (no hair, cape, or bag touching an adjacent frame).
- Limb color guide in Image 2: Bright Silver = character's RIGHT arm/leg & torso;
  Deep Slate = character's LEFT arm/leg; Mid Grey = head & waist. Follow the exact left/right
  limb swap across Top Row (F1-F4) and Bottom Row (F5-F8 opposite stride) pixel-for-pixel!
- Camera & Facing: <DIRECTION — e.g. "2:1 Isometric facing Southeast (3/4 front-right)" or "3/4 Top-Down facing South">.
- NATURAL LIVING MOTION (NO ROBOTIC FROZEN HEAD): Keep the character's identity, hair volume,
  glasses/accessories, outfit palette, and proportions 100% consistent across all 8 frames,
  while letting the head, neck, shoulders, hair tips, and coat/robe hem move together naturally
  as one connected living spine following Image 2's gentle 1-2px weight-transfer walk bob!
- LONG-ROBE / COAT LEG READABILITY (if wearing a robe, dress, or long coat): Give the front hem
  a clear center slit that parts naturally over the leading knee, and keep clear brightness contrast
  between the robe hem, pants/ankle wraps, and boots so both feet and strides read crisply on every frame.
- Face rule: <FACE BUDGET — OR FOR BACK VIEWS (N / NE / NW): "BACK VIEW ONLY: show back of hair, neck, and back of clothing. ZERO eyes, ZERO face visible!">.
```

---

## 3B. Template B — Split `h0` (Frames 1–4) Mannequin Stamping (`heroic_128` / Legacy `1×4`)

- **Inputs**: `Image 1 = ref1` (your locked character), `Image 2 = mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h0.png`
- **Aspect Ratio / Resolution**: `16:9`, `2K`

```text
Dress the 4-frame greyscale pixel-art mannequin strip in Image 2 as the exact character
from Image 1, preserving EVERY pixel block position, limb angle, foot placement, and
body silhouette from Image 2.

STRICT GRID & STYLE LOCK:
- Output a 16:9 horizontal 4-frame sprite strip on a 100% flat solid #FF00FF magenta background.
- Match Image 2's EXACT coarse virtual pixel grid (<GW>x<GH> blocks: <ARCHETYPE BLOCK LOCK>).
  Each virtual pixel must be a crisp solid square block — ZERO sub-pixel fine lines, ZERO blur,
  ZERO anti-aliasing, ZERO magenta halo, ZERO ground shadow, ZERO text or labels.
- Keep all 4 frames strictly inside their horizontal slots with clean magenta gap between frames
  (no cape or ribbon touching an adjacent frame).
- Limb color guide in Image 2: Bright Silver = character's RIGHT arm/leg & torso;
  Deep Slate = character's LEFT arm/leg; Mid Grey = head & waist. Follow the exact left/right
  limb swap and stride pose of each of the 4 frames.
- Camera & Facing: <DIRECTION — e.g. "3/4 Top-Down facing South (towards camera)" or "2:1 Isometric facing Southeast">.
- NATURAL LIVING MOTION: Keep identity, hair volume, and palette 100% consistent while letting
  head, neck, and shoulders move naturally together with Image 2's gentle weight-transfer walk bob
  (for 32x32/48x48 oversized hats only, keep hat silhouette width consistent across frames).
- Face rule: <FACE BUDGET — OR FOR BACK VIEWS (N / NE / NW): "BACK VIEW ONLY: show back of hair, neck, and back of clothing. ZERO eyes, ZERO face visible!">.
```

---

## 4. Template C — Continuity `h1` (Frames 5–8) Stamping

- **Inputs**: `Image 1 = verified raw h0 (F1–F4) output`, `Image 2 = mannequins/<arch>/<persp>/cards/ref2_<cycle>_<DIR>_h1.png`
- **Aspect Ratio / Resolution**: `16:9`, `2K`

```text
Continue the exact pixel-art character sprite from Image 1 onto the 4 opposite-stride
greyscale mannequin poses (Frames 5 to 8) in Image 2.

STRICT CONTINUITY & GRID LOCK:
- Maintain 100% identical pixel block size (<GW>x<GH> virtual grid), exact color palette,
  hairstyle, outfit details, outline color, and face style from Image 1.
- Follow the exact opposite-leg / opposite-arm stride poses in Image 2 pixel-for-pixel
  (Bright Silver = RIGHT limb, Deep Slate = LEFT limb).
- 100% flat solid #FF00FF magenta background, zero blur, zero anti-aliasing, zero ground shadow,
  zero labels, clean magenta separation between all 4 frames.
- <FOR BACK VIEWS ONLY: Back of head/hair/outfit only, ZERO eyes or face!>
```

---

## 5. Template D — Universal Everyday Action Stamping (4-Frame Loop, `studio_64`)

- **Inputs**: `Image 1 = ref1`, `Image 2 = mannequins/actions/cards/ref2_<action_id>[_NE].png`
- **Aspect Ratio / Resolution**: `16:9`, `2K` (`128×72` virtual grid)

```text
Dress the 4-frame greyscale action mannequin strip in Image 2 as the exact character
from Image 1 performing "<ACTION LABEL>".

STRICT RULES:
- Match Image 2's exact 128x72 coarse virtual pixel grid (~44-48 blocks tall, head ~13-14 blocks wide),
  exact posture, torso tilt, seated/standing knee bend, and hand gesture per frame.
- 100% flat solid #FF00FF magenta background, zero blur, zero anti-aliasing, zero ground shadow.
- PROP SCOPE RULE:
  * If propScope == "none": Draw ONLY the character's body and clothing. STRICTLY ZERO chairs,
    benches, tables, beds, cushions, cups, or background furniture!
  * If propScope == "handheld": Draw the character plus ONLY the tiny handheld <cup/bowl/snack>
    in their hand. STRICTLY ZERO chairs, stools, tables, teapots, or room furniture!
- <IF _NE CARD: Back-right 3/4 view (NE): show back of hair and shoulders, ZERO eyes/front face!>
```

---

## 6. Template S1 & S2 (V2 NEW!) — 2D Side-Scroller Chibi (`side_chibi_64` / `side2` · MapleStory Style)

**Only 2 NB3 calls total for a complete playable Left + Right 2D side-scroller walk!**
- **Step 1 (`ref1` · `1:1`, `1K`)**: Pass `Image 1 = <SKILL_DIR>/mannequins/side_chibi_64/side2/cards/ref_pose_idle_R.png` (plus an optional style master or character photo) to establish the exact ~1.8-head proportions, bright porcelain shading, glossy eyes, tiny neutral closed dot mouth, and **1px pure black (`#000000`) outer pixel outline all around hair & body**.
- **Step 2 (`walk / run / jump / idle` · `16:9`, `2K` · 1 call = ALL 4 frames, Left auto-mirrored!)**:
  - `Image 1 = ref1` (your locked `side2` character)
  - `Image 2 = <SKILL_DIR>/mannequins/side_chibi_64/side2/cards/ref2_<cycle>_R_1x4.png`

```text
Generate a 16:9 (2K / high-res) crisp 2D side-scroller chibi pixel-art sprite sheet with
4 characters in a single horizontal row (1x4) on a completely flat, solid pure magenta (#FF00FF) background.

Stamp the exact super-deformed chibi character from Image 1 onto the EXACT 4 poses, positions,
proportions, limb angles, chubby rounded hands, flat horizontal shoes, and SYMMETRIC 1-PIXEL BOUNCE
of the 4 greyscale mannequins in Image 2 (all 4 frames facing RIGHT):

CRITICAL V2 side2 RULES:
1. SYMMETRIC 1px WALK BOUNCE: Frame 1 and Frame 3 are 1 pixel HIGHER (UP); Frame 2 and Frame 4
   are 1 pixel LOWER (DOWN) — match Image 2's exact vertical positions pixel-for-pixel!
2. ZERO HAIR SHIMMER LOCK: Keep the head, face, hair outline, and hair highlight band 100%
   PIXEL-IDENTICAL across all 4 frames — NEVER redraw or shift hair highlights between frames!
3. PROTRUDING HANDS VISIBILITY (DO NOT BURY FRONT HAND BEHIND HAIR OR DARK CLOTHES!):
   - Frame 1 (UP) & Frame 3 (UP): BOTH bright chubby rounded hands MUST clearly protrude OUTSIDE
     the silhouette (front/far hand sticking out RIGHT in front of torso/hair, back/near hand
     sticking out LEFT behind hip) with crisp 1px solid black outlines!
   - Frame 2 (DOWN -1px): wide horizontal scissor leg stride (far leg forward flat, near leg back);
     near hand tucked cleanly forward across waist.
   - Frame 4 (DOWN -1px): energetic wide stride (near leg forward flat, far leg bent & kicked UP
     behind); front hand raised HIGH near cheek, back hand swung wide behind torso!
4. Pure crisp hand-pixeled 2D pixel art matching Image 2's exact 192x108 virtual pixel grid,
   1px pure black (#000000) outer outline around all hair/body/shoes, ZERO blur, ZERO anti-aliasing,
   ZERO drop shadows, ZERO ground line, ZERO text. Flat #FF00FF magenta everywhere outside sprites.
```

> **Tip**: Extract with `tools/extract_nb3_strip.py --archetype side_chibi_64` (V2 `--auto-pitch` runs automatically via gradient autocorrelation + slot clamping + outline despill!) and assemble Left + Right with `tools/assemble_sheet.py --perspective side2 --archetype side_chibi_64` (**recommended playback: `180ms/frame` ≈ `5.55 FPS`**).

---

## 7. QC Metrics & Failure Recovery

| Symptom | Metric Signal | Root Cause | Fix |
|---|---|---|---|
| **Fine/mixel sub-pixels** | `var_score > 3.0` or `leak_pct > 2.5%` | NB3 copied high-res detail from `ref1` instead of `ref2` coarse grid | Add explicit block count (`head ~13 blocks wide, ~44 blocks tall`) & emphasize `coarse chunky virtual pixel blocks` |
| **Goofy / cartoonish face** | Visual check on `studio_64` / `cozy_48` | Too many facial features in a 10px face | Enforce Face Budget (`ZERO cartoon mouth, ZERO white sclera / thick brows`) |
| **Eyes appearing on back view (`N`/`NE`)** | Visual check | NB3 copied `ref1`'s front face | Add bold `BACK VIEW ONLY — back of hair/cape, ZERO eyes, ZERO face` and omit front-view adjectives |
| **Neighbor frame cape sliver** | Colored dot on cell edge | Wide cape crossed slot midpoint | Auto-pruned by `extract_nb3_strip.py` (`<12%` edge sliver filter); if still large, emphasize wider magenta gap |
| **Loop jump between F4 and F5** | Animation check | `h1` generated from `ref1` instead of `h0` | Pass verified `h0` strip as Image 1 for `h1` (if model echoes `h0`'s same leg stride instead of opposite stride, switch Image 1 back to single `ref1` and explicitly list the F5 opposite-leg swap) |
| **Neon/glow colors eating into `#FF00FF` key** | Missing pixels on sci-fi/cyberpunk outfits | Pink/magenta neon glows blend with `#FF00FF` chroma-key | Use **Electric Cyan (`#00F0FF`)**, **Neon Amber (`#FF8C24`)**, or **Acid Lime** accents instead of pure magenta neon on the character |
| **1px hat-tip / face "pixel boiling" wobble (32×32 / 48×48 big hats)** | `hatTipWobblePx >= 1.0` on `chibi_32`/`cozy_48` | Oversized hats wobble subtly across frames at low resolution | Run optional `stabilize_strip.py --lock-head` (or `assemble_sheet.py --lock-head`) on `32×32`/`48×48` oversized hats only |
| **Robotic "chicken-head" frozen head on `studio_64`+** | `neckShearSpanPx >= 2.0` or head feels detached | Rigid `--lock-head` or `"RIGID HEAD LOCK"` prompt froze head pixels while shoulders moved underneath | **Turn OFF `--lock-head` on `studio_64`/`heroic_128`** and use V5 single-shot `2×4` cards + **Template B0** (`NATURAL LIVING MOTION`)! |
| **Floating feet / inverted heel strike** | `floatingFootAlert: true` (`F4→F5 < 0` or `F8→F1 < 0`) | Whole frames were shifted vertically by head-top `y0` (`--sym-bob`), lifting planted feet off the ground | Keep `--sym-bob` OFF (default in v1.3!) and prefer single-shot `2×4` cards so all 8 frames share one ground plane |
| **Long robes hiding legs / merged dark stride** | Low `minFootSpanPx` (`<= 8px`) on contact/passing frames | Dark robe hem + dark pants + dark boots merge into one silhouette | Add a front-slit robe hem + bright ankle wraps / contrasting warm boots in the character prompt |
| **`side2` front hand vanishes on `f0`/`f2` then flashes on `f3`** | Visual check on 4-frame side-scroller walk | Long hair or dark sweater buried the protruding front hand on passing frames | Use V2 `ref2_walk_R_1x4.png` (wide outward chubby hands) + **Template S2** explicitly commanding BOTH bright hands visible outside hair/outfit on F1 & F3 |
| **`side2` hair highlight shimmer across frames** | Subtle twinkle on hair crown/bangs | NB3 redrew hair highlight blocks differently per frame or bounced 2px | Use **Template S2** (`ZERO HAIR SHIMMER LOCK` + `1px PURE BLACK #000000 outer hair outline`) and extract with `--archetype side_chibi_64` (`--auto-pitch`) |
